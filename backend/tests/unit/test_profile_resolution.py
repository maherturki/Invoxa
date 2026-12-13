from pathlib import Path

import pytest
from conftest import read_fixture

from app.detection.detector import detect_invoice
from app.validation.manifest import select_validation_release

pytestmark = pytest.mark.detection

FIXTURES = Path(__file__).parent.parent / "fixtures" / "official"


def _ubl(
    customization_id: str | None = None,
    profile_id: str | None = None,
    *,
    document: str = "Invoice",
    namespace_version: str = "2",
    type_code: str | None = None,
) -> bytes:
    basic = "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
    parts = [
        f'<{document} xmlns="urn:oasis:names:specification:ubl:schema:xsd:{document}-{namespace_version}" xmlns:cbc="{basic}">'
    ]
    if type_code:
        parts.append(f"<cbc:InvoiceTypeCode>{type_code}</cbc:InvoiceTypeCode>")
    if customization_id:
        parts.append(f"<cbc:CustomizationID>{customization_id}</cbc:CustomizationID>")
    if profile_id:
        parts.append(f"<cbc:ProfileID>{profile_id}</cbc:ProfileID>")
    parts.append(f"</{document}>")
    return "".join(parts).encode()


def _cii(guideline_id: str | None = None, type_code: str = "380") -> bytes:
    guideline = (
        f"<ram:GuidelineSpecifiedDocumentContextParameter><ram:ID>{guideline_id}</ram:ID></ram:GuidelineSpecifiedDocumentContextParameter>"
        if guideline_id
        else ""
    )
    return (
        '<rsm:CrossIndustryInvoice xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100" '
        'xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100">'
        f"<rsm:ExchangedDocumentContext>{guideline}</rsm:ExchangedDocumentContext>"
        f"<rsm:ExchangedDocument><ram:TypeCode>{type_code}</ram:TypeCode></rsm:ExchangedDocument>"
        "</rsm:CrossIndustryInvoice>"
    ).encode()


def test_generic_ubl_and_cii_do_not_imply_a_country() -> None:
    ubl, _ = detect_invoice(_ubl())
    cii, _ = detect_invoice(_cii())

    assert ubl.profile_resolution.status == "GENERIC_SYNTAX"
    assert cii.profile_resolution.status == "GENERIC_SYNTAX"
    assert ubl.country is None
    assert cii.country is None


@pytest.mark.parametrize(
    ("country_code", "country"),
    [
        ("AT", "Austria"),
        ("BE", "Belgium"),
        ("BG", "Bulgaria"),
        ("HR", "Croatia"),
        ("CY", "Cyprus"),
        ("CZ", "Czech Republic"),
        ("DK", "Denmark"),
        ("EE", "Estonia"),
        ("FI", "Finland"),
        ("FR", "France"),
        ("DE", "Germany"),
        ("GR", "Greece"),
        ("HU", "Hungary"),
        ("IE", "Ireland"),
        ("IT", "Italy"),
        ("LV", "Latvia"),
        ("LT", "Lithuania"),
        ("LU", "Luxembourg"),
        ("MT", "Malta"),
        ("NL", "Netherlands"),
        ("PL", "Poland"),
        ("PT", "Portugal"),
        ("RO", "Romania"),
        ("SK", "Slovakia"),
        ("SI", "Slovenia"),
        ("ES", "Spain"),
        ("SE", "Sweden"),
    ],
)
def test_all_eu_member_states_resolve_from_ubl_party_country(
    country_code: str,
    country: str,
) -> None:
    data = f"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0</cbc:CustomizationID>
 <cbc:ProfileID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</cbc:ProfileID>
 <cac:AccountingSupplierParty><cac:Party><cac:PostalAddress><cac:Country><cbc:IdentificationCode>{country_code}</cbc:IdentificationCode></cac:Country></cac:PostalAddress></cac:Party></cac:AccountingSupplierParty>
