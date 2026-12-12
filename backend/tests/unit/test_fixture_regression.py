import pytest
from conftest import read_fixture

from app.detection.detector import detect_invoice, parse_xml_secure
from app.formats.cii import parse_cii
from app.formats.ebinterface import parse_ebinterface
from app.formats.ubl import parse_ubl
from app.validation.service import validate_invoice

pytestmark = [pytest.mark.detection, pytest.mark.parser, pytest.mark.normalized_model]


def test_generic_ubl_and_cii_fixtures_stay_country_neutral_and_parse() -> None:
    cases = (
        ("synthetic/generic/ubl-2.1-invoice.xml", parse_ubl, "UBL", "2.1"),
        (
            "synthetic/generic/cii-d16b-invoice.xml",
            parse_cii,
            "UN/CEFACT CII",
            "D16B",
        ),
    )
    for path, parser, syntax, version in cases:
        context = (
            f"format={syntax} profile=generic version={version} "
            f"stage=parser fixture={path}"
        )
        detection, xml = detect_invoice(read_fixture(path))
        invoice = parser(parse_xml_secure(xml))

        assert detection.syntax == syntax, context
        assert detection.profile_resolution.status == "GENERIC_SYNTAX", context
        assert detection.profile_resolution.selected_profile is None, context
        assert detection.country is None, context
        assert invoice.invoice_number, context
        if syntax == "UBL":
            validation = validate_invoice(xml, detection)
            assert validation.xsd_status == "UNSUPPORTED", (
                f"format=UBL profile=generic version=2.1 stage=xsd fixture={path}"
            )
            assert validation.en16931_status == "NOT_APPLICABLE", (
                f"format=UBL profile=generic version=2.1 "
                f"stage=schematron fixture={path}"
            )


@pytest.mark.parametrize(
    ("path", "profile", "version"),
    [
        (
            "synthetic/facturx/factur-x-1.10-basic-cii.xml",
            "Factur-X 1.10 BASIC",
            "1.10",
        ),
        (
            "synthetic/facturx/zugferd-2.6-basicwl-cii.xml",
            "ZUGFeRD 2.6 BASIC WL",
            "2.6",
        ),
    ],
)
def test_facturx_and_zugferd_fixtures_identify_and_parse_cii(
    path: str,
    profile: str,
    version: str,
) -> None:
    context = (
        f"format=CII profile={profile} version={version} "
        f"stage=parser fixture={path}"
    )
    detection, xml = detect_invoice(read_fixture(path))
    invoice = parse_cii(parse_xml_secure(xml))
    validation = validate_invoice(xml, detection)

    assert detection.specification == "Factur-X/ZUGFeRD", context
    assert (
        detection.profile_resolution.status == "IDENTIFIED_NOT_IMPLEMENTED"
    ), context
    assert detection.country is None, context
    assert detection.version is None, context
    assert invoice.source_document_type_code == "380", context
    assert validation.facturx_status == "UNSUPPORTED", (
        f"format=CII profile={profile} version={version} "
        f"stage=schematron fixture={path}"
    )


def test_ebinterface_synthetic_fixture_is_detected_and_parsed() -> None:
    path = "synthetic/ebinterface/ebinterface-6.1-invoice.xml"
    context = (
        "format=ebInterface XML profile=ebInterface 6.1 version=6.1 "
        f"stage=parser fixture={path}"
    )
    detection, xml = detect_invoice(read_fixture(path))
    invoice = parse_ebinterface(parse_xml_secure(xml))

    assert detection.version == "6.1", context
    assert invoice.invoice_number == "AT-SYNTH-001", context
    assert invoice.lines[0].description == "Test item", context


def test_facturae_fixture_identifies_without_claiming_parser_support() -> None:
    path = "synthetic/facturae/facturae-3.2.2-identification.xml"
    context = (
        "format=Facturae XML profile=Facturae 3.2.2 version=3.2.2 "
        f"stage=detection fixture={path}"
    )
    detection, _ = detect_invoice(read_fixture(path))

    assert detection.syntax == "Facturae XML", context
    assert detection.profile_resolution.status == "IDENTIFIED_NOT_IMPLEMENTED", context
    assert detection.parser_adapter is None, context
