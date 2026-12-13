import hashlib
from dataclasses import dataclass
from io import BytesIO

from lxml import etree
from pypdf import PdfReader, get_configuration
from pypdf.errors import PdfReadError, PyPdfError
from pypdf.generic import ArrayObject, DictionaryObject, NullObject

from app.normalization.invoice_model import (
    CapabilityStatus,
    DetectionResult,
    ProfileCandidate,
    ProfileResolutionStatus,
)
from app.profiles.peppol import (
    PEPPOL_CUSTOMIZATION_ID,
    PEPPOL_CUSTOMIZATION_PREFIX,
    PEPPOL_PROFILE_IDS,
    identify_peppol_profile,
)
from app.profiles.registry import REGISTRY, FormatRegistryEntry
from app.profiles.resolver import resolve_profile

UBL_ROOTS = {"Invoice", "CreditNote"}
CII_ROOTS = {"CrossIndustryInvoice"}
UBL_NAMESPACE_PREFIX = "urn:oasis:names:specification:ubl:schema:xsd:"
CII_NAMESPACE_PREFIX = "urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:"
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
FINVOICE_ROOT_NAMES = {"Finvoice", "TEAPPSXML"}
SVEFAKTURA_PROFILE_PREFIXES = (
    "urn:sfti:",
)
OIOUBL_PROFILE_PREFIXES = (
    "urn:www.nesubl.eu:",
    "urn:oioubl:",
)
EHF_PROFILE_MARKERS = ("urn:fdc:difi.no:", ":ehf:")
CIUS_PT_PROFILE_MARKERS = ("cius-pt", "ciuspt")
HR_CIUS_PROFILE_MARKERS = (
    "urn:hr:cius",
    "hrcius",
    "hr-cius",
    "e-racun",
    "eracun",
)
NLCIUS_CIUS_ID = "urn:cen.eu:en16931:2017#compliant#urn:fdc:nen.nl:nlcius:v1.0"
NLCIUS_BASE_PREFIX = "urn:cen.eu:en16931:2017#compliant#urn:fdc:nen.nl:nlcius:"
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
UNTDID_DOCUMENT_TYPES = {
    "325": "ProformaInvoice",
    "380": "Invoice",
    "381": "CreditNote",
    "383": "DebitNote",
    "384": "Correction",
    "386": "AdvanceInvoice",
    "389": "SelfBilled",
}

EUROPEAN_PARTY_COUNTRY_NAMES = {
    "AT": "Austria",
    "BE": "Belgium",
    "BG": "Bulgaria",
    "HR": "Croatia",
    "CY": "Cyprus",
    "CZ": "Czech Republic",
    "DK": "Denmark",
    "EE": "Estonia",
    "FI": "Finland",
    "FR": "France",
    "DE": "Germany",
    "GR": "Greece",
    "HU": "Hungary",
    "IE": "Ireland",
    "IT": "Italy",
    "LV": "Latvia",
    "LT": "Lithuania",
    "LU": "Luxembourg",
    "MT": "Malta",
    "NL": "Netherlands",
    "PL": "Poland",
    "PT": "Portugal",
    "RO": "Romania",
    "SK": "Slovakia",
    "SI": "Slovenia",
    "ES": "Spain",
    "SE": "Sweden",
    "NO": "Norway",
    "CH": "Switzerland",
    "IS": "Iceland",
    "LI": "Liechtenstein",
    "GB": "United Kingdom",
    "TR": "Turkey",
    "RS": "Serbia",
    "MK": "North Macedonia",
    "BA": "Bosnia and Herzegovina",
    "ME": "Montenegro",
    "AL": "Albania",
    "XK": "Kosovo",
    "MD": "Moldova",
    "UA": "Ukraine",
    "GE": "Georgia",
    "AM": "Armenia",
    "AZ": "Azerbaijan",
}


@dataclass(frozen=True)
class _PdfExtraction:
    xml_data: bytes | None
    hybrid_pdf: bool
    embedded_xml_detected: bool
    reasons: tuple[str, ...]
    attachments: tuple["_PdfAttachment", ...] = ()
    xml_checksum: str | None = None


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


def _ubl_party_country(root: etree._Element, party_name: str) -> str | None:
    party = _direct_child(root, party_name)
    party = _direct_child(party, "Party")
    address = _direct_child(party, "PostalAddress")
    country = _direct_child(address, "Country")
    return _text(country, "IdentificationCode")


