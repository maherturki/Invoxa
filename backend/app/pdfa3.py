import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Literal
from xml.etree import ElementTree

from app.core.config import settings

PdfA3Status = Literal["PASSED", "FAILED", "UNSUPPORTED", "EXECUTION_ERROR"]


def verify_pdfa3(data: bytes) -> tuple[PdfA3Status, str, str | None]:
    executable = settings.verapdf_executable.strip()
    if not executable:
        return (
            "UNSUPPORTED",
            "Independent PDF/A-3 verification is unavailable: VERAPDF_EXECUTABLE is not configured.",
            None,
        )
    executable_path = shutil.which(executable)
    if executable_path is None:
        return (
            "UNSUPPORTED",
            "Independent PDF/A-3 verification is unavailable: the configured VeraPDF executable was not found.",
            None,
        )
    with tempfile.TemporaryDirectory(prefix="invoxa-verapdf-") as directory:
        pdf_path = Path(directory) / "invoice.pdf"
        pdf_path.write_bytes(data)
        try:
            completed = subprocess.run(
                [executable_path, "--format", "xml", str(pdf_path)],
                capture_output=True,
                check=False,
                timeout=settings.pdf_verification_timeout_seconds,
                cwd=directory,
            )
        except subprocess.TimeoutExpired:
            return (
                "EXECUTION_ERROR",
                "Independent PDF/A-3 verification timed out.",
                None,
            )
        except OSError as exc:
            return (
                "EXECUTION_ERROR",
                f"Independent PDF/A-3 verification could not start: {exc.__class__.__name__}.",
                None,
            )

    output = completed.stdout.decode("utf-8", errors="replace")
    try:
        root = ElementTree.fromstring(output)
    except ElementTree.ParseError:
        text = (completed.stderr or b"").decode("utf-8", errors="replace").strip()
        return (
            "EXECUTION_ERROR",
            "Independent PDF/A-3 verification returned an invalid XML report."
            + (f" Validator message: {text[:160]}" if text else ""),
            None,
        )

    validation_reports = [
        node
        for node in root.iter()
        if node.tag.rsplit("}", 1)[-1] == "validationReport"
    ]
    if not validation_reports:
        return (
            "EXECUTION_ERROR",
            "Independent PDF/A-3 verification did not contain a validation report.",
            None,
        )

    profiles: list[str] = []
    compliant_values: list[str] = []
    for report in validation_reports:
        profile = report.attrib.get("profileName") or report.attrib.get("profile")
        if profile:
            profiles.append(profile)
        for key in ("compliant", "isCompliant", "isCompliantPDF"):
            if report.attrib.get(key) is not None:
                compliant_values.append(report.attrib[key].lower())

    profile = next(
        (value for value in profiles if "PDF/A-3" in value.upper()),
        profiles[0] if profiles else None,
    )
    if profile is None or "PDF/A-3" not in profile.upper():
        return (
            "FAILED",
            "The PDF was validated, but it did not report a PDF/A-3 profile.",
            profile,
        )
    compliant = bool(compliant_values) and all(
        value in {"true", "1", "yes"} for value in compliant_values
    )
    if compliant:
        return ("PASSED", "Independent VeraPDF validation reported PDF/A-3 compliance.", profile)
    return (
        "FAILED",
        "Independent VeraPDF validation found PDF/A-3 conformance failures.",
        profile,
    )
