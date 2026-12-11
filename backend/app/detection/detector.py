from dataclasses import dataclass
from io import BytesIO

from lxml import etree
from pypdf import PdfReader, get_configuration
from pypdf.errors import PdfReadError, PyPdfError
from pypdf.generic import ArrayObject, DictionaryObject, NullObject

from app.normalization.invoice_model import CapabilityStatus, DetectionResult
from app.profiles.registry import REGISTRY, FormatRegistryEntry

UBL_ROOTS = {"Invoice", "CreditNote"}
CII_ROOTS = {"CrossIndustryInvoice"}
UBL_NAMESPACE_PREFIX = "urn:oasis:names:specification:ubl:schema:xsd:"
CII_NAMESPACE_PREFIX = "urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:"
PEPPOL_CUSTOMIZATION_ID = (
    "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
)
PEPPOL_PROFILE_IDS = {
    "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
    "urn:peppol:bis:billing_with_response",
}
EN16931_CUSTOMIZATION_ID = "urn:cen.eu:en16931:2017"
XRECHNUNG_CUSTOMIZATION_PREFIX = (
    "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_"
)
XRECHNUNG_GUIDELINE_PREFIX = "urn:xeinkauf.de:kosit:xrechnung_"
XRECHNUNG_3_CIUS_ID = (
    "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
)
XRECHNUNG_3_EXTENSION_ID = (
    XRECHNUNG_3_CIUS_ID + "#conformant#urn:xeinkauf.de:kosit:extension:xrechnung_3.0"
)
XRECHNUNG_3_CVD_ID = (
    XRECHNUNG_3_CIUS_ID + "#compliant#urn:xeinkauf.de:kosit:xrechnung:cvd_0.9"
)
FATTURAPA_NAMESPACE = "http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2"
EBINTERFACE_NAMESPACE_PREFIX = "http://www.ebinterface.at/schema/"
ROCIUS_ID = "urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1"
FACTURAE_NAMESPACE_PREFIX = "http://www.facturae.es/Facturae/"
ISDOC_NAMESPACE = "http://isdoc.cz/namespace/2013"
ESLOG_NAMESPACE = "urn:eslog:2.00"
KSEF_FA3_NAMESPACE = "http://crd.gov.pl/wzor/2025/06/25/13775/"
NLCIUS_CIUS_ID = "urn:cen.eu:en16931:2017#compliant#urn:fdc:nen.nl:nlcius:v1.0"
NLCIUS_GACCOUNT_ID = (
    NLCIUS_CIUS_ID + "#conformant#urn:fdc:nen.nl:gaccount:v1.0"
)
FACTURX_PROFILES = {
    "urn:factur-x.eu:1p0:minimum": "MINIMUM",
    "urn:factur-x.eu:1p0:basicwl": "BASIC WL",
    "urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:1p0:basic": "BASIC",
    "urn:factur-x.eu:1p0:en16931": "EN 16931",
    "urn:cen.eu:en16931:2017": "EN 16931",
    "urn:cen.eu:en16931:2017#conformant#urn:factur-x.eu:1p0:extended": "EXTENDED",
    "urn:zugferd.de:2p0:minimum": "MINIMUM",
    "urn:zugferd.de:2p0:basicwl": "BASIC WL",
    "urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:basic": "BASIC",
    "urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:en16931": "EN 16931",
    "urn:cen.eu:en16931:2017#conformant#urn:zugferd.de:2p0:extended": "EXTENDED",
}
FACTURX_ATTACHMENT_NAMES = {
    "factur-x.xml",
    "zugferd-invoice.xml",
}


@dataclass(frozen=True)
class _PdfExtraction:
    xml_data: bytes | None
    hybrid_pdf: bool
    embedded_xml_detected: bool
    reasons: tuple[str, ...]


@dataclass
class _PdfFileSpec:
    value: DictionaryObject
    names: set[str]
    associated: bool


