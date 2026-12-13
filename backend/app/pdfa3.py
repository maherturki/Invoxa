import hashlib
import shutil
import subprocess
import tempfile
from io import BytesIO
from pathlib import Path
from typing import Literal
from xml.etree import ElementTree

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    ArrayObject,
    BooleanObject,
    DictionaryObject,
    FloatObject,
    NameObject,
    NumberObject,
    StreamObject,
    TextStringObject,
)

from app.core.config import settings

PdfA3Status = Literal["PASSED", "FAILED", "NOT_RUN", "UNSUPPORTED"]

ICC_PROFILE_PATH = (
    Path(__file__).parent / "pdf_profiles" / "srgb_v4_icc_preference_displayclass.icc"
)
ICC_PROFILE_SHA256 = "F54B145A18E4B12112750E672F1C79CAC9347DC8403DA3955E7F74A352816A21"


class PdfA3GenerationError(RuntimeError):
    pass


def _load_verified_icc_profile() -> bytes:
    try:
        profile = ICC_PROFILE_PATH.read_bytes()
    except (FileNotFoundError, OSError) as exc:
        raise PdfA3GenerationError(
            "PDF/A-3 generation failed: the bundled sRGB ICC profile is missing."
        ) from exc
    if len(profile) < 128:
        raise PdfA3GenerationError(
            "PDF/A-3 generation failed: the bundled sRGB ICC profile is invalid."
        )
    digest = hashlib.sha256(profile).hexdigest().upper()
    if digest != ICC_PROFILE_SHA256:
        raise PdfA3GenerationError(
            "PDF/A-3 generation failed: the bundled sRGB ICC profile checksum "
            "does not match F54B145A18E4B12112750E672F1C79CAC9347DC8403DA3955E7F74A352816A21."
        )
    if profile[36:40] != b"acsp":
        raise PdfA3GenerationError(
            "PDF/A-3 generation failed: the bundled ICC profile is not a valid ICC profile."
        )
    return profile


