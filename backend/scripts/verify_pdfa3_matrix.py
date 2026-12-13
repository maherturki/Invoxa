import asyncio
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ElementTree
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from app.detection.detector import detect_invoice, parse_xml_secure
from app.formats.ubl import parse_ubl
from app.pdfa3 import generate_pdfa3
from app.rendering.pdf_generator import ChromiumPdfRenderer

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent
VERAPDF = BACKEND / "scripts" / "verapdf.bat"
FIXTURE = BACKEND / "tests" / "fixtures" / "official" / "ubl" / "en16931-ubl-example1.xml"
OUTPUT = BACKEND / "tests" / "artifacts" / "verapdf"


async def main() -> None:
    source = FIXTURE.read_bytes()
    detection, xml = detect_invoice(source)
    if not detection.recognized_syntax:
        raise RuntimeError("UBL fixture was not recognized")
    invoice = parse_ubl(parse_xml_secure(xml))
    renderer = ChromiumPdfRenderer(max_concurrent_jobs=1, timeout_seconds=30)
    try:
        ordinary = await renderer.render(invoice, "en")
        pdfa = generate_pdfa3(ordinary, xml, "ubl-invoice.xml")
    finally:
        await renderer.close()

    OUTPUT.mkdir(parents=True, exist_ok=True)
    pdf_path = OUTPUT / "ubl-invoice-pdfa3.pdf"
    report_path = OUTPUT / "ubl-invoice-verapdf.xml"
    pdf_path.write_bytes(pdfa)
    completed = subprocess.run(
        [
            str(VERAPDF),
            "--format",
            "xml",
            "--flavour",
            "3b",
            str(pdf_path),
        ],
        capture_output=True,
        check=False,
        timeout=120,
    )
    report_path.write_bytes(completed.stdout)
    report_root = ElementTree.fromstring(completed.stdout)
    validation = next(
        (
            node
            for node in report_root.iter()
            if node.tag.rsplit("}", 1)[-1] == "validationReport"
        ),
        None,
    )
    is_compliant = (
        validation is not None
        and validation.attrib.get("isCompliant", "").lower() == "true"
    )
    profile_name = (
        validation.attrib.get("profileName") if validation is not None else None
    )
    reader = PdfReader(BytesIO(pdfa))
    extracted = reader.attachments["ubl-invoice.xml"][0]
    summary = {
        "verapdf_version": "1.30.4",
        "profile_requested": "PDF/A-3B",
        "flavour": "3b",
        "exit_code": completed.returncode,
        "is_compliant": is_compliant,
        "profile_name": profile_name,
        "pdf_sha256": hashlib.sha256(pdfa).hexdigest(),
        "xml_sha256_original": hashlib.sha256(xml).hexdigest(),
        "xml_sha256_extracted": hashlib.sha256(extracted).hexdigest(),
        "xml_integrity": hashlib.sha256(xml).digest() == hashlib.sha256(extracted).digest(),
        "report_path": str(report_path),
    }
    (OUTPUT / "ubl-invoice-verapdf.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