</Invoice>""".encode()
    detection, _ = detect_invoice(data)

    assert detection.country == country
    assert detection.specification == "Peppol BIS Billing"


@pytest.mark.parametrize(
    ("country_code", "country"),
    [
        ("LV", "Latvia"),
        ("SK", "Slovakia"),
        ("IE", "Ireland"),
        ("BG", "Bulgaria"),
    ],
)
@pytest.mark.parametrize("document", ["Invoice", "CreditNote"])
def test_phase44_peppol_party_countries_resolve_to_shared_profile(
    country_code: str,
    country: str,
    document: str,
) -> None:
    line_name = "InvoiceLine" if document == "Invoice" else "CreditNoteLine"
    quantity_name = "InvoicedQuantity" if document == "Invoice" else "CreditedQuantity"
    data = f"""<{document} xmlns="urn:oasis:names:specification:ubl:schema:xsd:{document}-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0</cbc:CustomizationID>
 <cbc:ProfileID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</cbc:ProfileID>
 <cbc:ID>{country_code}-1</cbc:ID>
 <cac:AccountingSupplierParty><cac:Party><cac:PostalAddress><cac:Country><cbc:IdentificationCode>{country_code}</cbc:IdentificationCode></cac:Country></cac:PostalAddress></cac:Party></cac:AccountingSupplierParty>
 <cac:{line_name}><cbc:ID>1</cbc:ID><cbc:{quantity_name}>1</cbc:{quantity_name}></cac:{line_name}>
</{document}>""".encode()
    detection, _ = detect_invoice(data)

    assert detection.country == country
    assert detection.specification == "Peppol BIS Billing"
    assert detection.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert detection.profile_resolution.document_type == document


@pytest.mark.parametrize(
    ("country_code", "country"),
    [
        ("LV", "Latvia"),
        ("SK", "Slovakia"),
        ("IE", "Ireland"),
        ("BG", "Bulgaria"),
    ],
)
def test_phase44_en16931_ubl_party_countries_reuse_generic_profile(
    country_code: str,
    country: str,
) -> None:
    data = f"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017</cbc:CustomizationID>
 <cac:AccountingCustomerParty><cac:Party><cac:PostalAddress><cac:Country><cbc:IdentificationCode>{country_code}</cbc:IdentificationCode></cac:Country></cac:PostalAddress></cac:Party></cac:AccountingCustomerParty>
</Invoice>""".encode()
    detection, _ = detect_invoice(data)

    assert detection.country == country
    assert detection.specification == "EN 16931"
    assert detection.profile_resolution.status == "IDENTIFIED_SUPPORTED"


@pytest.mark.parametrize(
    ("country_code", "country"),
    [
        ("LV", "Latvia"),
        ("SK", "Slovakia"),
        ("IE", "Ireland"),
        ("BG", "Bulgaria"),
    ],
)
def test_phase44_en16931_cii_party_countries_reuse_generic_profile(
    country_code: str,
    country: str,
) -> None:
    data = f"""<rsm:CrossIndustryInvoice
 xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100"
 xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100">
 <rsm:ExchangedDocumentContext><ram:GuidelineSpecifiedDocumentContextParameter><ram:ID>urn:cen.eu:en16931:2017</ram:ID></ram:GuidelineSpecifiedDocumentContextParameter></rsm:ExchangedDocumentContext>
 <rsm:SupplyChainTradeTransaction>
  <ram:ApplicableHeaderTradeAgreement><ram:SellerTradeParty><ram:PostalTradeAddress><ram:CountryID>{country_code}</ram:CountryID></ram:PostalTradeAddress></ram:SellerTradeParty></ram:ApplicableHeaderTradeAgreement>
 </rsm:SupplyChainTradeTransaction>
</rsm:CrossIndustryInvoice>""".encode()
    detection, _ = detect_invoice(data)

    assert detection.country == country
    assert detection.syntax == "UN/CEFACT CII"
    assert detection.specification == "EN 16931"
    assert detection.profile_resolution.status == "IDENTIFIED_SUPPORTED"


@pytest.mark.parametrize(
    ("path", "syntax"),
    [
        (FIXTURES / "ubl" / "en16931-ubl-example1.xml", "UBL"),
        (FIXTURES / "cii" / "en16931-cii-example1.xml", "UN/CEFACT CII"),
    ],
)
def test_en16931_is_identified_for_each_syntax(path: Path, syntax: str) -> None:
    relative_path = path.relative_to(FIXTURES.parent).as_posix()
    detection, _ = detect_invoice(
        read_fixture(relative_path, require_official=True)
    )

    assert detection.syntax == syntax
    assert detection.specification == "EN 16931"
    assert detection.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert detection.profile_resolution.selected_profile is not None
    assert detection.profile_resolution.version is None
    assert detection.country is None


def test_peppol_requires_both_identifiers_and_retains_candidates() -> None:
    customization = (
        "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
    )
    valid, _ = detect_invoice(
        _ubl(customization, "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0")
    )
    ambiguous, _ = detect_invoice(_ubl(customization))

    assert valid.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert valid.profile_resolution.identifiers["profile_id"] == (
        "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0"
    )
    assert ambiguous.profile_resolution.status == "AMBIGUOUS"
    assert len(ambiguous.profile_resolution.candidates) == 2
    assert ambiguous.profile_resolution.selected_profile is None


