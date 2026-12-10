import traceback
from pathlib import Path

from lxml import etree
from saxonche import PySaxonProcessor

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_ROOT = ROOT / "app" / "validation" / "artifacts" / "nlcius" / "2026-11-27" / "xsl"
FIXTURE_ROOT = ROOT / "tests" / "fixtures" / "official" / "nlcius"

CASES = (
    ("SI-UBL", ARTIFACT_ROOT / "si-ubl-2.0.xsl", FIXTURE_ROOT / "SI-UBL-2.0_ok_minimal.xml"),
    ("NLCIUS-CII", ARTIFACT_ROOT / "nlcius-cii-1.0.xsl", FIXTURE_ROOT / "NLCIUS-CII_ok_example.xml"),
    ("G-account", ARTIFACT_ROOT / "si-ubl-2.0-ext-gaccount.xsl", FIXTURE_ROOT / "SI-UBL-2.0_gaccount_ok.xml"),
)

SVRL_NS = "{http://purl.oclc.org/dsdl/svrl}"


def diagnose(name: str, stylesheet: Path, fixture: Path) -> None:
    print(f"\n=== {name} ===")
    print(f"stylesheet={stylesheet}")
    print(f"fixture={fixture}")
    try:
        processor = PySaxonProcessor(license=False)
        builder = processor.new_document_builder()
        document = builder.parse_xml(xml_file_name=str(fixture.resolve()))
        xslt = processor.new_xslt30_processor()
        executable = xslt.compile_stylesheet(stylesheet_file=str(stylesheet.resolve()))
        output = executable.transform_to_string(xdm_node=document)
        print(f"transform_length={len(output) if output else 0}")
        if not output:
            raise RuntimeError("XSLT returned no output")
        svrl = etree.fromstring(
            output.encode("utf-8"),
            parser=etree.XMLParser(
                resolve_entities=False,
                no_network=True,
                load_dtd=False,
                recover=False,
            ),
        )
        failed = svrl.findall(f".//{SVRL_NS}failed-assert")
        succeeded = svrl.findall(f".//{SVRL_NS}successful-report")
        warnings = [
            node
            for node in failed
            if node.get("flag") == "warning"
        ]
        errors = [node for node in failed if node.get("flag") != "warning"]
        print(f"svrl_root={etree.QName(svrl).localname}")
        print(f"failed_asserts={len(failed)} warnings={len(warnings)} errors={len(errors)} successful_reports={len(succeeded)}")
        for node in failed[:5]:
            text = " ".join("".join(node.itertext()).split())
            print(f"finding id={node.get('id')} flag={node.get('flag')} text={text[:240]} location={node.get('location')}")
    except Exception as exc:
        print(f"FAILURE: {type(exc).__name__}: {exc}")
        traceback.print_exc()


for case in CASES:
    diagnose(*case)
