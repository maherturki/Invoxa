import hashlib
import subprocess
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from app.core.config import settings
from app.pdfa3 import (
    PdfA3GenerationError,
    generate_pdfa3,
    verify_pdfa3,
)


def ordinary_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    stream = BytesIO()
    writer.write(stream)
    return stream.getvalue()


def test_generate_pdfa3_embeds_original_xml_and_pdfa_metadata() -> None:
    source_xml = b'<?xml version="1.0" encoding="UTF-8"?><Invoice><ID>INV-1</ID></Invoice>'

    pdf = generate_pdfa3(ordinary_pdf(), source_xml, "invoice.xml")

    reader = PdfReader(BytesIO(pdf))
    assert len(reader.pages) == 1
    assert reader.attachments
    assert reader.attachments["invoice.xml"] == [source_xml]
    catalog = reader.trailer["/Root"]
    assert "/AF" in catalog
    assert "/OutputIntents" in catalog
    assert "/Metadata" in catalog
    assert hashlib.sha256(reader.attachments["invoice.xml"][0]).hexdigest() == hashlib.sha256(source_xml).hexdigest()
    filespec = reader.attachments["invoice.xml"]
    assert filespec


def test_missing_bundled_icc_profile_fails_explicitly(monkeypatch) -> None:
    monkeypatch.setattr("app.pdfa3.ICC_PROFILE_PATH", Path("/missing/srgb.icc"))
    try:
        generate_pdfa3(ordinary_pdf(), b"<Invoice/>", "invoice.xml")
    except PdfA3GenerationError as exc:
        assert "missing" in str(exc)
    else:
        raise AssertionError("Missing ICC profile must fail PDF/A-3 generation")


def test_pdfa3_verifier_is_explicitly_blocked_when_verapdf_is_not_configured(
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "verapdf_executable", "")

    status, reason, profile = verify_pdfa3(ordinary_pdf())

    assert status == "UNSUPPORTED"
    assert "VERAPDF_EXECUTABLE" in reason
    assert profile is None


def test_pdfa3_verifier_accepts_independent_verapdf_pass(
    monkeypatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(settings, "verapdf_executable", "verapdf")
    monkeypatch.setattr(
        "app.pdfa3.shutil.which",
        lambda _name: str(tmp_path / "verapdf"),
    )

    class Completed:
        stdout = (
            b'<report><validationReport profileName="PDF/A-3B validation profile" '
            b'compliant="true"/></report>'
        )
        stderr = b""

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Completed())

    status, reason, profile = verify_pdfa3(ordinary_pdf())

    assert status == "PASSED"
    assert profile is not None
    assert "VeraPDF" in reason


def test_pdfa3_verifier_reports_failed_independent_validation(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(settings, "verapdf_executable", "verapdf")
    monkeypatch.setattr(
        "app.pdfa3.shutil.which",
        lambda _name: str(tmp_path / "verapdf"),
    )

    class Completed:
        stdout = (
            b'<report><validationReport profileName="PDF/A-3U validation profile" '
            b'compliant="false"/></report>'
        )
        stderr = b""

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Completed())

    status, reason, profile = verify_pdfa3(ordinary_pdf())

    assert status == "FAILED"
    assert profile is not None
    assert "conformance failures" in reason