@dataclass(frozen=True)
class _PdfAttachment:
    names: tuple[str, ...]
    content: bytes
    mime_type: str | None
    relationship: str
    associated: bool


class _PdfAttachmentOutputLimit(Exception):
    pass


def _registry_entry(format_name: str) -> FormatRegistryEntry:
    entry = next(
        (item for item in REGISTRY if item.format_name == format_name),
        None,
    )
    if entry is None:
        raise RuntimeError(f"No format registry entry exists for {format_name}.")
    return entry


def parse_xml_secure(data: bytes) -> etree._Element:
    parser = etree.XMLParser(
        resolve_entities=False,
        no_network=True,
        load_dtd=False,
        huge_tree=False,
        recover=False,
    )
    return etree.fromstring(data, parser)


def _direct_child(parent: etree._Element | None, name: str) -> etree._Element | None:
    if parent is None:
        return None
    return next(
        (
            node
            for node in parent
            if isinstance(node.tag, str) and etree.QName(node).localname == name
        ),
        None,
    )


def _text(parent: etree._Element | None, name: str) -> str | None:
    node = _direct_child(parent, name)
    if node is None or node.text is None:
        return None
    value = node.text.strip()
    return value or None


def _detection(
    *,
    syntax: str,
    reasons: list[str],
    confidence: str,
    recognized_syntax: bool,
    format_name: str | None = None,
    specification: str | None = None,
    profile: str | None = None,
    version: str | None = None,
    country: str | None = None,
    hybrid_pdf: bool = False,
    parser_adapter: str | None = None,
    capability_status: CapabilityStatus = "NOT_SUPPORTED",
    identified_specification: bool = False,
    identified_profile: bool = False,
) -> DetectionResult:
    return DetectionResult(
        country=country,
        format=format_name,
        specification=specification,
        profile=profile,
        version=version,
        syntax=syntax,
        hybrid_pdf=hybrid_pdf,
        confidence=confidence,
        reasons=reasons,
        recognized_syntax=recognized_syntax,
        identified_specification=identified_specification,
        identified_profile=identified_profile,
        successfully_parsed=False,
        capability_status=capability_status,
        validation_level="NOT_VALIDATED",
        validation_capability="NOT_IMPLEMENTED",
        parser_adapter=parser_adapter,
    )


def _resolve_pdf_object(value: object) -> object:
    get_object = getattr(value, "get_object", None)
    return get_object() if callable(get_object) else value


def _pdf_file_spec_key(
    reference: object, value: DictionaryObject
) -> tuple[object, ...]:
    indirect = (
        reference
        if hasattr(reference, "idnum")
        else getattr(value, "indirect_reference", None)
    )
    if indirect is not None and hasattr(indirect, "idnum"):
        return ("indirect", indirect.idnum, indirect.generation)
    return ("direct", id(value))


def _pdf_file_spec_names(value: DictionaryObject) -> set[str]:
    names: set[str] = set()
    for key in ("/UF", "/F"):
        name = value.get(key)
        if name is not None and not isinstance(name, NullObject):
            names.add(str(name))
    return names