@pytest.mark.parametrize(
    ("document", "profile_id", "expected_status"),
    [
        (
            "Invoice",
            "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
            "IDENTIFIED_SUPPORTED",
        ),
        (
            "CreditNote",
            "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
            "IDENTIFIED_SUPPORTED",
        ),
        (
            "Invoice",
            "urn:peppol:bis:billing_with_response",
            "IDENTIFIED_SUPPORTED",
        ),
        (
            "CreditNote",
            "urn:peppol:bis:billing_with_response",
            "AMBIGUOUS",
        ),
    ],
)
def test_peppol_profile_identification_is_exact_by_document_type(
    document: str,
    profile_id: str,
    expected_status: str,
) -> None:
    customization = (
        "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
    )
    detection, _ = detect_invoice(_ubl(customization, profile_id, document=document))

    assert detection.profile_resolution.status == expected_status
    assert (detection.specification == "Peppol BIS Billing") == (
        expected_status == "IDENTIFIED_SUPPORTED"
    )


def test_conflicting_en16931_and_peppol_identifiers_remain_ambiguous() -> None:
    ambiguous, _ = detect_invoice(
        _ubl(
            "urn:cen.eu:en16931:2017",
            "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
        )
    )

    assert ambiguous.profile_resolution.status == "AMBIGUOUS"
    assert ambiguous.profile_resolution.selected_profile is None
    assert {
        candidate.specification
        for candidate in ambiguous.profile_resolution.candidates
    } == {"EN 16931", "Peppol BIS Billing"}


@pytest.mark.parametrize(
    ("syntax", "type_code", "document_type"),
    [
        ("UBL", "381", "CreditNote"),
        ("UBL", "383", "DebitNote"),
        ("UBL", "384", "Correction"),
        ("CII", "381", "CreditNote"),
        ("CII", "383", "DebitNote"),
        ("CII", "384", "Correction"),
    ],
)
def test_source_document_type_codes_are_included_in_resolution(
    syntax: str,
    type_code: str,
    document_type: str,
) -> None:
    payload = (
        _ubl(type_code=type_code)
        if syntax == "UBL"
        else _cii(type_code=type_code)
    )
    detection, _ = detect_invoice(payload)

    assert detection.profile_resolution.document_type == document_type
    assert detection.profile_resolution.identifiers["document_type_code"] == type_code


def test_unknown_cii_guideline_is_preserved_without_profile_selection() -> None:
    detection, _ = detect_invoice(_cii("urn:vendor:unknown:profile:1"))

    assert detection.profile_resolution.status == "UNKNOWN_PROFILE"
    assert detection.profile_resolution.selected_profile is None
    assert detection.profile_resolution.identifiers["guideline_id"] == (
        "urn:vendor:unknown:profile:1"
    )


def test_generic_syntax_does_not_select_an_en16931_validation_release() -> None:
    assert select_validation_release("UBL", None, "Invoice") is None
    assert select_validation_release("UN/CEFACT CII", None, "Invoice") is None
    assert select_validation_release("UBL", "EN16931", "Invoice")["id"] == (
        "en16931-ubl-1.3.17"
    )
    assert select_validation_release(
        "UN/CEFACT CII", "EN16931", "Invoice"
    )["id"] == "en16931-cii-1.3.17"


@pytest.mark.parametrize(
    ("path", "specification", "official"),
    [
        (
            FIXTURES
            / "xrechnung"
            / "synthetic"
            / "xrechnung-3.0.2-ubl-invoice-cius-positive.xml",
            "XRechnung",
            False,
        ),
        (
            FIXTURES
            / "xrechnung"
            / "synthetic"
            / "xrechnung-3.0.2-cii-invoice-cius.xml",
            "XRechnung",
            False,
        ),
        (
            FIXTURES / "nlcius" / "SI-UBL-2.0_ok_minimal.xml",
            "SI-UBL 2.0 / NLCIUS",
            True,
        ),
        (FIXTURES / "nlcius" / "NLCIUS-CII_ok_example.xml", "NLCIUS-CII", True),
        (FIXTURES / "ksef" / "FA3-1-0E-positive.xml", "KSeF", True),
    ],
)
def test_existing_country_and_network_profiles_resolve_without_regression(
    path: Path, specification: str, official: bool
) -> None:
    relative_path = path.relative_to(FIXTURES.parent).as_posix()
    detection, _ = detect_invoice(
        read_fixture(relative_path, require_official=official)
    )

    assert detection.specification == specification
    assert detection.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert detection.profile_resolution.selected_profile is not None


