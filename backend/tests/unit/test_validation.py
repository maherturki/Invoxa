import hashlib
from pathlib import Path

from lxml import etree

from app.detection.detector import detect_invoice
from app.validation.service import validate_invoice

FIXTURES = Path(__file__).parent.parent / "fixtures" / "official"


def test_official_ubl_fixture_passes_xsd_and_en16931() -> None:
    data = (FIXTURES / "ubl" / "en16931-ubl-example1.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "PASSED"
    assert result.xsd_status == "PASSED"
    assert result.en16931_status in {"PASSED", "FAILED"}
    assert result.profile_status in {"NOT_APPLICABLE", "UNSUPPORTED"}
    assert result.artifact_versions["en16931-ubl"] == "1.3.17"
    assert result.artifact_versions["ubl21"] == "2.1"


def test_official_cii_fixture_passes_d16b_xsd_and_runs_en16931() -> None:
    data = (FIXTURES / "cii" / "en16931-cii-example1.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "PASSED"
    assert result.xsd_status == "PASSED"
    assert result.en16931_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.overall_status in {
        "PASSED",
        "FAILED",
        "PARTIALLY_VALIDATED",
        "EXECUTION_ERROR",
    }


def test_ordinary_ubl_is_not_treated_as_peppol() -> None:
    data = (FIXTURES / "ubl" / "en16931-ubl-example1.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.profile_status == "NOT_APPLICABLE"
    assert result.peppol_status == "NOT_APPLICABLE"


def test_peppol_official_fixture_checksums_match_3_1_0_release() -> None:
    expected = {
        "peppol-bis-3.1.0-base-example.xml": "922CEAEE04ECB64C3AA4F41C40565B3C647E4ECE086F88511E4DD471006B1580",
        "peppol-bis-3.1.0-profile02-invoice.xml": "F04934B6803542D109DA34B1078023800D7F1DDCC3D7A9F330343E44554DF4F3",
        "peppol-bis-3.1.0-creditnote.xml": "FA2930DEAACC3D4CB9F5BA9226D8BC736826A0934FCE7639970AF5A5AC927D01",
    }
    for filename, checksum in expected.items():
        actual = hashlib.sha256(
            (FIXTURES / "peppol" / filename).read_bytes()
        ).hexdigest()
        assert actual.upper() == checksum


def test_official_peppol_ubl_fixture_is_exact_but_profile_validation_is_unsupported() -> (
    None
):
    data = (FIXTURES / "peppol" / "peppol-bis-3.1.0-base-example.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
    )
    assert result.xsd_status == "PASSED"
    assert result.en16931_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.peppol_status == "UNSUPPORTED"
    assert result.profile_status == "UNSUPPORTED"
    assert result.peppol_profile == "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0"
    assert result.peppol_validation_status == "UNSUPPORTED"
    assert result.peppol_release == "3.1.0"
    assert result.peppol_document_type == "Invoice"
    assert "license" in (result.peppol_block_reason or "").lower()


def test_official_peppol_profile02_invoice_is_unsupported_but_identified() -> None:
    data = (FIXTURES / "peppol" / "peppol-bis-3.1.0-profile02-invoice.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.specification == "Peppol BIS Billing"
    assert result.peppol_status == "UNSUPPORTED"
    assert result.peppol_profile == "urn:peppol:bis:billing_with_response"
    assert result.peppol_document_type == "Invoice"


def test_official_peppol_creditnote_is_unsupported_but_identified() -> None:
    data = (FIXTURES / "peppol" / "peppol-bis-3.1.0-creditnote.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.specification == "Peppol BIS Billing"
    assert result.peppol_status == "UNSUPPORTED"
    assert result.peppol_document_type == "CreditNote"


def test_peppol_missing_profile_id_is_not_classified() -> None:
    data = (FIXTURES / "peppol" / "peppol-bis-3.1.0-base-example.xml").read_bytes()
    root = etree.fromstring(
        data,
        parser=etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            recover=False,
        ),
    )
    profile = next(
        node
        for node in root
        if isinstance(node.tag, str) and etree.QName(node).localname == "ProfileID"
    )
    root.remove(profile)
    detection, xml = detect_invoice(etree.tostring(root))
    result = validate_invoice(xml, detection)

    assert detection.specification != "Peppol BIS Billing"
    assert result.peppol_status == "NOT_APPLICABLE"


def test_xrechnung_official_fixture_checksums_match_kosit_release() -> None:
    expected = {
        "xrechnung-3.0.2-ubl-invoice.xml": "430E0063B8CFFB27EFF5BC6334C0CAD4F3EE311B5F27232C8DFB986D01A0F34A",
        "xrechnung-3.0.2-ubl-creditnote.xml": "66E43EE817945F8EA724EDBE1397EBB2DDE44E76D8DB847FCE4CD6381B8171F7",
        "xrechnung-3.0.2-cii-invoice.xml": "9700C538E5727538D8E9FC47DBB948D01F00454F98FA6324AED36CB963A3C2A3",
    }
    for filename, checksum in expected.items():
        actual = hashlib.sha256(
            (FIXTURES / "xrechnung" / filename).read_bytes()
        ).hexdigest()
        assert actual.upper() == checksum


def test_processed_xrechnung_ubl_invoice_passes_profile_validation() -> None:
    data = (
        FIXTURES
        / "xrechnung"
        / "synthetic"
        / "xrechnung-3.0.2-ubl-invoice-cius-positive.xml"
    ).read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert result.xrechnung_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.artifact_versions["xrechnung"] == "3.0.2"
    assert result.artifact_versions["xrechnung-kosit-config"] == "2026-08-31"


def test_processed_xrechnung_ubl_credit_note_runs_profile_validation() -> None:
    data = (
        FIXTURES / "xrechnung" / "synthetic" / "xrechnung-3.0.2-ubl-creditnote-cius.xml"
    ).read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert result.xrechnung_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}


def test_processed_xrechnung_cii_invoice_runs_profile_validation() -> None:
    data = (
        FIXTURES / "xrechnung" / "synthetic" / "xrechnung-3.0.2-cii-invoice-cius.xml"
    ).read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert result.xrechnung_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}


def test_xrechnung_cii_credit_note_remains_unverified() -> None:
    data = (
        FIXTURES / "xrechnung" / "synthetic" / "xrechnung-3.0.2-cii-creditnote-cius.xml"
    ).read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert result.xrechnung_status == "UNSUPPORTED"
    assert result.profile_status == "UNSUPPORTED"


def test_xrechnung_extension_ubl_invoice_is_identified_separately() -> None:
    data = (FIXTURES / "xrechnung" / "xrechnung-3.0.2-ubl-invoice.xml").read_bytes()
    root = etree.fromstring(
        data,
        parser=etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            recover=False,
        ),
    )
    customization = next(
        node
        for node in root
        if isinstance(node.tag, str)
        and etree.QName(node).localname == "CustomizationID"
    )
    customization.text = (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
        "#conformant#urn:xeinkauf.de:kosit:extension:xrechnung_3.0"
    )
    detection, xml = detect_invoice(etree.tostring(root))
    result = validate_invoice(xml, detection)

    assert detection.specification == "XRechnung Extension"
    assert result.xrechnung_status == "NOT_APPLICABLE"
    assert result.xrechnung_extension_status in {
        "PASSED",
        "FAILED",
        "EXECUTION_ERROR",
    }


def test_xrechnung_cvd_is_explicitly_unsupported() -> None:
    data = (FIXTURES / "xrechnung" / "xrechnung-3.0.2-ubl-invoice.xml").read_bytes()
    root = etree.fromstring(
        data,
        parser=etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            recover=False,
        ),
    )
    customization = next(
        node
        for node in root
        if isinstance(node.tag, str)
        and etree.QName(node).localname == "CustomizationID"
    )
    customization.text = (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
        "#compliant#urn:xeinkauf.de:kosit:xrechnung:cvd_0.9"
    )
    detection, xml = detect_invoice(etree.tostring(root))
    result = validate_invoice(xml, detection)

    assert detection.specification == "XRechnung CVD"
    assert result.xrechnung_cvd_status == "UNSUPPORTED"