def _collect_pdf_attachments(reader: PdfReader) -> list[_PdfAttachment]:
    file_specs: dict[tuple[object, ...], _PdfFileSpec] = {}
    total_output_bytes = 0
    maximum_output_bytes = get_configuration().embedded_files_maximum_output_length

    def add_file_spec(reference: object, name: str | None, associated: bool) -> None:
        value = _resolve_pdf_object(reference)
        if not isinstance(value, DictionaryObject):
            raise PdfReadError("Embedded file specification is malformed.")
        key = _pdf_file_spec_key(reference, value)
        record = file_specs.get(key)
        if record is None:
            record = _PdfFileSpec(value=value, names=set(), associated=associated)
            file_specs[key] = record
        else:
            record.associated = record.associated or associated
        record.names.update(_pdf_file_spec_names(value))
        if name:
            record.names.add(name)

    for attachment in reader.attachment_list:
        add_file_spec(attachment.pdf_object, attachment.name, associated=False)

    associated_files = reader.root_object.get("/AF")
    if associated_files is not None and not isinstance(associated_files, NullObject):
        associated_files = _resolve_pdf_object(associated_files)
        if not isinstance(associated_files, ArrayObject):
            raise PdfReadError("PDF associated-file entry is malformed.")
        for file_spec in associated_files:
            if isinstance(file_spec, NullObject):
                continue
            add_file_spec(file_spec, None, associated=True)

    attachments: list[_PdfAttachment] = []
    for record in file_specs.values():
        embedded_files = record.value.get("/EF")
        if embedded_files is None or isinstance(embedded_files, NullObject):
            raise PdfReadError("Embedded file data is missing.")
        embedded_files = _resolve_pdf_object(embedded_files)
        if not isinstance(embedded_files, DictionaryObject):
            raise PdfReadError("Embedded file data is malformed.")
        stream = next(
            (
                _resolve_pdf_object(embedded_files[key])
                for key in ("/UF", "/F")
                if key in embedded_files
                and not isinstance(embedded_files[key], NullObject)
            ),
            None,
        )
        if stream is None or not callable(getattr(stream, "get_data", None)):
            raise PdfReadError("Embedded file stream is missing.")
        content = stream.get_data()
        total_output_bytes += len(content)
        if total_output_bytes > maximum_output_bytes:
            raise _PdfAttachmentOutputLimit
        subtype = stream.get("/Subtype")
        relationship = record.value.get("/AFRelationship")
        attachments.append(
            _PdfAttachment(
                names=tuple(sorted(record.names)),
                content=content,
                mime_type=(
                    str(subtype)
                    if subtype is not None and not isinstance(subtype, NullObject)
                    else None
                ),
                relationship=(
                    str(relationship)
                    if relationship is not None
                    and not isinstance(relationship, NullObject)
                    else "/Unspecified"
                ),
                associated=record.associated,
            )
        )
    return attachments


def _is_xml_mime_type(mime_type: str | None) -> bool:
    normalized = (mime_type or "").casefold().lstrip("/").replace("#2f", "/")
    return normalized in {"text/xml", "application/xml"} or normalized.endswith("+xml")


def _has_xml_name(names: tuple[str, ...]) -> bool:
    return any(name.casefold().endswith(".xml") for name in names)


def _canonical_facturx_name(names: tuple[str, ...]) -> str | None:
    for name in names:
        basename = name.replace("\\", "/").rsplit("/", 1)[-1].casefold()
        if basename in FACTURX_ATTACHMENT_NAMES:
            return basename
    return None


def _cii_guideline_id(root: etree._Element) -> str | None:
    context = _direct_child(root, "ExchangedDocumentContext")
    guideline = _direct_child(context, "GuidelineSpecifiedDocumentContextParameter")
    return _text(guideline, "ID") if guideline is not None else None


def _is_facturx_guideline(guideline_id: str | None) -> bool:
    if not guideline_id:
        return False
    return guideline_id.startswith(
        (
            "urn:factur-x.eu:",
            "urn:ferd:CrossIndustryDocument:",
            "urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:",
            "urn:cen.eu:en16931:2017#conformant#urn:factur-x.eu:",
            "urn:zugferd.de:",
            "urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:",
            "urn:cen.eu:en16931:2017#conformant#urn:zugferd.de:",
        )
    )