@pytest.mark.parametrize(
    "guideline",
    [
        "urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:1p0:basic",
        "urn:zugferd.de:2p0:basicwl",
    ],
)
def test_facturx_and_zugferd_profiles_do_not_imply_country_or_compliance(
    guideline: str,
) -> None:
    detection, _ = detect_invoice(_cii(guideline))

    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.country is None
    assert detection.profile_resolution.status == "IDENTIFIED_NOT_IMPLEMENTED"
    assert detection.profile_resolution.version is None
    assert detection.profile_resolution.selected_profile is not None
    assert "not implemented" in (
        detection.profile_resolution.selected_profile.reason or ""
    )


def test_fatturapa_profile_and_facturae_identification_states() -> None:
    fatturapa, _ = detect_invoice(
        b'<FatturaElettronica xmlns="http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2" versione="FPR12"/>'
    )
    facturae, _ = detect_invoice(
        b'<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.2/Facturae"/>'
    )

    assert fatturapa.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert facturae.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert facturae.profile_resolution.selected_profile is not None
    assert facturae.profile_resolution.selected_profile.profile.endswith(
        "/v3.2.2/Facturae"
    )
    credit_note, _ = detect_invoice(
        b"""<FatturaElettronica xmlns="http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2" versione="FPR12">
          <FatturaElettronicaBody><DatiGenerali><DatiGeneraliDocumento><TipoDocumento>TD04</TipoDocumento></DatiGeneraliDocumento></DatiGenerali></FatturaElettronicaBody>
        </FatturaElettronica>"""
    )
    assert credit_note.profile_resolution.document_type == "CreditNote"


def test_unknown_profiles_and_versions_are_never_selected_as_supported() -> None:
    unknown, _ = detect_invoice(_ubl("urn:vendor:invoice:custom:9"))
    unsupported_version, _ = detect_invoice(
        _ubl(
            "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_2.3"
        )
    )
    unknown_xrechnung_variant, _ = detect_invoice(
        _ubl(
            "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0#conformant#urn:vendor:extension"
        )
    )
    unknown_peppol_release, _ = detect_invoice(
        _ubl(
            "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:4.0",
            "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
        )
    )
    unknown_ksef, _ = detect_invoice(
        read_fixture(
            "official/ksef/FA3-1-0E-positive.xml",
            require_official=True,
        ).replace(b'wersjaSchemy="1-0E"', b'wersjaSchemy="1-0F"')
    )
    unknown_nlcius, _ = detect_invoice(
        _ubl("urn:cen.eu:en16931:2017#compliant#urn:fdc:nen.nl:nlcius:v2.0")
    )
    known_rocius, _ = detect_invoice(
        _ubl(
            "urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1"
        )
    )
    unknown_rocius, _ = detect_invoice(
        _ubl(
            "urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.2"
        )
    )
    unknown_ubl_release, _ = detect_invoice(_ubl(namespace_version="3"))
    unknown_fatturapa_profile, _ = detect_invoice(
        b'<FatturaElettronica xmlns="http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2" versione="FPR13"/>'
    )

    assert unknown.profile_resolution.status == "UNKNOWN_PROFILE"
    assert unknown.profile_resolution.identifiers["customization_id"] == (
        "urn:vendor:invoice:custom:9"
    )
    assert unsupported_version.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert unsupported_version.profile_resolution.selected_profile is None
    assert unknown_xrechnung_variant.profile_resolution.status == (
        "IDENTIFIED_NOT_IMPLEMENTED"
    )
    assert unknown_peppol_release.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert unknown_ksef.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert unknown_nlcius.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert known_rocius.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert unknown_rocius.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert unknown_ubl_release.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert unknown_fatturapa_profile.profile_resolution.status == "UNSUPPORTED_VERSION"


def test_document_types_and_malformed_identifiers_are_explicit() -> None:
    credit_note, _ = detect_invoice(_ubl(document="CreditNote"))
    cii_credit_note, _ = detect_invoice(_cii(type_code="381"))
    malformed, _ = detect_invoice(b"<Invoice><cbc:CustomizationID>broken")

    assert credit_note.profile_resolution.status == "GENERIC_SYNTAX"
    assert credit_note.profile_resolution.document_type == "CreditNote"
    assert cii_credit_note.profile_resolution.document_type == "CreditNote"
    assert cii_credit_note.profile_resolution.evidence
    assert malformed.profile_resolution.status == "UNRECOGNIZED"
    assert malformed.profile_resolution.reason is not None