def _cii_party_country(root: etree._Element, party_name: str) -> str | None:
    party = next(
        (
            node
            for node in root.iter()
            if isinstance(node.tag, str)
            and etree.QName(node).localname == party_name
        ),
        None,
    )
    if party is None:
        return None
    country = next(
        (
            node
            for node in party.iter()
            if isinstance(node.tag, str)
            and etree.QName(node).localname == "CountryID"
        ),
        None,
    )
    return (country.text or "").strip() if country is not None and country.text else None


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
    document_type: str | None = None,
    identifiers: dict[str, str] | None = None,
    resolution_status: ProfileResolutionStatus | None = None,
    ambiguous_candidates: list[ProfileCandidate] | None = None,
) -> DetectionResult:
    source_identifiers = {
        "payload_source": "embedded_pdf_xml" if hybrid_pdf else "xml_payload",
        **(identifiers or {}),
    }
    if syntax == "UBL" and document_type == "Invoice":
        document_type = UNTDID_DOCUMENT_TYPES.get(
            source_identifiers.get("document_type_code", ""),
            document_type,
        )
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
        profile_resolution=resolve_profile(
            syntax=syntax,
            country=country,
            format_name=format_name,
            specification=specification,
            profile=profile,
            version=version,
            document_type=document_type,
            confidence=confidence,
            recognized_syntax=recognized_syntax,
            identified_specification=identified_specification,
            identified_profile=identified_profile,
            capability_status=capability_status,
            parser_adapter=parser_adapter,
            identifiers=source_identifiers,
            evidence=reasons,
            status_override=resolution_status,
            ambiguous_candidates=ambiguous_candidates,
        ),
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


def is_xml_mime_type(mime_type: str | None) -> bool:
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


def _safe_attachment_name(name: str) -> str:
    basename = name.replace("\\", "/").rsplit("/", 1)[-1]
    return "".join(
        character
        if character.isprintable() and character not in {"<", ">", '"', "'"}
        else "_"
        for character in basename
    )[:160] or "unnamed"


def _cii_guideline_id(root: etree._Element) -> str | None:
    context = _direct_child(root, "ExchangedDocumentContext")
    guideline = _direct_child(context, "GuidelineSpecifiedDocumentContextParameter")
    return _text(guideline, "ID") if guideline is not None else None