def extract_hybrid_xml(data: bytes) -> _PdfExtraction:
    """Inspect PDF attachments; the flags do not imply successful invoice parsing."""
    if not data.startswith(b"%PDF"):
        return _PdfExtraction(None, False, False, ())
    try:
        reader = PdfReader(BytesIO(data), strict=True)
        if reader.is_encrypted:
            return _PdfExtraction(
                None, False, False, ("Encrypted PDF documents are not supported.",)
            )
        attachments = _collect_pdf_attachments(reader)
        hybrid_pdf = bool(attachments)
        candidates: list[tuple[_PdfAttachment, bytes]] = []
        unsupported_profile_candidates: list[tuple[_PdfAttachment, bytes]] = []
        embedded_xml_detected = False
        malformed_xml = False
        oversized_xml = False
        unsupported_xml_name = False
        unsupported_xml_syntax = False
        canonical_xml_attachments = 0
        for attachment in attachments:
            canonical_name = _canonical_facturx_name(attachment.names)
            supported_name = canonical_name is not None
            is_xml = _has_xml_name(attachment.names) or _is_xml_mime_type(
                attachment.mime_type
            )
            if not is_xml:
                continue
            if supported_name:
                canonical_xml_attachments += 1
            if len(attachment.content) > 25 * 1024 * 1024:
                oversized_xml = True
                continue
            try:
                root = parse_xml_secure(attachment.content)
            except etree.XMLSyntaxError:
                malformed_xml = True
                continue
            embedded_xml_detected = True
            if etree.QName(root).localname not in CII_ROOTS or not (
                etree.QName(root).namespace or ""
            ).startswith(CII_NAMESPACE_PREFIX):
                unsupported_xml_syntax = True
                continue
            guideline_id = _cii_guideline_id(root)
            explicit_supported_profile = (
                guideline_id in FACTURX_PROFILES
                and guideline_id != EN16931_CUSTOMIZATION_ID
            )
            unsupported_profile = _is_facturx_guideline(guideline_id) and (
                guideline_id not in FACTURX_PROFILES
            )
            associated_alternative = (
                attachment.associated
                and attachment.relationship == "/Alternative"
                and guideline_id == EN16931_CUSTOMIZATION_ID
            )
            if supported_name or explicit_supported_profile or associated_alternative:
                candidates.append((attachment, attachment.content))
            elif unsupported_profile:
                unsupported_profile_candidates.append((attachment, attachment.content))
            else:
                unsupported_xml_name = True

        if (
            canonical_xml_attachments > 1
            or len(candidates) + len(unsupported_profile_candidates) > 1
        ):
            return _PdfExtraction(
                None,
                hybrid_pdf,
                embedded_xml_detected,
                ("Multiple ambiguous Factur-X/ZUGFeRD XML attachments detected",),
            )
        if candidates:
            canonical_name = _canonical_facturx_name(candidates[0][0].names)
            return _PdfExtraction(
                candidates[0][1],
                hybrid_pdf,
                embedded_xml_detected,
                (
                    f"Embedded XML attachment detected: {canonical_name}"
                    if canonical_name
                    else (
                        "Embedded CII XML matched an exact supported "
                        "Factur-X/ZUGFeRD profile identifier."
                    ),
                    "PDF/A-3 conformance remains unverified",
                ),
            )
        if unsupported_profile_candidates:
            return _PdfExtraction(
                unsupported_profile_candidates[0][1],
                hybrid_pdf,
                embedded_xml_detected,
                ("Factur-X/ZUGFeRD CII attachment requires profile detection.",),
            )
        if oversized_xml:
            reason = "Embedded XML attachment exceeds the 25 MB limit"
        elif malformed_xml:
            reason = "Malformed embedded XML attachment."
        elif unsupported_xml_syntax:
            reason = "Embedded XML attachment is not a supported CII invoice."
        elif unsupported_xml_name:
            reason = (
                "Embedded XML attachment has no canonical Factur-X/ZUGFeRD "
                "filename or recognized supported profile."
            )
        else:
            reason = "No embedded XML attachment detected"
        return _PdfExtraction(
            None,
            hybrid_pdf,
            embedded_xml_detected,
            (reason,),
        )
    except _PdfAttachmentOutputLimit:
        return _PdfExtraction(
            None,
            True,
            False,
            ("PDF embedded-file output limit exceeded.",),
        )
    except PyPdfError:
        return _PdfExtraction(None, False, False, ("Malformed PDF document.",))


