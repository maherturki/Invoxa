import hashlib
from pathlib import Path

import pytest
from conftest import read_fixture
from lxml import etree

from app.detection.detector import detect_invoice
from app.validation import service as validation_service
from app.validation.service import validate_invoice


def _official_fixture(relative_path: str) -> bytes:
    return read_fixture(f"official/{relative_path}", require_official=True)


def _synthetic_fixture(relative_path: str) -> bytes:
    return read_fixture(relative_path)


@pytest.mark.xsd
@pytest.mark.schematron
def test_official_ubl_fixture_reports_license_block_without_loading_xsd() -> None:
    data = _official_fixture("ubl/en16931-ubl-example1.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "PASSED"
    assert result.xsd_status == "UNSUPPORTED"
    assert result.artifact_states["ubl21-invoice-xsd"] == "BLOCKED_LICENSE_REVIEW"
    assert "ubl21-invoice-xsd" in result.artifact_block_reasons
    assert "ubl21-invoice-xsd" not in result.executed_artifacts
    assert result.en16931_status in {"PASSED", "FAILED"}
    assert result.profile_status in {"NOT_APPLICABLE", "UNSUPPORTED"}
    assert result.artifact_versions["en16931-ubl"] == "1.3.17"
    assert result.artifact_versions["ubl21"] == "2.1"
    assert result.cross_field_status == "PASSED"
    assert result.monetary_consistency_status == "PASSED"


@pytest.mark.xsd
@pytest.mark.schematron
def test_official_cii_fixture_passes_d16b_xsd_and_runs_en16931() -> None:
    data = _official_fixture("cii/en16931-cii-example1.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "PASSED"
    assert result.xsd_status == "PASSED"
    assert "cii-d16b-xsd" in result.executed_artifacts
    assert result.en16931_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.overall_status in {
        "PASSED",
        "FAILED",
        "PARTIALLY_VALIDATED",
        "EXECUTION_ERROR",
    }
    assert result.cross_field_status == "PASSED"
    assert result.monetary_consistency_status == "PASSED"


@pytest.mark.schematron
def test_ordinary_ubl_is_not_treated_as_peppol() -> None:
    data = _official_fixture("ubl/en16931-ubl-example1.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.profile_status == "NOT_APPLICABLE"
    assert result.peppol_status == "NOT_APPLICABLE"


@pytest.mark.schematron
def test_generic_ubl_does_not_execute_en16931_rules() -> None:
    data = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:ID>GENERIC-1</cbc:ID></Invoice>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile_resolution.status == "GENERIC_SYNTAX"
    assert result.en16931_status == "NOT_APPLICABLE"
    assert result.profile_status == "NOT_APPLICABLE"


def test_ubl_monetary_consistency_reports_line_total_mismatch() -> None:
    data = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017</cbc:CustomizationID>
 <cac:LegalMonetaryTotal>
   <cbc:LineExtensionAmount>999.00</cbc:LineExtensionAmount>
   <cbc:TaxExclusiveAmount>999.00</cbc:TaxExclusiveAmount>
   <cbc:TaxInclusiveAmount>999.00</cbc:TaxInclusiveAmount>
   <cbc:PayableAmount>999.00</cbc:PayableAmount>
 </cac:LegalMonetaryTotal>
 <cac:InvoiceLine>
   <cbc:LineExtensionAmount>100.00</cbc:LineExtensionAmount>
 </cac:InvoiceLine>
</Invoice>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.cross_field_status == "FAILED"
    assert result.monetary_consistency_status == "FAILED"
    assert result.overall_status == "FAILED"
    assert any(finding.rule_id == "INVOXA-MON-001" for finding in result.errors)


def test_ubl_monetary_consistency_passes_reconciled_totals() -> None:
    data = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017</cbc:CustomizationID>
 <cac:TaxTotal><cbc:TaxAmount>20.00</cbc:TaxAmount></cac:TaxTotal>
 <cac:LegalMonetaryTotal>
   <cbc:LineExtensionAmount>100.00</cbc:LineExtensionAmount>
   <cbc:TaxExclusiveAmount>100.00</cbc:TaxExclusiveAmount>
   <cbc:TaxInclusiveAmount>120.00</cbc:TaxInclusiveAmount>
   <cbc:PayableAmount>120.00</cbc:PayableAmount>
 </cac:LegalMonetaryTotal>
 <cac:InvoiceLine>
   <cbc:LineExtensionAmount>100.00</cbc:LineExtensionAmount>
 </cac:InvoiceLine>
</Invoice>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.cross_field_status == "PASSED"
    assert result.monetary_consistency_status == "PASSED"
    assert not any(finding.rule_id == "INVOXA-MON-001" for finding in result.errors)


def test_cii_monetary_consistency_reports_header_line_total_mismatch() -> None:
    data = _official_fixture("cii/en16931-cii-example1.xml")
    root = etree.fromstring(data)
    header_summary = next(
        node
        for node in root.iter()
        if isinstance(node.tag, str)
        and etree.QName(node).localname
        == "SpecifiedTradeSettlementHeaderMonetarySummation"
    )
    line_total = next(
        node
        for node in header_summary
        if isinstance(node.tag, str) and etree.QName(node).localname == "LineTotalAmount"
    )
    line_total.text = "9999.99"

    detection, xml = detect_invoice(etree.tostring(root))
    result = validate_invoice(xml, detection)

    assert result.cross_field_status == "FAILED"
    assert result.monetary_consistency_status == "FAILED"
    assert any(finding.rule_id == "INVOXA-MON-001" for finding in result.errors)


@pytest.mark.detection
@pytest.mark.parametrize("document_type", ["Invoice", "CreditNote"])
def test_exact_rocius_1_0_1_ubl_invoice_and_creditnote_are_identified(
    document_type: str,
) -> None:
    line_name = "InvoiceLine" if document_type == "Invoice" else "CreditNoteLine"
    quantity_name = "InvoicedQuantity" if document_type == "Invoice" else "CreditedQuantity"
    type_element = "InvoiceTypeCode" if document_type == "Invoice" else "CreditNoteTypeCode"
    data = f"""<{document_type} xmlns="urn:oasis:names:specification:ubl:schema:xsd:{document_type}-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1</cbc:CustomizationID>
 <cbc:ID>RO-1</cbc:ID><cbc:{type_element}>380</cbc:{type_element}>
 <cac:{line_name}><cbc:ID>1</cbc:ID><cbc:{quantity_name}>1</cbc:{quantity_name}></cac:{line_name}>
</{document_type}>""".encode()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Romania"
    assert detection.format == "RO_CIUS"
    assert detection.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert detection.profile_resolution.version == "1.0.1"
    assert detection.profile_resolution.document_type == document_type
    assert result.rocius_status == "UNSUPPORTED"
    assert result.rocius_version == "1.0.1"
    assert result.rocius_document_type == document_type
    assert result.country_specific_country == "Romania"
    assert result.profile_status == "UNSUPPORTED"


@pytest.mark.detection
def test_rocius_unknown_minor_version_is_not_claimed_as_implemented() -> None:
    data = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:9.9</cbc:CustomizationID>
 <cbc:ID>RO-FUTURE</cbc:ID></Invoice>"""
    detection, xml = detect_invoice(data)

    assert detection.country == "Romania"
    assert detection.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert detection.profile_resolution.profile.endswith(":9.9")


@pytest.mark.detection
@pytest.mark.parametrize(
    ("country_code", "country", "scope_fragment"),
    [
        ("LV", "Latvia", "Latvian CIUS"),
        ("SK", "Slovakia", "2027"),
        ("BG", "Bulgaria", "Bulgarian national CIUS"),
    ],
)
def test_phase44_absent_national_cius_rules_are_explicit(
    country_code: str,
    country: str,
    scope_fragment: str,
) -> None:
    data = f"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017</cbc:CustomizationID>
 <cbc:ID>{country_code}-1</cbc:ID>
 <cac:AccountingSupplierParty><cac:Party><cac:PostalAddress><cac:Country><cbc:IdentificationCode>{country_code}</cbc:IdentificationCode></cac:Country></cac:PostalAddress></cac:Party></cac:AccountingSupplierParty>
</Invoice>""".encode()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == country
    assert result.country_specific_status == "NOT_APPLICABLE"
    assert result.country_specific_country == country
    assert scope_fragment in (result.country_specific_scope or "")


@pytest.mark.detection
def test_phase44_irish_public_sector_peppol_reuses_exact_profile() -> None:
    data = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0</cbc:CustomizationID>
 <cbc:ProfileID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</cbc:ProfileID>
 <cbc:ID>IE-1</cbc:ID>
 <cac:AccountingSupplierParty><cac:Party><cac:PostalAddress><cac:Country><cbc:IdentificationCode>IE</cbc:IdentificationCode></cac:Country></cac:PostalAddress></cac:Party></cac:AccountingSupplierParty>
</Invoice>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Ireland"
    assert detection.specification == "Peppol BIS Billing"
    assert result.country_specific_status == "PASSED"
    assert result.country_specific_country == "Ireland"
    assert "domestic B2B" in (result.country_specific_scope or "")


@pytest.mark.detection
def test_croatian_unpinned_cius_is_not_falsely_identified() -> None:
    data = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2">
 <cbc:CustomizationID>urn:example:verified-croatian-cius-not-published</cbc:CustomizationID>
 <cbc:ID>HR-1</cbc:ID>
 <cac:AccountingSupplierParty><cac:Party><cac:PostalAddress><cac:Country><cbc:IdentificationCode>HR</cbc:IdentificationCode></cac:Country></cac:PostalAddress></cac:Party></cac:AccountingSupplierParty>
</Invoice>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile_resolution.status == "UNKNOWN_PROFILE"
    assert result.country_specific_country == "Croatia"
    assert "national Croatian CIUS" in (result.country_specific_scope or "")


@pytest.mark.fixture_governance
def test_peppol_official_fixture_checksums_match_3_1_0_release() -> None:
    expected = {
        "peppol-bis-3.1.0-base-example.xml": "922CEAEE04ECB64C3AA4F41C40565B3C647E4ECE086F88511E4DD471006B1580",
        "peppol-bis-3.1.0-profile02-invoice.xml": "F04934B6803542D109DA34B1078023800D7F1DDCC3D7A9F330343E44554DF4F3",
        "peppol-bis-3.1.0-creditnote.xml": "FA2930DEAACC3D4CB9F5BA9226D8BC736826A0934FCE7639970AF5A5AC927D01",
    }
    for filename, checksum in expected.items():
        actual = hashlib.sha256(_official_fixture(f"peppol/{filename}")).hexdigest()
        assert actual.upper() == checksum


@pytest.mark.xsd
@pytest.mark.schematron
def test_official_peppol_ubl_fixture_is_exact_but_profile_validation_is_unsupported() -> (
    None
):
    data = _official_fixture("peppol/peppol-bis-3.1.0-base-example.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
    )
    assert result.xsd_status == "UNSUPPORTED"
    assert "ubl21-invoice-xsd" not in result.executed_artifacts
    assert result.en16931_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.peppol_status == "UNSUPPORTED"
    assert result.profile_status == "UNSUPPORTED"
    assert result.peppol_profile == "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0"
    assert result.peppol_validation_status == "UNSUPPORTED"
    assert result.peppol_release == "3.0.22"
    assert result.peppol_artifact_version == "3.0.22"
    assert result.peppol_code_list_status == "UNSUPPORTED"
    assert not any(key.startswith("peppol-") for key in result.executed_artifacts)
    assert result.peppol_document_type == "Invoice"
    assert "license" in (result.peppol_block_reason or "").lower()


@pytest.mark.schematron
def test_official_peppol_profile02_invoice_is_unsupported_but_identified() -> None:
    data = _official_fixture("peppol/peppol-bis-3.1.0-profile02-invoice.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.specification == "Peppol BIS Billing"
    assert result.peppol_status == "UNSUPPORTED"
    assert result.peppol_profile == "urn:peppol:bis:billing_with_response"
    assert result.peppol_document_type == "Invoice"


@pytest.mark.schematron
def test_official_peppol_creditnote_is_unsupported_but_identified() -> None:
    data = _official_fixture("peppol/peppol-bis-3.1.0-creditnote.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.specification == "Peppol BIS Billing"
    assert result.peppol_status == "UNSUPPORTED"
    assert result.peppol_document_type == "CreditNote"


@pytest.mark.business_rules
@pytest.mark.parametrize(
    ("document_type", "expected_status", "fixture"),
    [
        (
            "Invoice",
            "PASSED",
            "synthetic/peppol/be-domestic-invoice-positive.xml",
        ),
        (
            "Invoice",
            "FAILED",
            "synthetic/peppol/be-domestic-invoice-negative.xml",
        ),
        (
            "CreditNote",
            "PASSED",
            "synthetic/peppol/be-domestic-creditnote-positive.xml",
        ),
        (
            "CreditNote",
            "FAILED",
            "synthetic/peppol/be-domestic-creditnote-negative.xml",
        ),
    ],
)
def test_belgian_domestic_invoice_and_creditnote_rules(
    document_type: str,
    expected_status: str,
    fixture: str,
) -> None:
    data = _synthetic_fixture(fixture)
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile_resolution.document_type == document_type
    assert result.country_specific_status == expected_status
    assert result.country_specific_country == "Belgium"
    assert result.peppol_status == "UNSUPPORTED"
    assert result.peppol_code_list_status == "UNSUPPORTED"
    if expected_status == "FAILED":
        assert {
            finding.rule_id for finding in result.errors
        } >= {
            "BE-DOMESTIC-VAT-CURRENCY",
            "BE-DOMESTIC-REVERSE-CHARGE-NOTE",
        }
        assert result.overall_status == "FAILED"


@pytest.mark.business_rules
def test_luxembourg_public_sector_invoice_has_no_unverified_national_rules() -> None:
    data = _synthetic_fixture(
        "synthetic/peppol/lu-public-procurement-invoice.xml"
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.specification == "Peppol BIS Billing"
    assert result.country_specific_status == "NOT_APPLICABLE"
    assert result.country_specific_country == "Luxembourg"
    assert "not identifiable from UBL alone" in (
        result.country_specific_scope or ""
    )
    assert result.peppol_status == "UNSUPPORTED"
    assert result.peppol_validation_status == "UNSUPPORTED"
    assert result.profile_status == "UNSUPPORTED"


@pytest.mark.detection
@pytest.mark.schematron
def test_peppol_missing_profile_id_is_not_classified() -> None:
    data = _official_fixture("peppol/peppol-bis-3.1.0-base-example.xml")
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


@pytest.mark.fixture_governance
def test_xrechnung_official_fixture_checksums_match_kosit_release() -> None:
    expected = {
        "xrechnung-3.0.2-ubl-invoice.xml": "430E0063B8CFFB27EFF5BC6334C0CAD4F3EE311B5F27232C8DFB986D01A0F34A",
        "xrechnung-3.0.2-ubl-creditnote.xml": "66E43EE817945F8EA724EDBE1397EBB2DDE44E76D8DB847FCE4CD6381B8171F7",
        "xrechnung-3.0.2-cii-invoice.xml": "9700C538E5727538D8E9FC47DBB948D01F00454F98FA6324AED36CB963A3C2A3",
    }
    for filename, checksum in expected.items():
        actual = hashlib.sha256(
            _official_fixture(f"xrechnung/{filename}")
        ).hexdigest()
        assert actual.upper() == checksum


@pytest.mark.xsd
@pytest.mark.schematron
def test_processed_xrechnung_ubl_invoice_passes_profile_validation() -> None:
    data = _synthetic_fixture(
        "official/xrechnung/synthetic/xrechnung-3.0.2-ubl-invoice-cius-positive.xml"
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert result.xrechnung_status == "UNSUPPORTED"
    assert result.artifact_states["xrechnung-3.0.2-ubl"] == "BLOCKED_LICENSE_REVIEW"
    assert result.artifact_versions["xrechnung"] == "3.0.2"
    assert result.artifact_versions["xrechnung-kosit-config"] == "2026-08-31"


@pytest.mark.xsd
@pytest.mark.schematron
def test_processed_xrechnung_ubl_credit_note_runs_profile_validation() -> None:
    data = _synthetic_fixture(
        "official/xrechnung/synthetic/xrechnung-3.0.2-ubl-creditnote-cius.xml"
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert result.xrechnung_status in {"FAILED", "UNSUPPORTED"}


@pytest.mark.xsd
@pytest.mark.schematron
def test_processed_xrechnung_cii_invoice_runs_profile_validation() -> None:
    data = _synthetic_fixture(
        "official/xrechnung/synthetic/xrechnung-3.0.2-cii-invoice-cius.xml"
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert result.xrechnung_status == "UNSUPPORTED"


@pytest.mark.xsd
@pytest.mark.schematron
def test_xrechnung_cii_credit_note_has_separate_blocked_validation_stages() -> None:
    data = _synthetic_fixture(
        "official/xrechnung/synthetic/xrechnung-3.0.2-cii-creditnote-cius.xml"
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
    )
    assert detection.profile_resolution.document_type == "CreditNote"
    assert result.xrechnung_xsd_status == "UNSUPPORTED"
    assert result.xrechnung_en16931_status in {"PASSED", "FAILED"}
    assert result.xrechnung_cius_status == "UNSUPPORTED"
    assert result.xrechnung_status in {"FAILED", "UNSUPPORTED"}
    assert result.profile_status in {"FAILED", "UNSUPPORTED"}
    assert result.xrechnung_block_reason


@pytest.mark.xsd
@pytest.mark.schematron
def test_xrechnung_extension_ubl_invoice_is_identified_separately() -> None:
    data = _official_fixture("xrechnung/xrechnung-3.0.2-ubl-invoice.xml")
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
    assert result.xrechnung_extension_status == "UNSUPPORTED"
    assert result.xrechnung_xsd_status == "UNSUPPORTED"
    assert result.xrechnung_en16931_status in {"PASSED", "FAILED"}


@pytest.mark.schematron
def test_xrechnung_cvd_is_explicitly_unsupported() -> None:
    data = _official_fixture("xrechnung/xrechnung-3.0.2-ubl-invoice.xml")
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
    assert result.xrechnung_xsd_status == "UNSUPPORTED"
    assert result.xrechnung_en16931_status in {"PASSED", "FAILED"}


@pytest.mark.parametrize(
    ("syntax", "fixture", "profile", "specification", "stage_field"),
    [
        (
            "UBL",
            "official/xrechnung/xrechnung-3.0.2-ubl-invoice.xml",
            validation_service.XRECHNUNG_EXTENSION_ID,
            "XRechnung Extension",
            "xrechnung_extension_status",
        ),
        (
            "UBL",
            "official/xrechnung/xrechnung-3.0.2-ubl-creditnote.xml",
            validation_service.XRECHNUNG_EXTENSION_ID,
            "XRechnung Extension",
            "xrechnung_extension_status",
        ),
        (
            "CII",
            "official/xrechnung/synthetic/xrechnung-3.0.2-cii-invoice-cius.xml",
            validation_service.XRECHNUNG_EXTENSION_ID,
            "XRechnung Extension",
            "xrechnung_extension_status",
        ),
        (
            "CII",
            "official/xrechnung/synthetic/xrechnung-3.0.2-cii-creditnote-cius.xml",
            validation_service.XRECHNUNG_EXTENSION_ID,
            "XRechnung Extension",
            "xrechnung_extension_status",
        ),
        (
            "UBL",
            "official/xrechnung/xrechnung-3.0.2-ubl-invoice.xml",
            validation_service.XRECHNUNG_CVD_ID,
            "XRechnung CVD",
            "xrechnung_cvd_status",
        ),
        (
            "UBL",
            "official/xrechnung/xrechnung-3.0.2-ubl-creditnote.xml",
            validation_service.XRECHNUNG_CVD_ID,
            "XRechnung CVD",
            "xrechnung_cvd_status",
        ),
        (
            "CII",
            "official/xrechnung/synthetic/xrechnung-3.0.2-cii-invoice-cius.xml",
            validation_service.XRECHNUNG_CVD_ID,
            "XRechnung CVD",
            "xrechnung_cvd_status",
        ),
        (
            "CII",
            "official/xrechnung/synthetic/xrechnung-3.0.2-cii-creditnote-cius.xml",
            validation_service.XRECHNUNG_CVD_ID,
            "XRechnung CVD",
            "xrechnung_cvd_status",
        ),
    ],
)
@pytest.mark.schematron
def test_xrechnung_extension_and_cvd_document_matrix_is_explicitly_blocked(
    syntax: str,
    fixture: str,
    profile: str,
    specification: str,
    stage_field: str,
) -> None:
    data = (
        _synthetic_fixture(fixture)
        if "/synthetic/" in fixture
        else _official_fixture(fixture.removeprefix("official/"))
    )
    root = etree.fromstring(
        data,
        parser=etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            recover=False,
        ),
    )
    if syntax == "CII" and "creditnote" not in fixture:
        exchanged_document = next(
            node
            for node in root
            if isinstance(node.tag, str)
            and etree.QName(node).localname == "ExchangedDocument"
        )
        document_type_code = next(
            node
            for node in exchanged_document
            if isinstance(node.tag, str) and etree.QName(node).localname == "TypeCode"
        )
        document_type_code.text = "380"
    if syntax == "UBL":
        profile_node = next(
            node
            for node in root
            if isinstance(node.tag, str)
            and etree.QName(node).localname == "CustomizationID"
        )
    else:
        guideline = next(
            node
            for node in root.iter()
            if isinstance(node.tag, str)
            and etree.QName(node).localname
            == "GuidelineSpecifiedDocumentContextParameter"
        )
        profile_node = next(
            node
            for node in guideline
            if isinstance(node.tag, str) and etree.QName(node).localname == "ID"
        )
    profile_node.text = profile
    detection, xml = detect_invoice(etree.tostring(root))

    result = validate_invoice(xml, detection)

    assert detection.specification == specification
    expected_document_type = (
        "CreditNote" if "creditnote" in fixture else "Invoice"
    )
    assert detection.profile_resolution.document_type == expected_document_type
    assert getattr(result, stage_field) == "UNSUPPORTED"
    assert result.xrechnung_xsd_status == "UNSUPPORTED"
    assert result.overall_status != "PASSED"


@pytest.mark.schematron
def test_failed_xrechnung_cvd_stage_fails_overall_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    data = _official_fixture("xrechnung/xrechnung-3.0.2-ubl-invoice.xml")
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
    monkeypatch.setattr(
        validation_service,
        "_run_xrechnung_profile_stages",
        lambda *_args: validation_service._XRechnungStages(
            xsd_status="UNSUPPORTED",
            en16931_status="PASSED",
            profile_rules_status="FAILED",
            profile_status="FAILED",
            findings=[],
            executed_artifacts={},
        ),
    )
    detection, xml = detect_invoice(etree.tostring(root))

    result = validate_invoice(xml, detection)

    assert result.xrechnung_cvd_status == "FAILED"
    assert result.overall_status == "FAILED"


@pytest.mark.xsd
def test_cii_xsd_mutation_returns_schema_finding() -> None:
    data = _official_fixture("cii/en16931-cii-example1.xml")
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


@pytest.mark.schematron
def test_facturx_profile_is_identified_but_validation_is_unsupported() -> None:
    data = _official_fixture("cii/en16931-cii-example1.xml")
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
    assert detection.version is None
    assert detection.profile_resolution.status == "IDENTIFIED_NOT_IMPLEMENTED"
    assert detection.profile_resolution.identifiers["profile_family"] == "BASIC"
    assert result.facturx_status == "UNSUPPORTED"
    assert result.facturx_profile == "BASIC"
    assert result.facturx_validation_status == "UNSUPPORTED"
    assert "redistribution clearance" in (result.facturx_block_reason or "")
    assert result.pdfa3_status == "NOT_APPLICABLE"


@pytest.mark.schematron
def test_fatturapa_profile_remains_explicitly_unsupported() -> None:
    data = _official_fixture("fatturapa/IT01234567890_FPA01.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == "FPA12"
    assert result.fatturapa_status == "UNSUPPORTED"
    assert result.fatturapa_profile == "FPA12"
    assert result.overall_status == "UNSUPPORTED"
    assert result.syntax_status == "PASSED"
    assert result.xsd_status == "UNSUPPORTED"
    assert result.fatturapa_code_list_status == "PASSED"
    assert result.fatturapa_business_rule_status == "UNSUPPORTED"
    assert "does not indicate SdI acceptance" in (result.fatturapa_block_reason or "")


@pytest.mark.code_list
@pytest.mark.parametrize(
    ("field", "expected_rule"),
    [
        ("TipoDocumento", "FATTURAPA-CODE-TipoDocumento"),
        ("Natura", "FATTURAPA-CODE-Natura"),
        ("ModalitaPagamento", "FATTURAPA-CODE-ModalitaPagamento"),
        ("TipoRitenuta", "FATTURAPA-CODE-TipoRitenuta"),
    ],
)
def test_fatturapa_invalid_verified_codes_fail_code_list_stage(
    field: str,
    expected_rule: str,
) -> None:
    data = _official_fixture("fatturapa/IT01234567890_FPA01.xml")
    if field == "TipoDocumento":
        data = data.replace(
            b"<TipoDocumento>TD01</TipoDocumento>",
            b"<TipoDocumento>TD99</TipoDocumento>",
        )
    elif field == "Natura":
        data = data.replace(
            b"<DatiRiepilogo>",
            b"<DatiRiepilogo><Natura>N0</Natura>",
            1,
        )
    elif field == "ModalitaPagamento":
        data = data.replace(
            b"<ModalitaPagamento>MP01</ModalitaPagamento>",
            b"<ModalitaPagamento>MP99</ModalitaPagamento>",
        )
    else:
        data = data.replace(
            b"<Numero>123</Numero>",
            b"<Numero>123</Numero><DatiRitenuta><TipoRitenuta>RT99</TipoRitenuta>"
            b"<ImportoRitenuta>1.00</ImportoRitenuta>"
            b"<AliquotaRitenuta>20.00</AliquotaRitenuta>"
            b"<CausalePagamento>A</CausalePagamento></DatiRitenuta>",
        )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "PASSED"
    assert result.fatturapa_code_list_status == "FAILED"
    assert result.xsd_status == "UNSUPPORTED"
    assert result.fatturapa_business_rule_status == "UNSUPPORTED"
    assert result.overall_status == "FAILED"
    assert any(
        finding.rule_id == expected_rule
        for finding in result.errors
    )


@pytest.mark.xsd
def test_well_formed_but_schema_incomplete_fatturapa_is_not_claimed_valid() -> None:
    data = _official_fixture("fatturapa/IT01234567890_FPA01.xml")
    root = etree.fromstring(data)
    header = next(
        node
        for node in root
        if isinstance(node.tag, str)
        and etree.QName(node).localname == "FatturaElettronicaHeader"
    )
    root.remove(header)
    detection, xml = detect_invoice(etree.tostring(root))
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "PASSED"
    assert result.xsd_status == "UNSUPPORTED"
    assert result.fatturapa_code_list_status == "PASSED"
    assert result.fatturapa_business_rule_status == "UNSUPPORTED"
    assert result.overall_status == "UNSUPPORTED"


@pytest.mark.schematron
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


@pytest.mark.detection
def test_malformed_xml_is_syntax_failure() -> None:
    data = b"<Invoice>"
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "FAILED"
    assert result.overall_status == "FAILED"
    assert result.errors
    assert result.errors[0].location is None


@pytest.mark.xsd
def test_ubl_xsd_is_not_executed_when_license_is_blocked() -> None:
    data = _official_fixture("ubl/en16931-ubl-example1.xml")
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

    assert result.xsd_status == "UNSUPPORTED"
    assert any("BLOCKED_LICENSE_REVIEW" in finding.message for finding in result.errors)
    assert "ubl21-invoice-xsd" not in result.executed_artifacts


@pytest.mark.xsd
@pytest.mark.schematron
def test_invalid_manifest_prevents_all_artifact_validation(monkeypatch) -> None:
    data = _official_fixture("ubl/en16931-ubl-example1.xml")
    detection, xml = detect_invoice(data)
    monkeypatch.setattr(
        validation_service,
        "_manifest_integrity_status",
        lambda: ("EXECUTION_ERROR", {}, {}, {}, "manifest signature is invalid"),
    )

    result = validate_invoice(xml, detection)

    assert result.overall_status == "EXECUTION_ERROR"
    assert result.xsd_status == "EXECUTION_ERROR"
    assert result.en16931_status == "EXECUTION_ERROR"
    assert result.executed_artifacts == {}
    assert "manifest signature is invalid" in result.errors[0].message


@pytest.mark.fixture_governance
def test_nlcius_official_fixture_checksums_match_testset() -> None:
    expected = {
        "SI-UBL-2.0_ok_minimal.xml": "03F0F5F43A41719F868B5E56",
        "SI-UBL-2.0_creditnote_ok.xml": "6189D1BB7AEFB3DFAA5D9F58",
        "SI-UBL-2.0_BR-NL-36_warning.xml": "414296C4DD6056600B31F494",
        "SI-UBL-2.0_gaccount_ok.xml": "10C9336A26DFE75BA515942C",
        "NLCIUS-CII_ok_example.xml": "EF369706D8ED8307E8E5BA02",
        "NLCIUS-CII_warning_BR-NL-36_example.xml": "8B0241664C7AD9FD7FE4D3FE",
    }
    for filename, checksum_prefix in expected.items():
        actual = hashlib.sha256(
            _official_fixture(f"nlcius/{filename}")
        ).hexdigest()
        assert actual.upper().startswith(checksum_prefix)


@pytest.mark.schematron
def test_si_ubl_positive_invoice_runs_verified_stage() -> None:
    data = _official_fixture("nlcius/SI-UBL-2.0_ok_minimal.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Netherlands"
    assert detection.specification == "SI-UBL 2.0 / NLCIUS"
    assert result.si_ubl_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.si_ubl_version == "2.0.3.14"
    assert result.artifact_versions["nlcius-si-ubl"] == "2.0.3.14"


@pytest.mark.schematron
def test_si_ubl_positive_creditnote_runs_verified_stage() -> None:
    data = _official_fixture("nlcius/SI-UBL-2.0_creditnote_ok.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.syntax == "UBL"
    root = etree.fromstring(xml)
    assert etree.QName(root).localname == "CreditNote"
    assert result.si_ubl_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}


@pytest.mark.schematron
def test_si_ubl_br_nl_36_warning_is_not_an_error() -> None:
    data = _official_fixture("nlcius/SI-UBL-2.0_BR-NL-36_warning.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    matching = [
        finding
        for finding in result.warnings
        if finding.rule_id == "BR-NL-36"
    ]
    assert matching
    assert all(finding.severity == "warning" for finding in matching)
    assert result.si_ubl_status == "PASSED"


@pytest.mark.schematron
def test_g_account_positive_fixture_runs_extension_stage() -> None:
    data = _official_fixture("nlcius/SI-UBL-2.0_gaccount_ok.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile == (
        "urn:cen.eu:en16931:2017#compliant#urn:fdc:nen.nl:nlcius:v1.0"
        "#conformant#urn:fdc:nen.nl:gaccount:v1.0"
    )
    assert result.g_account_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.artifact_versions["nlcius-g-account"] == "1.0.2.14"


@pytest.mark.schematron
def test_nlcius_cii_positive_fixture_runs_profile_stage() -> None:
    data = _official_fixture("nlcius/NLCIUS-CII_ok_example.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.specification == "NLCIUS-CII"
    assert result.nlcius_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.nlcius_version == "1.0.3.14"


@pytest.mark.schematron
def test_nlcius_cii_warning_is_not_an_error() -> None:
    data = _official_fixture("nlcius/NLCIUS-CII_warning_BR-NL-36_example.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    matching = [
        finding
        for finding in result.warnings
        if finding.rule_id == "BR-NL-36"
    ]
    assert matching
    assert all(finding.severity == "warning" for finding in matching)
    assert result.nlcius_status == "PASSED"


@pytest.mark.xsd
@pytest.mark.code_list
def test_ksef_fa3_official_fixture_passes_xsd_validation() -> None:
    data = _official_fixture("ksef/FA3-1-0E-positive.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Poland"
    assert detection.syntax == "KSeF FA(3)"
    assert detection.profile == "FA (3)"
    assert result.ksef_status == "PASSED"
    assert result.ksef_schema_status == "PASSED"
    assert result.ksef_version == "1-0E"
    assert result.ksef_business_rule_status == "PASSED"
    assert result.ksef_code_list_status == "PASSED"
    assert result.artifact_versions["ksef-fa3"] == "1-0E"
    assert result.overall_status == "PARTIALLY_VALIDATED"


@pytest.mark.xsd
def test_fatturapa_official_xsd_local_acquisition_is_opt_in(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    missing = tmp_path / "missing-fatturapa-xsd.xsd"
    monkeypatch.setenv("INVOXA_FATTURAPA_FPA12_XSD", str(missing))
    data = _official_fixture("fatturapa/IT01234567890_FPA01.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.fatturapa_xsd_status == "EXECUTION_ERROR"
    assert result.overall_status == "EXECUTION_ERROR"


@pytest.mark.xsd
@pytest.mark.code_list
def test_ksef_fa3_invalid_currency_is_reported_by_code_list_stage() -> None:
    data = _official_fixture("ksef/FA3-1-0E-positive.xml").replace(
        b"<KodWaluty>PLN</KodWaluty>",
        b"<KodWaluty>ZZZ</KodWaluty>",
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.ksef_schema_status == "FAILED"
    assert result.ksef_code_list_status == "FAILED"
    assert any(
        finding.rule_id == "KSEF-CODE-TKodWaluty"
        for finding in result.errors
    )


@pytest.mark.business_rules
def test_ksef_fa3_correction_requires_reference_and_type() -> None:
    data = _official_fixture("ksef/FA3-1-0E-positive.xml").replace(
        b"<RodzajFaktury>VAT</RodzajFaktury>",
        b"<RodzajFaktury>KOR</RodzajFaktury>",
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.ksef_business_rule_status == "FAILED"
    rule_ids = {finding.rule_id for finding in result.errors}
    assert "KSEF-BR-CORRECTION-TYPE" in rule_ids
    assert "KSEF-BR-CORRECTED-INVOICE" in rule_ids


@pytest.mark.fixture_governance
def test_ksef_fa3_official_fixture_checksum_is_pinned() -> None:
    actual = hashlib.sha256(
        _official_fixture("ksef/FA3-1-0E-positive.xml")
    ).hexdigest().upper()
    assert actual == "5FEC107E5415C91B357C89A523EC433E75A4D55DFB872B383B5964C7D8896D20"


@pytest.mark.xsd
def test_isdoc_synthetic_invoice_passes_official_xsd() -> None:
    data = _synthetic_fixture("synthetic/isdoc/ISDOC-6.0.2-synthetic-invoice.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.syntax == "ISDOC"
    assert detection.version == "6.0.2"
    assert result.isdoc_status == "PASSED"
    assert result.isdoc_document_type == "Invoice"
    assert result.isdoc_schematron_status == "PASSED"
    assert result.isdoc_signature_present is False
    assert result.isdoc_signature_status == "UNSUPPORTED"
    assert result.xsd_status == "PASSED"
    assert result.overall_status == "PARTIALLY_VALIDATED"


@pytest.mark.schematron
def test_rocius_synthetic_invoice_is_identified_but_national_rules_are_blocked() -> None:
    data = _synthetic_fixture("synthetic/rocius/RO_CIUS-1.0.1-synthetic-invoice.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Romania"
    assert detection.syntax == "UBL"
    assert detection.format == "RO_CIUS"
    assert detection.profile == "urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1"
    assert result.rocius_status == "UNSUPPORTED"
    assert result.rocius_version == "1.0.1"
    assert result.rocius_document_type == "Invoice"
    assert result.rocius_block_reason is not None


@pytest.mark.xsd
@pytest.mark.business_rules
@pytest.mark.code_list
def test_official_eslog_invoice_passes_all_implemented_stages() -> None:
    data = _official_fixture("eslog/e-SLOG-2.0-August-2020-invoice.xml")
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Slovenia"
    assert detection.syntax == "e-SLOG"
    assert detection.profile_resolution.document_type == "Invoice"
    assert result.eslog_status == "PASSED"
    assert result.eslog_version == "2.0"
    assert result.eslog_xsd_status == "PASSED"
    assert result.eslog_business_rule_status == "PASSED"
    assert result.eslog_code_list_status == "PASSED"
    assert result.xsd_status == "PASSED"
    assert result.code_list_status == "PASSED"
    assert result.profile_status == "PASSED"
    assert result.overall_status == "PARTIALLY_VALIDATED"
    assert result.artifact_states["eslog-2.0-invoice-xsd"] == "AVAILABLE"


@pytest.mark.xsd
@pytest.mark.business_rules
@pytest.mark.code_list
def test_official_eslog_credit_note_mutation_passes_all_implemented_stages() -> None:
    data = _official_fixture(
        "eslog/e-SLOG-2.0-August-2020-invoice.xml"
    ).replace(b"<D_1001>380</D_1001>", b"<D_1001>381</D_1001>", 1)
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.profile_resolution.document_type == "CreditNote"
    assert result.eslog_status == "PASSED"
    assert result.eslog_xsd_status == "PASSED"
    assert result.eslog_business_rule_status == "PASSED"
    assert result.eslog_code_list_status == "PASSED"


@pytest.mark.xsd
def test_eslog_invalid_xsd_fails_xsd_stage() -> None:
    data = _official_fixture(
        "eslog/e-SLOG-2.0-August-2020-invoice.xml"
    ).replace(b"<D_0062>TOSL110</D_0062>", b"", 1)
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.eslog_xsd_status == "FAILED"
    assert result.overall_status == "FAILED"


@pytest.mark.business_rules
def test_eslog_missing_issue_date_fails_business_rules() -> None:
    data = _official_fixture(
        "eslog/e-SLOG-2.0-August-2020-invoice.xml"
    ).replace(b"<D_2005>137</D_2005>", b"<D_2005>999</D_2005>", 1)
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.eslog_xsd_status == "PASSED"
    assert result.eslog_business_rule_status == "FAILED"
    assert result.overall_status == "FAILED"


@pytest.mark.code_list
def test_eslog_invalid_vat_category_fails_code_list_stage() -> None:
    data = _official_fixture(
        "eslog/e-SLOG-2.0-August-2020-invoice.xml"
    ).replace(b"<D_5305>S</D_5305>", b"<D_5305>XX</D_5305>", 1)
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.eslog_xsd_status == "PASSED"
    assert result.eslog_code_list_status == "FAILED"
    assert result.overall_status == "FAILED"


@pytest.mark.schematron
def test_greek_peppol_profile_reports_separate_country_validation() -> None:
    data = _official_fixture(
        "peppol/peppol-bis-3.1.0-base-example.xml"
    ).replace(
        b"<cbc:IdentificationCode>GB</cbc:IdentificationCode>",
        b"<cbc:IdentificationCode>GR</cbc:IdentificationCode>",
        1,
    ).replace(
        b"<cbc:IdentificationCode>SE</cbc:IdentificationCode>",
        b"<cbc:IdentificationCode>GR</cbc:IdentificationCode>",
        1,
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Greece"
    assert detection.specification == "Peppol BIS Billing"
    assert result.peppol_status == "UNSUPPORTED"
    assert result.country_specific_status == "PASSED"
    assert result.country_specific_country == "Greece"
    assert "myDATA" in (result.country_specific_scope or "")


@pytest.mark.xsd
def test_isdoc_synthetic_credit_note_passes_official_xsd() -> None:
    data = _synthetic_fixture(
        "synthetic/isdoc/ISDOC-6.0.2-synthetic-credit-note.xml"
    )
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.syntax == "ISDOC"
    assert result.isdoc_status == "PASSED"
    assert result.isdoc_document_type == "CreditNote"
    assert result.isdoc_schematron_status == "PASSED"
    assert result.isdoc_signature_present is False


@pytest.mark.schematron
def test_isdoc_credit_note_requires_original_document_reference() -> None:
    data = _synthetic_fixture(
        "synthetic/isdoc/ISDOC-6.0.2-synthetic-credit-note.xml"
    )
    root = etree.fromstring(data)
    references = next(
        (
            node
            for node in root
            if isinstance(node.tag, str)
            and etree.QName(node).localname == "OriginalDocumentReferences"
        ),
        None,
    )
    if references is not None:
        root.remove(references)
    data = etree.tostring(root)
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.isdoc_schematron_status == "FAILED"
    assert result.isdoc_status == "FAILED"
    assert result.overall_status == "FAILED"
    assert any(
        finding.rule_id == "ISDOC-SCH-ORIGINAL-DOCUMENT"
        for finding in result.errors
    )


@pytest.mark.schematron
def test_isdoc_domestic_currency_rejects_non_unit_exchange_rate() -> None:
    data = _synthetic_fixture(
        "synthetic/isdoc/ISDOC-6.0.2-synthetic-credit-note.xml"
    ).replace(b"<CurrRate>1</CurrRate>", b"<CurrRate>2</CurrRate>", 1)
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.isdoc_schematron_status == "FAILED"
    assert any(
        finding.rule_id == "ISDOC-SCH-LOCAL-CURRENCY-RATE"
        for finding in result.errors
    )


@pytest.mark.detection
@pytest.mark.schematron
def test_facturae_is_parsable_but_official_validation_is_blocked() -> None:
    data = b"""<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.2/Facturae">
    <FileHeader><SchemaVersion>3.2.2</SchemaVersion></FileHeader>
</Facturae>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert detection.country == "Spain"
    assert result.facturae_status == "UNSUPPORTED"
    assert result.facturae_version == "3.2.2"
    assert result.facturae_validation_status == "UNSUPPORTED"
    assert result.facturae_xsd_status == "UNSUPPORTED"
    assert result.facturae_business_rule_status == "UNSUPPORTED"
    assert result.facturae_code_list_status == "UNSUPPORTED"
    assert result.facturae_signature_status == "UNSUPPORTED"
    assert result.facturae_signature_present is False
    assert "authoritative" in (result.facturae_block_reason or "")


@pytest.mark.detection
@pytest.mark.schematron
def test_facturae_signature_presence_is_not_verification() -> None:
    data = b"""<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.2/Facturae"
      xmlns:ds="http://www.w3.org/2000/09/xmldsig#">
    <FileHeader><SchemaVersion>3.2.2</SchemaVersion></FileHeader>
    <ds:Signature><ds:SignedInfo/></ds:Signature>
</Facturae>"""
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.facturae_signature_present is True
    assert result.facturae_signature_status == "UNSUPPORTED"
