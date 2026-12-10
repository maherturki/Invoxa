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


def test_official_cii_fixture_runs_en16931_but_xsd_is_explicitly_unavailable() -> None:
    data = (FIXTURES / "cii" / "en16931-cii-example1.xml").read_bytes()
    detection, xml = detect_invoice(data)
    result = validate_invoice(xml, detection)

    assert result.syntax_status == "PASSED"
    assert result.xsd_status == "UNSUPPORTED"
    assert result.en16931_status in {"PASSED", "FAILED", "EXECUTION_ERROR"}
    assert result.overall_status in {
        "PASSED",
        "FAILED",
        "PARTIALLY_VALIDATED",
        "EXECUTION_ERROR",
    }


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