def _detect_ubl(
    root: etree._Element, *, hybrid_pdf: bool, reasons: list[str]
) -> DetectionResult:
    root_name = etree.QName(root).localname
    namespace = etree.QName(root).namespace or ""
    expected_suffix = f":{root_name}-2"
    if not namespace.startswith(UBL_NAMESPACE_PREFIX) or not namespace.endswith(
        expected_suffix
    ):
        return _detection(
            syntax="unknown",
            reasons=reasons + ["UBL-like root has an unrecognized namespace"],
            confidence="low",
            recognized_syntax=False,
            hybrid_pdf=hybrid_pdf,
        )

    customization_id = _text(root, "CustomizationID")
    profile_id = _text(root, "ProfileID")
    if customization_id == ROCIUS_ID and root_name in UBL_ROOTS:
        entry = _registry_entry("UBL XML")
        return _detection(
            country="Romania",
            syntax="UBL",
            format_name="RO_CIUS",
            specification="RO_CIUS",
            profile=customization_id,
            version="1.0.1",
            reasons=reasons + ["Exact RO_CIUS 1.0.1 customization identifier recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
        )
    if (
        customization_id
        and (
            customization_id == NLCIUS_CIUS_ID
            or customization_id.startswith(NLCIUS_CIUS_ID)
        )
        and root_name in UBL_ROOTS
    ):
        entry = _registry_entry("UBL XML")
        is_gaccount = customization_id == NLCIUS_GACCOUNT_ID
        return _detection(
            country="Netherlands",
            syntax="UBL",
            format_name="SI-UBL 2.0",
            specification="SI-UBL 2.0 / NLCIUS",
            profile=customization_id,
            version="2.0.3.14",
            reasons=reasons
            + [
                "SI-UBL 2.0 exact NLCIUS customization identifier recognized"
                + (" with G-account extension" if is_gaccount else "")
            ],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
        )
    if (
        customization_id == PEPPOL_CUSTOMIZATION_ID
        and profile_id in PEPPOL_PROFILE_IDS
        and root_name in UBL_ROOTS
        and not (
            root_name == "CreditNote"
            and profile_id == "urn:peppol:bis:billing_with_response"
        )
    ):
        entry = _registry_entry("Peppol BIS Billing")
        return _detection(
            syntax="UBL",
            format_name="Peppol BIS Billing",
            specification="Peppol BIS Billing",
            profile=customization_id,
            version="3.0",
            reasons=reasons + ["Exact Peppol BIS Billing 3.0 identifier recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
        )
    if customization_id in {
        XRECHNUNG_3_CIUS_ID,
        XRECHNUNG_3_EXTENSION_ID,
        XRECHNUNG_3_CVD_ID,
    }:
        entry = _registry_entry("XRechnung UBL")
        profile_version = "3.0"
        specification = "XRechnung"
        if customization_id == XRECHNUNG_3_EXTENSION_ID:
            specification = "XRechnung Extension"
        elif customization_id == XRECHNUNG_3_CVD_ID:
            specification = "XRechnung CVD"
        return _detection(
            country="Germany",
            syntax="UBL",
            format_name="XRechnung UBL",
            specification=specification,
            profile=customization_id,
            version=profile_version or None,
            reasons=reasons + ["XRechnung UBL customization identifier recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
        )
    if customization_id == EN16931_CUSTOMIZATION_ID:
        entry = _registry_entry("EN 16931 UBL")
        return _detection(
            syntax="UBL",
            format_name="EN 16931 UBL",
            specification="EN 16931",
            profile=customization_id,
            reasons=reasons + ["EN 16931 UBL customization identifier recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
        )

    entry = _registry_entry("UBL XML")
    return _detection(
        syntax="UBL",
        format_name="UBL XML",
        reasons=reasons + ["UBL root and namespace recognized"],
        confidence="high",
        recognized_syntax=True,
        hybrid_pdf=hybrid_pdf,
        parser_adapter=entry.parser_adapter,
        capability_status=entry.capability_status,
    )


def _detect_cii(
    root: etree._Element, *, hybrid_pdf: bool, reasons: list[str]
) -> DetectionResult:
    namespace = etree.QName(root).namespace or ""
    if not namespace.startswith(CII_NAMESPACE_PREFIX):
        return _detection(
            syntax="unknown",
            reasons=reasons + ["CII-like root has an unrecognized namespace"],
            confidence="low",
            recognized_syntax=False,
            hybrid_pdf=hybrid_pdf,
        )

    context = _direct_child(root, "ExchangedDocumentContext")
    guideline = _direct_child(context, "GuidelineSpecifiedDocumentContextParameter")
    guideline_id = _text(guideline, "ID") if guideline is not None else None
    facturx_profile = FACTURX_PROFILES.get(guideline_id or "")
    if guideline_id in {NLCIUS_CIUS_ID, NLCIUS_GACCOUNT_ID}:
        entry = _registry_entry("UN/CEFACT CII")
        is_gaccount = guideline_id == NLCIUS_GACCOUNT_ID
        return _detection(
            country="Netherlands",
            syntax="UN/CEFACT CII",
            format_name="NLCIUS-CII",
            specification="NLCIUS-CII",
            profile=guideline_id,
            version="1.0.3.14",
            reasons=reasons
            + [
                "NLCIUS-CII exact guideline identifier recognized"
                + (" with G-account extension" if is_gaccount else "")
            ],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
        )
    if facturx_profile and guideline_id != "urn:cen.eu:en16931:2017":
        entry = _registry_entry("Factur-X/ZUGFeRD CII")
        return _detection(
            country="France" if facturx_profile != "MINIMUM" else None,
            syntax="UN/CEFACT CII",
            format_name="Factur-X/ZUGFeRD CII",
            specification="Factur-X/ZUGFeRD",
            profile=guideline_id,
            version=facturx_profile,
            reasons=reasons
            + [
                f"Exact Factur-X/ZUGFeRD profile identifier recognized: {facturx_profile}"
            ],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
        )
    if hybrid_pdf and guideline_id == "urn:cen.eu:en16931:2017":
        entry = _registry_entry("Factur-X/ZUGFeRD CII")
        return _detection(
            country="France",
            syntax="UN/CEFACT CII",
            format_name="Factur-X/ZUGFeRD CII",
            specification="Factur-X/ZUGFeRD",
            profile=guideline_id,
            version="EN 16931",
            reasons=reasons
            + [
                "Hybrid PDF CII and exact EN 16931 guideline identified Factur-X/ZUGFeRD EN 16931"
            ],
            confidence="medium",
            recognized_syntax=True,
            hybrid_pdf=True,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
        )
    if guideline_id == EN16931_CUSTOMIZATION_ID:
        entry = _registry_entry("EN 16931 CII")
        return _detection(
            syntax="UN/CEFACT CII",
            format_name="EN 16931 CII",
            specification="EN 16931",
            profile=guideline_id,
            reasons=reasons + ["EN 16931 CII guideline identifier recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
        )
    if guideline_id in {
        XRECHNUNG_3_CIUS_ID,
        XRECHNUNG_3_EXTENSION_ID,
        XRECHNUNG_3_CVD_ID,
    }:
        entry = _registry_entry("XRechnung CII")
        profile_version = "3.0"
        specification = "XRechnung"
        if guideline_id == XRECHNUNG_3_EXTENSION_ID:
            specification = "XRechnung Extension"
        elif guideline_id == XRECHNUNG_3_CVD_ID:
            specification = "XRechnung CVD"
        return _detection(
            country="Germany",
            syntax="UN/CEFACT CII",
            format_name="XRechnung CII",
            specification=specification,
            profile=guideline_id,
            version=profile_version or None,
            reasons=reasons + ["XRechnung CII guideline identifier recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
        )
    if _is_facturx_guideline(guideline_id):
        return _detection(
            syntax="UN/CEFACT CII",
            format_name="Factur-X/ZUGFeRD CII",
            specification="Factur-X/ZUGFeRD",
            profile=guideline_id[:160] if guideline_id else None,
            reasons=reasons
            + ["Unsupported Factur-X/ZUGFeRD version or profile identifier"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            capability_status="NOT_SUPPORTED",
            identified_specification=True,
        )

    entry = _registry_entry("UN/CEFACT CII")
    return _detection(
        syntax="UN/CEFACT CII",
        format_name="UN/CEFACT CII",
        reasons=reasons + ["CII root and namespace recognized"],
        confidence="high",
        recognized_syntax=True,
        hybrid_pdf=hybrid_pdf,
        parser_adapter=entry.parser_adapter,
        capability_status=entry.capability_status,
    )


def detect_invoice(data: bytes) -> tuple[DetectionResult, bytes]:
    pdf_extraction: _PdfExtraction | None = None
    hybrid_pdf = False
    xml_data = data
    reasons: list[str] = []
    if data.startswith(b"%PDF"):
        pdf_extraction = extract_hybrid_xml(data)
        xml_data = pdf_extraction.xml_data
        hybrid_pdf = pdf_extraction.hybrid_pdf
        reasons = list(pdf_extraction.reasons)
        if xml_data is None:
            detection = _detection(
                syntax="unknown",
                reasons=reasons,
                confidence="low",
                recognized_syntax=False,
                hybrid_pdf=hybrid_pdf,
            )
            detection.embedded_xml_detected = pdf_extraction.embedded_xml_detected
            return detection, data

    try:
        root = parse_xml_secure(xml_data)
    except etree.XMLSyntaxError as exc:
        detection = _detection(
            syntax="unknown",
            reasons=reasons + [f"Malformed XML: {exc.msg[:160]}"],
            confidence="low",
            recognized_syntax=False,
            hybrid_pdf=hybrid_pdf,
        )
        if pdf_extraction is not None:
            detection.embedded_xml_detected = pdf_extraction.embedded_xml_detected
        return detection, xml_data

    root_name = etree.QName(root).localname
    namespace = etree.QName(root).namespace or ""
    if root_name in UBL_ROOTS and namespace.startswith(UBL_NAMESPACE_PREFIX):
        detection = _detect_ubl(root, hybrid_pdf=hybrid_pdf, reasons=reasons)
    elif root_name in CII_ROOTS:
        detection = _detect_cii(root, hybrid_pdf=hybrid_pdf, reasons=reasons)
    elif root_name == "Invoice" and namespace == ESLOG_NAMESPACE:
        entry = _registry_entry("e-SLOG")
        detection = _detection(
            country="Slovenia",
            syntax="e-SLOG",
            format_name="e-SLOG",
            specification="e-SLOG",
            profile=namespace,
            version="2.0",
            reasons=reasons + ["Exact e-SLOG 2.0 root and namespace recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=False,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
        )
    elif root_name == "Invoice" and namespace == ISDOC_NAMESPACE:
        entry = _registry_entry("ISDOC")
        version = root.get("version")
        known_version = version == "6.0.2"
        detection = _detection(
            country="Czech Republic",
            syntax="ISDOC",
            format_name="ISDOC",
            specification="ISDOC",
            profile=namespace,
            version=version,
            reasons=reasons
            + (
                ["Exact ISDOC 6.0.2 namespace and root recognized"]
                if known_version
                else ["ISDOC namespace recognized but version is unsupported"]
            ),
            confidence="high",
            recognized_syntax=known_version,
            hybrid_pdf=False,
            parser_adapter=entry.parser_adapter if known_version else None,
            capability_status="PARTIALLY_SUPPORTED" if known_version else "NOT_SUPPORTED",
            identified_specification=known_version,
            identified_profile=known_version,
        )
        detection.profile = namespace
    elif root_name == "Faktura" and namespace == KSEF_FA3_NAMESPACE:
        entry = _registry_entry("KSeF FA(3)")
        header = _direct_child(root, "Naglowek")
        code = _direct_child(header, "KodFormularza") if header is not None else None
        system_code = code.get("kodSystemowy") if code is not None else None
        schema_version = code.get("wersjaSchemy") if code is not None else None
        known_profile = (
            system_code == "FA (3)" and schema_version == "1-0E"
        )
        detection = _detection(
            country="Poland",
            syntax="KSeF FA(3)",
            format_name="KSeF FA(3)",
            specification="KSeF",
            profile=system_code,
            version=schema_version,
            reasons=reasons
            + ["KSeF FA(3) exact namespace and schema header recognized"]
            if known_profile
            else reasons
            + ["KSeF FA(3) namespace recognized but schema version is unsupported"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=False,
            parser_adapter=entry.parser_adapter if known_profile else None,
            capability_status=(
                "PARSING_AND_PDF_TESTED" if known_profile else "NOT_SUPPORTED"
            ),
            identified_specification=True,
            identified_profile=known_profile,
        )
    elif root_name == "Facturae" and namespace.startswith(FACTURAE_NAMESPACE_PREFIX):
        entry = _registry_entry("Facturae")
        version = namespace.rsplit("/v", 1)[-1].split("/", 1)[0] if "/v" in namespace else None
        detection = _detection(
            country="Spain",
            syntax="Facturae XML",
            format_name="Facturae",
            specification="Facturae",
            profile=namespace,
            version=version,
            reasons=reasons + ["Facturae root and namespace recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=False,
            capability_status="NOT_SUPPORTED",
            identified_specification=True,
            identified_profile=version is not None,
        )
    elif root_name == "FatturaElettronica" and namespace == FATTURAPA_NAMESPACE:
        entry = _registry_entry("FatturaPA")
        profile = root.get("versione")
        known_profile = profile in {"FPR12", "FPA12"}
        detection = _detection(
            country="Italy",
            syntax="FatturaPA",
            format_name="FatturaPA",
            specification="FatturaPA",
            profile=profile,
            version="1.2",
            reasons=reasons + ["FatturaPA root and v1.2 namespace recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=(
                entry.capability_status if known_profile else "PARTIALLY_SUPPORTED"
            ),
            identified_specification=True,
            identified_profile=known_profile,
        )
    elif root_name == "Invoice" and namespace.startswith(EBINTERFACE_NAMESPACE_PREFIX):
        entry = _registry_entry("ebInterface")
        version = namespace.rsplit("/", 2)[-2].replace("p", ".")
        is_61 = namespace.endswith("/6p1/")
        detection = _detection(
            country="Austria",
            syntax="ebInterface XML",
            format_name="ebInterface",
            specification="ebInterface",
            version=version,
            reasons=reasons
            + [
                "ebInterface namespace recognized"
                if is_61
                else "ebInterface version is recognized but not supported"
            ],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter if is_61 else None,
            capability_status=(entry.capability_status if is_61 else "NOT_SUPPORTED"),
            identified_specification=True,
        )
    else:
        detection = _detection(
            syntax=root_name,
            reasons=reasons + ["XML root is not a currently supported invoice syntax"],
            confidence="low",
            recognized_syntax=False,
            hybrid_pdf=hybrid_pdf,
        )

    if pdf_extraction is not None:
        detection.hybrid_pdf = pdf_extraction.hybrid_pdf
        detection.embedded_xml_detected = pdf_extraction.embedded_xml_detected
    return detection, xml_data