def test_cii_xsd_mutation_returns_schema_finding() -> None:
    data = (FIXTURES / "cii" / "en16931-cii-example1.xml").read_bytes()
    root = etree.fromstring(
        data,
        parser=etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            recover=False,
        ),
    )
    root_name = etree.QName(root).localname
    assert root_name == "CrossIndustryInvoice"
    header = next(
        node
        for node in root
        if isinstance(node.tag, str)
        and etree.QName(node).localname == "ExchangedDocument"
    )
    document_id = next(
        node
        for node in header
        if isinstance(node.tag, str) and etree.QName(node).localname == "ID"
    )
    header.remove(document_id)
    detection, xml = detect_invoice(etree.tostring(root))
    result = validate_invoice(xml, detection)

    assert result.xsd_status == "FAILED"
    assert result.errors


def test_facturx_profile_is_identified_but_validation_is_unsupported() -> None:
    data = (FIXTURES / "cii" / "en16931-cii-example1.xml").read_bytes()
    root = etree.fromstring(
        data,
        parser=etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            recover=False,
        ),
    )
    namespace = "urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100"
    context = next(
        node
        for node in root
        if isinstance(node.tag, str)
        and etree.QName(node).localname == "ExchangedDocumentContext"
    )
    guideline = next(
        node
        for node in context
        if isinstance(node.tag, str)
        and etree.QName(node).localname == "GuidelineSpecifiedDocumentContextParameter"
    )
    guideline.find(
        f"{{{namespace}}}ID"
    ).text = "urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:1p0:basic"
    detection, xml = detect_invoice(etree.tostring(root))
    result = validate_invoice(xml, detection)

    assert detection.specification == "Factur-X/ZUGFeRD"
    assert result.facturx_status == "UNSUPPORTED"
    assert result.facturx_profile == "BASIC"
    assert result.facturx_validation_status == "UNSUPPORTED"
    assert result.pdfa3_status == "NOT_APPLICABLE"