def _fatturapa_document_type(root: etree._Element) -> tuple[str | None, str | None]:
    body = _direct_child(root, "FatturaElettronicaBody")
    general_data = _direct_child(body, "DatiGenerali")
    document_data = _direct_child(general_data, "DatiGeneraliDocumento")
    type_code = _text(document_data, "TipoDocumento")
    if type_code in {"TD04", "TD08"}:
        return "CreditNote", type_code
    if type_code in {
        "TD01",
        "TD02",
        "TD03",
        "TD05",
        "TD06",
        "TD24",
        "TD25",
        "TD26",
        "TD27",
    }:
        return "Invoice", type_code
    return None, type_code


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
            is_xml = _has_xml_name(attachment.names) or is_xml_mime_type(
                attachment.mime_type
            )
            if not is_xml:
                continue
            embedded_xml_detected = True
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
                tuple(attachments),
            )
        if candidates:
            selected = candidates[0][0]
            canonical_name = _canonical_facturx_name(selected.names)
            metadata_reasons: list[str] = []
            if not selected.associated or selected.relationship != "/Alternative":
                metadata_reasons.append(
                    "Embedded XML attachment relationship metadata is incorrect; "
                    "expected /AF with /AFRelationship /Alternative."
                )
            if not is_xml_mime_type(selected.mime_type):
                metadata_reasons.append(
                    "Embedded XML attachment MIME metadata is not application/xml "
                    "or a compatible XML media type."
                )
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
                    *metadata_reasons,
                ),
                tuple(attachments),
                hashlib.sha256(candidates[0][1]).hexdigest(),
            )
        if unsupported_profile_candidates:
            return _PdfExtraction(
                unsupported_profile_candidates[0][1],
                hybrid_pdf,
                embedded_xml_detected,
                ("Factur-X/ZUGFeRD CII attachment requires profile detection.",),
                tuple(attachments),
                hashlib.sha256(unsupported_profile_candidates[0][1]).hexdigest(),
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
            tuple(attachments),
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
    if not namespace.startswith(UBL_NAMESPACE_PREFIX):
        return _detection(
            syntax="unknown",
            reasons=reasons + ["UBL-like root has an unrecognized namespace"],
            confidence="low",
            recognized_syntax=False,
            hybrid_pdf=hybrid_pdf,
            document_type=root_name,
            identifiers={"root_element": root_name, "root_namespace": namespace},
        )
    if not namespace.endswith(expected_suffix):
        release = namespace.rsplit("-", 1)[-1]
        return _detection(
            syntax="UBL",
            format_name="UBL XML",
            version=release or None,
            reasons=reasons + ["UBL namespace version is not implemented"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            document_type=root_name,
            identifiers={"root_element": root_name, "root_namespace": namespace},
            resolution_status="UNSUPPORTED_VERSION",
        )

    document_type_code = _text(
        root,
        "CreditNoteTypeCode" if root_name == "CreditNote" else "InvoiceTypeCode",
    )
    document_type = (
        UNTDID_DOCUMENT_TYPES.get(document_type_code or "", root_name)
        if root_name == "Invoice"
        else root_name
    )
    customization_id = _text(root, "CustomizationID")
    profile_id = _text(root, "ProfileID")
    identifiers = {"root_element": root_name, "root_namespace": namespace}
    if document_type_code:
        identifiers["document_type_code"] = document_type_code
    if customization_id:
        identifiers["customization_id"] = customization_id
    if profile_id:
        identifiers["profile_id"] = profile_id

    national_profile: tuple[str, str, str, str | None, str | None] | None = None
    combined_profile = ((customization_id or "") + " " + (profile_id or "")).casefold()
    if any(marker in combined_profile for marker in OIOUBL_PROFILE_PREFIXES):
        national_profile = ("Denmark", "OIOUBL", "OIOUBL", "2.1", "ubl")
    elif any(marker in combined_profile for marker in EHF_PROFILE_MARKERS):
        national_profile = ("Norway", "EHF", "EHF / Peppol BIS", "3.0", "ubl")
    elif any(marker in combined_profile for marker in CIUS_PT_PROFILE_MARKERS):
        national_profile = ("Portugal", "CIUS-PT", "CIUS-PT", None, "ubl")
    elif any(marker in combined_profile for marker in HR_CIUS_PROFILE_MARKERS):
        national_profile = ("Croatia", "HR CIUS / eRačun", "Croatian CIUS", None, "ubl")
    elif any(marker in combined_profile for marker in SVEFAKTURA_PROFILE_PREFIXES):
        national_profile = ("Sweden", "Svefaktura", "Svefaktura", "1.0", "ubl")

    if national_profile is not None:
        country, format_name, specification, version, parser_adapter = national_profile
        entry = next(
            (item for item in REGISTRY if item.format_name == format_name),
            None,
        )
        return _detection(
            country=country,
            syntax="UBL",
            format_name=format_name,
            specification=specification,
            profile=customization_id or profile_id,
            version=version,
            reasons=reasons + [f"Exact {format_name} profile evidence recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=parser_adapter,
            capability_status=(
                entry.capability_status if entry is not None else "PARTIALLY_SUPPORTED"
            ),
            identified_specification=True,
            identified_profile=True,
            document_type=root_name,
            identifiers=identifiers,
        )
    if (
        customization_id
        and customization_id.startswith(PEPPOL_CUSTOMIZATION_PREFIX)
        and customization_id != PEPPOL_CUSTOMIZATION_ID
    ):
        entry = _registry_entry("UBL XML")
        unsupported_version = customization_id[
            len(PEPPOL_CUSTOMIZATION_PREFIX) :
        ].split("#", 1)[0]
        return _detection(
            syntax="UBL",
            format_name="Peppol BIS Billing",
            specification="Peppol BIS Billing",
            profile=customization_id,
            version=unsupported_version or None,
            reasons=reasons
            + ["Peppol customization identifier names an unsupported release"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            document_type=root_name,
            identifiers=identifiers,
            resolution_status="UNSUPPORTED_VERSION",
        )
    peppol_customization = customization_id == PEPPOL_CUSTOMIZATION_ID
    peppol_profile = profile_id in PEPPOL_PROFILE_IDS
    identified_peppol = identify_peppol_profile(root, "UBL")
    recognized_other_customization = (
        customization_id
        in {
            ROCIUS_ID,
            NLCIUS_CIUS_ID,
            EN16931_CUSTOMIZATION_ID,
            XRECHNUNG_3_CIUS_ID,
            XRECHNUNG_3_EXTENSION_ID,
            XRECHNUNG_3_CVD_ID,
        }
        or bool(
            customization_id
            and customization_id.startswith(
                (NLCIUS_BASE_PREFIX, XRECHNUNG_CUSTOMIZATION_PREFIX)
            )
        )
    )
    invalid_peppol_pair = (
        (peppol_customization and identified_peppol is None)
        or (
            peppol_profile
            and not peppol_customization
            and not recognized_other_customization
        )
        or (
            customization_id == EN16931_CUSTOMIZATION_ID and peppol_profile
        )
    )
    if invalid_peppol_pair:
        entry = _registry_entry("UBL XML")
        peppol_identifier = (
            customization_id
            if customization_id
            and customization_id.startswith(PEPPOL_CUSTOMIZATION_PREFIX)
            else profile_id
        )
        peppol_candidate = ProfileCandidate(
            syntax="UBL",
            format="Peppol BIS Billing",
            specification="Peppol BIS Billing",
            profile=peppol_identifier,
            version="3.0",
            document_type=document_type,
            implementation_status="IDENTIFIED_NOT_IMPLEMENTED",
            evidence=[
                value
                for value in (customization_id, profile_id)
                if value is not None
            ],
            reason=(
                "The Peppol customization and process identifiers are incomplete "
                "or inconsistent for this document type."
            ),
        )
        generic_is_en16931 = customization_id == EN16931_CUSTOMIZATION_ID
        generic_candidate = ProfileCandidate(
            syntax="UBL",
            format="EN 16931 UBL" if generic_is_en16931 else "UBL XML",
            specification="EN 16931" if generic_is_en16931 else None,
            profile=customization_id if generic_is_en16931 else None,
            document_type=document_type,
            implementation_status="IDENTIFIED_SUPPORTED",
            evidence=[f"UBL root and namespace: {namespace}"],
            reason="Generic UBL remains parseable; no Peppol profile was selected.",
        )
        return _detection(
            syntax="UBL",
            format_name="UBL XML",
            profile=customization_id or profile_id,
            reasons=reasons
            + ["Peppol identifiers are incomplete or conflict with document type"],
            confidence="medium",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            document_type=root_name,
            identifiers=identifiers,
            ambiguous_candidates=[peppol_candidate, generic_candidate],
        )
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
            document_type=root_name,
            identifiers=identifiers,
        )
    if customization_id and customization_id.startswith(
        "urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:"
    ):
        entry = _registry_entry("UBL XML")
        unsupported_version = customization_id.rsplit(":", 1)[-1]
        return _detection(
            country="Romania",
            syntax="UBL",
            format_name="RO_CIUS",
            specification="RO_CIUS",
            profile=customization_id,
            version=unsupported_version or None,
            reasons=reasons + ["RO_CIUS identifier recognized, but its version is not implemented"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            document_type=root_name,
            identifiers=identifiers,
            resolution_status="UNSUPPORTED_VERSION",
        )
    if (
        customization_id
        and customization_id in {NLCIUS_CIUS_ID, NLCIUS_GACCOUNT_ID}
        and root_name in UBL_ROOTS
    ):
        entry = _registry_entry("NLCIUS/SI-UBL")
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
            document_type=root_name,
            identifiers=identifiers,
        )
    if customization_id and customization_id.startswith(NLCIUS_BASE_PREFIX):
        entry = _registry_entry("UBL XML")
        return _detection(
            country="Netherlands",
            syntax="UBL",
            format_name="SI-UBL 2.0",
            specification="SI-UBL 2.0 / NLCIUS",
            profile=customization_id,
            version=customization_id[len(NLCIUS_BASE_PREFIX) :].split("#", 1)[0]
            or None,
            reasons=reasons + ["NLCIUS identifier recognized, but its version is not implemented"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            document_type=root_name,
            identifiers=identifiers,
            resolution_status="UNSUPPORTED_VERSION",
        )
    if identified_peppol is not None:
        entry = _registry_entry("Peppol BIS Billing")
        seller_country = _ubl_party_country(root, "AccountingSupplierParty")
        buyer_country = _ubl_party_country(root, "AccountingCustomerParty")
        party_country = seller_country or buyer_country
        country = EUROPEAN_PARTY_COUNTRY_NAMES.get(party_country or "")
        return _detection(
            syntax="UBL",
            country=country,
            format_name="Peppol BIS Billing",
            specification="Peppol BIS Billing",
            profile=customization_id,
            version="3.0",
            reasons=reasons
            + ["Exact Peppol BIS Billing identifiers recognized"]
            + (
                ["Greek parties are covered by the confirmed Peppol BIS profile"]
                if country == "Greece"
                else []
            ),
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
            document_type=root_name,
            identifiers=identifiers,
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
            document_type=root_name,
            identifiers=identifiers,
        )
    if customization_id and customization_id.startswith(
        XRECHNUNG_CUSTOMIZATION_PREFIX
    ):
        entry = _registry_entry("XRechnung UBL")
        customization_suffix = customization_id.removeprefix(
            XRECHNUNG_CUSTOMIZATION_PREFIX
        )
        unsupported_version = customization_suffix.split("#", 1)[0]
        release_status: ProfileResolutionStatus = (
            "IDENTIFIED_NOT_IMPLEMENTED"
            if "#" in customization_suffix and unsupported_version == "3.0"
            else "UNSUPPORTED_VERSION"
        )
        version_reason = (
            "XRechnung profile identifier is recognized but this profile variant is not implemented"
            if release_status == "IDENTIFIED_NOT_IMPLEMENTED"
            else "XRechnung identifier recognized, but its version is not implemented"
        )
        return _detection(
            country="Germany",
            syntax="UBL",
            format_name="XRechnung UBL",
            specification="XRechnung",
            profile=customization_id,
            version=unsupported_version or None,
            reasons=reasons + [version_reason],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            document_type=root_name,
            identifiers=identifiers,
            resolution_status=release_status,
        )
    if customization_id == EN16931_CUSTOMIZATION_ID:
        entry = _registry_entry("EN 16931 UBL")
        seller_country = _ubl_party_country(root, "AccountingSupplierParty")
        buyer_country = _ubl_party_country(root, "AccountingCustomerParty")
        party_country = seller_country or buyer_country
        country_by_code = {
            "GR": "Greece",
            "LV": "Latvia",
            "SK": "Slovakia",
            "IE": "Ireland",
            "BG": "Bulgaria",
        }
        return _detection(
            country=country_by_code.get(party_country or ""),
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
            document_type=root_name,
            identifiers=identifiers,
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
        document_type=root_name,
        identifiers=identifiers,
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
            document_type="CrossIndustryInvoice",
            identifiers={"root_element": "CrossIndustryInvoice", "root_namespace": namespace},
        )

    exchanged_document = _direct_child(root, "ExchangedDocument")
    cii_type_code = _text(exchanged_document, "TypeCode")
    document_type = UNTDID_DOCUMENT_TYPES.get(cii_type_code or "")
    context = _direct_child(root, "ExchangedDocumentContext")
    guideline = _direct_child(context, "GuidelineSpecifiedDocumentContextParameter")
    guideline_id = _text(guideline, "ID") if guideline is not None else None
    identifiers = {"root_element": "CrossIndustryInvoice", "root_namespace": namespace}
    if guideline_id:
        identifiers["guideline_id"] = guideline_id
    if cii_type_code:
        identifiers["document_type_code"] = cii_type_code
    facturx_profile = FACTURX_PROFILES.get(guideline_id or "")
    if guideline_id in {NLCIUS_CIUS_ID, NLCIUS_GACCOUNT_ID}:
        entry = _registry_entry("NLCIUS-CII")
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
            document_type=document_type,
            identifiers=identifiers,
        )
    if guideline_id and guideline_id.startswith(NLCIUS_BASE_PREFIX):
        entry = _registry_entry("UN/CEFACT CII")
        unsupported_version = guideline_id[len(NLCIUS_BASE_PREFIX) :].split(
            "#", 1
        )[0]
        return _detection(
            country="Netherlands",
            syntax="UN/CEFACT CII",
            format_name="NLCIUS-CII",
            specification="NLCIUS-CII",
            profile=guideline_id,
            version=unsupported_version or None,
            reasons=reasons
            + ["NLCIUS-CII identifier recognized, but its version is not implemented"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            document_type=document_type,
            identifiers=identifiers,
            resolution_status="UNSUPPORTED_VERSION",
        )
    if facturx_profile and guideline_id != "urn:cen.eu:en16931:2017":
        entry = _registry_entry("Factur-X/ZUGFeRD CII")
        identifiers["profile_family"] = facturx_profile
        return _detection(
            syntax="UN/CEFACT CII",
            format_name="Factur-X/ZUGFeRD CII",
            specification="Factur-X/ZUGFeRD",
            profile=guideline_id,
            version=None,
            reasons=reasons
            + [
                f"Exact Factur-X/ZUGFeRD profile identifier recognized: {facturx_profile}",
                "The guideline identifier does not establish the document release or CII schema release.",
            ],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
            document_type=document_type,
            identifiers=identifiers,
            resolution_status="IDENTIFIED_NOT_IMPLEMENTED",
        )
    if hybrid_pdf and guideline_id == "urn:cen.eu:en16931:2017":
        entry = _registry_entry("Factur-X/ZUGFeRD CII")
        identifiers["profile_family"] = "EN 16931"
        return _detection(
            syntax="UN/CEFACT CII",
            format_name="Factur-X/ZUGFeRD CII",
            specification="Factur-X/ZUGFeRD",
            profile=guideline_id,
            version=None,
            reasons=reasons
            + [
                "Hybrid PDF CII and exact EN 16931 guideline identified Factur-X/ZUGFeRD EN 16931",
                "The guideline identifier does not establish the document release or CII schema release.",
            ],
            confidence="medium",
            recognized_syntax=True,
            hybrid_pdf=True,
            parser_adapter=entry.parser_adapter,
            capability_status="PARTIALLY_SUPPORTED",
            identified_specification=True,
            identified_profile=True,
            document_type=document_type,
            identifiers=identifiers,
            resolution_status="IDENTIFIED_NOT_IMPLEMENTED",
        )
    if guideline_id == EN16931_CUSTOMIZATION_ID:
        entry = _registry_entry("EN 16931 CII")
        seller_country = _cii_party_country(root, "SellerTradeParty")
        buyer_country = _cii_party_country(root, "BuyerTradeParty")
        party_country = seller_country or buyer_country
        country_by_code = {
            "GR": "Greece",
            "LV": "Latvia",
            "SK": "Slovakia",
            "IE": "Ireland",
            "BG": "Bulgaria",
        }
        return _detection(
            country=country_by_code.get(party_country or ""),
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
            document_type=document_type,
            identifiers=identifiers,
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
            document_type=document_type,
            identifiers=identifiers,
        )
    if guideline_id and guideline_id.startswith(XRECHNUNG_GUIDELINE_PREFIX):
        entry = _registry_entry("XRechnung CII")
        guideline_suffix = guideline_id.removeprefix(
            XRECHNUNG_GUIDELINE_PREFIX
        )
        unsupported_version = guideline_suffix.split("#", 1)[0]
        release_status: ProfileResolutionStatus = (
            "IDENTIFIED_NOT_IMPLEMENTED"
            if "#" in guideline_suffix and unsupported_version == "3.0"
            else "UNSUPPORTED_VERSION"
        )
        version_reason = (
            "XRechnung CII profile identifier is recognized but this profile variant is not implemented"
            if release_status == "IDENTIFIED_NOT_IMPLEMENTED"
            else "XRechnung CII identifier recognized, but its version is not implemented"
        )
        return _detection(
            country="Germany",
            syntax="UN/CEFACT CII",
            format_name="XRechnung CII",
            specification="XRechnung",
            profile=guideline_id,
            version=unsupported_version or None,
            reasons=reasons + [version_reason],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            document_type=document_type,
            identifiers=identifiers,
            resolution_status=release_status,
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
            document_type=document_type,
            identifiers=identifiers,
            resolution_status="UNSUPPORTED_VERSION",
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
        document_type=document_type,
        identifiers=identifiers,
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
            _apply_pdf_extraction_state(detection, data, pdf_extraction)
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
        _apply_pdf_extraction_state(detection, data, pdf_extraction)
        return detection, xml_data

    root_name = etree.QName(root).localname
    namespace = etree.QName(root).namespace or ""
    if root_name in UBL_ROOTS and namespace.startswith(UBL_NAMESPACE_PREFIX):
        detection = _detect_ubl(root, hybrid_pdf=hybrid_pdf, reasons=reasons)
    elif root_name in CII_ROOTS:
        detection = _detect_cii(root, hybrid_pdf=hybrid_pdf, reasons=reasons)
    elif root_name == "Invoice" and namespace == ESLOG_NAMESPACE:
        entry = _registry_entry("e-SLOG")
        invoic = _direct_child(root, "M_INVOIC")
        bgm = _direct_child(invoic, "S_BGM")
        document_name = _direct_child(bgm, "C_C002")
        document_type_code = _text(document_name, "D_1001")
        document_type = {
            "380": "Invoice",
            "381": "CreditNote",
        }.get(document_type_code or "")
        supported_document = document_type is not None
        detection = _detection(
            country="Slovenia",
            syntax="e-SLOG",
            format_name="e-SLOG",
            specification="e-SLOG",
            profile=namespace,
            version="2.0",
            reasons=reasons
            + ["Exact e-SLOG 2.0 root and namespace recognized"]
            + (
                [f"e-SLOG document type code {document_type_code} recognized"]
                if supported_document
                else [
                    "e-SLOG document type code is missing or not a verified "
                    "Invoice/CreditNote code"
                ]
            ),
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=False,
            parser_adapter=entry.parser_adapter if supported_document else None,
            capability_status=(
                "PARTIALLY_SUPPORTED" if supported_document else "NOT_SUPPORTED"
            ),
            identified_specification=True,
            identified_profile=True,
            document_type=document_type,
            identifiers={
                "root_element": root_name,
                "root_namespace": namespace,
                **(
                    {"document_type_code": document_type_code}
                    if document_type_code
                    else {}
                ),
            },
            resolution_status=(
                None if supported_document else "IDENTIFIED_NOT_IMPLEMENTED"
            ),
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
            document_type="Invoice",
            identifiers={
                "root_element": root_name,
                "root_namespace": namespace,
                **({"format_version": version} if version else {}),
            },
            resolution_status=None if known_version else "UNSUPPORTED_VERSION",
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
            document_type=(
                "Invoice"
                if system_code == "FA (3)"
                else root_name
            ),
            identifiers={
                "root_element": root_name,
                "root_namespace": namespace,
                **({"form_code": system_code} if system_code else {}),
                **({"schema_version": schema_version} if schema_version else {}),
            },
            resolution_status=None if known_profile else "UNSUPPORTED_VERSION",
        )
    elif root_name == "Facturae" and namespace.startswith(FACTURAE_NAMESPACE_PREFIX):
        entry = _registry_entry("Facturae")
        version = namespace.rsplit("/v", 1)[-1].split("/", 1)[0] if "/v" in namespace else None
        known_version = version == "3.2.2" and namespace == (
            "http://www.facturae.es/Facturae/2014/v3.2.2/Facturae"
        )
        invoice_node = _direct_child(root, "Invoices")
        if invoice_node is not None:
            invoice_node = _direct_child(invoice_node, "Invoice")
        invoice_header = _direct_child(invoice_node, "InvoiceHeader") if invoice_node is not None else None
        invoice_class = _text(invoice_header, "InvoiceClass")
        invoice_document_type = _text(invoice_header, "InvoiceDocumentType")
        if invoice_class in {"CR", "CO", "OR", "RC", "RA", "RS"}:
            document_type = "Correction"
        elif invoice_class in {"CN", "CD"}:
            document_type = "CreditNote"
        else:
            document_type = "Invoice"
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
            parser_adapter=entry.parser_adapter if known_version else None,
            capability_status="PARSING_AND_PDF_TESTED" if known_version else "NOT_SUPPORTED",
            identified_specification=True,
            identified_profile=known_version,
            document_type=document_type,
            identifiers={
                "root_element": root_name,
                "root_namespace": namespace,
                **({"facturae_version": version} if version else {}),
                **({"invoice_document_type": invoice_document_type} if invoice_document_type else {}),
                **({"invoice_class": invoice_class} if invoice_class else {}),
            },
            resolution_status=None if known_version else "UNSUPPORTED_VERSION",
        )
    elif root_name == "FatturaElettronica" and namespace == FATTURAPA_NAMESPACE:
        entry = _registry_entry("FatturaPA")
        profile = root.get("versione")
        known_profile = profile in {"FPR12", "FPA12"}
        document_type, type_code = _fatturapa_document_type(root)
        detection = _detection(
            country="Italy",
            syntax="FatturaPA",
            format_name="FatturaPA",
            specification="FatturaPA",
            profile=profile,
            version="1.2" if known_profile else None,
            reasons=reasons + ["FatturaPA root and v1.2 namespace recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=hybrid_pdf,
            parser_adapter=entry.parser_adapter if known_profile else None,
            capability_status=(
                entry.capability_status if known_profile else "NOT_SUPPORTED"
            ),
            identified_specification=True,
            identified_profile=known_profile,
            document_type=document_type,
            identifiers={
                "root_element": root_name,
                "root_namespace": namespace,
                **({"format_profile": profile} if profile else {}),
                **({"document_type_code": type_code} if type_code else {}),
            },
            resolution_status=None if known_profile else "UNSUPPORTED_VERSION",
        )
    elif (
        root_name in UBL_ROOTS
        and (
            "sfti" in namespace.casefold()
            or "svefaktura" in namespace.casefold()
            or "urn:sfti:" in namespace.casefold()
        )
    ):
        entry = _registry_entry("Svefaktura")
        detection = _detection(
            country="Sweden",
            syntax="Svefaktura XML",
            format_name="Svefaktura",
            specification="Svefaktura",
            profile="urn:sfti:documents:BasicInvoice",
            version="1.0",
            reasons=reasons + ["Svefaktura/SFTI namespace recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=False,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
            document_type=root_name,
            identifiers={
                "root_element": root_name,
                "root_namespace": namespace,
            },
        )
    elif root_name in FINVOICE_ROOT_NAMES:
        finvoice_profile = "TEAPPSXML" if root_name == "TEAPPSXML" else "Finvoice"
        entry = _registry_entry(finvoice_profile)
        version_node = _direct_child(root, "MessageDetails")
        version = _text(version_node, "MessageIdentifier") or entry.version
        detection = _detection(
            country="Finland",
            syntax="Finvoice XML" if finvoice_profile == "Finvoice" else "TEAPPSXML",
            format_name=finvoice_profile,
            specification=finvoice_profile,
            profile=root_name,
            version=version,
            reasons=reasons + [f"Exact {finvoice_profile} root element recognized"],
            confidence="high",
            recognized_syntax=True,
            hybrid_pdf=False,
            parser_adapter=entry.parser_adapter,
            capability_status=entry.capability_status,
            identified_specification=True,
            identified_profile=True,
            document_type="Invoice",
            identifiers={
                "root_element": root_name,
                "root_namespace": namespace,
                "format_profile": finvoice_profile,
            },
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
            document_type="Invoice",
            identifiers={"root_element": root_name, "root_namespace": namespace},
            resolution_status=None if is_61 else "UNSUPPORTED_VERSION",
        )
    else:
        detection = _detection(
            syntax=root_name,
            reasons=reasons + ["XML root is not a currently supported invoice syntax"],
            confidence="low",
            recognized_syntax=False,
            hybrid_pdf=hybrid_pdf,
        )

    _apply_pdf_extraction_state(detection, data, pdf_extraction)
    return detection, xml_data


def _apply_pdf_extraction_state(
    detection: DetectionResult,
    data: bytes,
    extraction: _PdfExtraction | None,
) -> None:
    detection.pdf_received = data.startswith(b"%PDF")
    if detection.pdf_received:
        from app.pdfa3 import verify_pdfa3

        status, reason, profile = verify_pdfa3(data)
        detection.pdfa3_status = status
        detection.pdfa3_validator = "VeraPDF" if status != "UNSUPPORTED" else None
        detection.pdfa3_profile = profile
        detection.pdfa3_reason = reason
    else:
        detection.pdfa3_status = "NOT_APPLICABLE"
    if extraction is None:
        return
    detection.hybrid_pdf = extraction.hybrid_pdf
    detection.embedded_xml_detected = extraction.embedded_xml_detected
    detection.embedded_xml_extracted = extraction.xml_data is not None
    detection.embedded_attachment_count = len(extraction.attachments)
    detection.embedded_attachment_names = sorted(
        {
            _safe_attachment_name(name)
            for attachment in extraction.attachments
            for name in attachment.names
        }
    )
    detection.embedded_xml_checksum = extraction.xml_checksum
    if extraction.attachments:
        xml_attachments = [
            attachment
            for attachment in extraction.attachments
            if _has_xml_name(attachment.names)
            or is_xml_mime_type(attachment.mime_type)
        ]
        if len(xml_attachments) == 1:
            detection.embedded_xml_relationship = xml_attachments[0].relationship
            detection.embedded_xml_mime_type = xml_attachments[0].mime_type