def generate_pdfa3(
    ordinary_pdf: bytes,
    source_xml: bytes,
    filename: str = "invoice.xml",
) -> bytes:
    """Add PDF/A-3b identification, an ICC profile and an original XML attachment."""
    if not ordinary_pdf.startswith(b"%PDF-"):
        raise ValueError("The source is not a valid PDF document.")
    if not source_xml or not source_xml.lstrip().startswith(b"<"):
        raise ValueError("A PDF/A-3 document requires a valid XML invoice payload.")

    reader = PdfReader(BytesIO(ordinary_pdf))
    writer = PdfWriter()
    writer.append(reader)
    writer.add_metadata(
        {
            "/Title": "INVOXA Invoice",
            "/Author": "INVOXA",
            "/Subject": "Electronic invoice",
            "/Creator": "INVOXA PDF/A-3 pipeline",
            "/Producer": "INVOXA / Chromium / pypdf",
        }
    )

    xmp = """<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about=""
      xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/"
      xmlns:xmp="http://ns.adobe.com/xap/1.0/"
      xmlns:pdf="http://ns.adobe.com/pdf/1.3/"
      xmp:CreatorTool="INVOXA PDF/A-3 pipeline"
      pdf:Producer="INVOXA / Chromium / pypdf"
      pdfaid:part="3" pdfaid:conformance="B"/>
    <rdf:Description rdf:about=""
      xmlns:dc="http://purl.org/dc/elements/1.1/">
      <dc:title><rdf:Alt><rdf:li xml:lang="x-default">INVOXA Invoice</rdf:li></rdf:Alt></dc:title>
      <dc:creator><rdf:Seq><rdf:li>INVOXA</rdf:li></rdf:Seq></dc:creator>
      <dc:description><rdf:Alt><rdf:li xml:lang="x-default">Electronic invoice</rdf:li></rdf:Alt></dc:description>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>""".encode("utf-8")
    metadata = StreamObject()
    metadata.update(
        {
            NameObject("/Type"): NameObject("/Metadata"),
            NameObject("/Subtype"): NameObject("/XML"),
        }
    )
    metadata.set_data(xmp)
    writer._root_object[NameObject("/Metadata")] = writer._add_object(metadata)

    safe_filename = Path(filename).name.replace("\\", "_").replace("/", "_")
    if not safe_filename.lower().endswith(".xml"):
        safe_filename = f"{safe_filename}.xml"
    embedded = writer.add_attachment(safe_filename, source_xml)
    embedded.associated_file_relationship = NameObject("/Alternative")
    embedded.pdf_object[NameObject("/Type")] = NameObject("/Filespec")
    embedded.pdf_object[NameObject("/F")] = TextStringObject(safe_filename)
    embedded.pdf_object[NameObject("/UF")] = TextStringObject(safe_filename)
    embedded.pdf_object[NameObject("/AFRelationship")] = NameObject("/Alternative")
    embedded.pdf_object[NameObject("/Subtype")] = NameObject("/text/xml")
    embedded.pdf_object[NameObject("/Desc")] = TextStringObject(
        "Source electronic invoice XML"
    )
    ef_ref = embedded.pdf_object[NameObject("/EF")][NameObject("/F")]
    ef_stream = (
        writer.get_object(ef_ref)
        if hasattr(ef_ref, "pdf")
        else ef_ref
    )
    ef_stream[NameObject("/Type")] = NameObject("/EmbeddedFile")
    ef_stream[NameObject("/Subtype")] = NameObject("/text/xml")
    ef_params = DictionaryObject()
    ef_params[NameObject("/Size")] = NumberObject(len(source_xml))
    ef_stream[NameObject("/Params")] = ef_params

    af_array = writer._root_object.get("/AF")
    if not isinstance(af_array, ArrayObject):
        af_array = ArrayObject()
        writer._root_object[NameObject("/AF")] = af_array
    af_ref = writer._add_object(embedded.pdf_object)
    af_array.append(af_ref)

    icc_profile = _load_verified_icc_profile()
    intent_profile = StreamObject()
    intent_profile.update(
        {
            NameObject("/N"): NumberObject(3),
            NameObject("/Range"): ArrayObject(
                [
                    FloatObject(0.0),
                    FloatObject(1.0),
                    FloatObject(0.0),
                    FloatObject(1.0),
                    FloatObject(0.0),
                    FloatObject(1.0),
                ]
            ),
        }
    )
    intent_profile.set_data(icc_profile)
    intent_profile_ref = writer._add_object(intent_profile)
    intent = DictionaryObject()
    intent.update(
        {
            NameObject("/Type"): NameObject("/OutputIntent"),
            NameObject("/S"): NameObject("/GTS_PDFA1"),
            NameObject("/OutputConditionIdentifier"): TextStringObject(
                "sRGB v4 ICC preference"
            ),
            NameObject("/Info"): TextStringObject(
                "ICC.1:2010 sRGB v4 preference display-class profile"
            ),
            NameObject("/DestOutputProfile"): intent_profile_ref,
        }
    )
    writer._root_object[NameObject("/OutputIntents")] = ArrayObject(
        [writer._add_object(intent)]
    )

    mark_info = DictionaryObject()
    mark_info[NameObject("/Marked")] = BooleanObject(True)
    writer._root_object[NameObject("/MarkInfo")] = writer._add_object(mark_info)
    writer.generate_file_identifiers()

    stream = BytesIO()
    writer.write(stream)
    return stream.getvalue()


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
                [
                    executable_path,
                    "--format",
                    "xml",
                    "--flavour",
                    "3b",
                    str(pdf_path),
                ],
                capture_output=True,
                check=False,
                timeout=settings.pdf_verification_timeout_seconds,
                cwd=directory,
            )
        except subprocess.TimeoutExpired:
            return (
                "NOT_RUN",
                "Independent PDF/A-3 verification timed out.",
                None,
            )
        except OSError as exc:
            return (
                "NOT_RUN",
                f"Independent PDF/A-3 verification could not start: {exc.__class__.__name__}.",
                None,
            )

    output = completed.stdout.decode("utf-8", errors="replace")
    try:
        root = ElementTree.fromstring(output)
    except ElementTree.ParseError:
        text = (completed.stderr or b"").decode("utf-8", errors="replace").strip()
        return (
            "NOT_RUN",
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
            "NOT_RUN",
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