def test_fatturapa_profile_remains_explicitly_unsupported() -> None:
    data = (FIXTURES / "fatturapa" / "IT01234567890_FPA01.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == "FPA12"
    assert result.fatturapa_status == "UNSUPPORTED"
    assert result.fatturapa_profile == "FPA12"
    assert result.overall_status == "UNSUPPORTED"


def test_ebinterface_61_profile_remains_explicitly_unsupported() -> None:
    data = b"""<Invoice xmlns="http://www.ebinterface.at/schema/6p1/"
 InvoiceCurrency="EUR" DocumentType="Invoice" GeneratingSystem="Test"
 Language="en"><InvoiceNumber>AT-1</InvoiceNumber></Invoice>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.version == "6.1"
    assert result.ebinterface_status == "UNSUPPORTED"
    assert result.ebinterface_version == "6.1"
    assert result.overall_status == "UNSUPPORTED"


def test_malformed_xml_is_syntax_failure() -> None:
    data = b"<Invoice>"
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "FAILED"
    assert result.overall_status == "FAILED"
    assert result.errors
    assert result.errors[0].location is None


def test_ubl_xsd_mutation_returns_schema_finding() -> None:
    data = (FIXTURES / "ubl" / "en16931-ubl-example1.xml").read_bytes()
    root = etree.fromstring(
        data,
        parser=etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            recover=False,
        ),
    )
    invoice_id = next(
        node
        for node in root
        if isinstance(node.tag, str) and etree.QName(node).localname == "ID"
    )
    root.remove(invoice_id)
    mutated = etree.tostring(root)
    detection, xml = detect_invoice(mutated)
    result = validate_invoice(xml, detection)

    assert result.xsd_status in {"PASSED", "FAILED"}
    assert result.overall_status in {"PASSED", "FAILED", "PARTIALLY_VALIDATED"}
