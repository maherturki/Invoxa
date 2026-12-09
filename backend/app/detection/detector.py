from io import BytesIO

from lxml import etree
from pypdf import PdfReader

from app.normalization.invoice_model import DetectionResult

UBL_ROOTS = {"Invoice", "CreditNote"}
CII_ROOTS = {"CrossIndustryInvoice"}


def parse_xml_secure(data: bytes) -> etree._Element:
    parser = etree.XMLParser(
        resolve_entities=False,
        no_network=True,
        load_dtd=False,
        huge_tree=False,
        recover=False,
    )
    return etree.fromstring(data, parser)


def local_name(tag: str) -> str:
    return etree.QName(tag).localname


def extract_hybrid_xml(data: bytes) -> tuple[bytes | None, list[str]]:
    reasons: list[str] = []
    if not data.startswith(b"%PDF"):
        return None, reasons
    try:
        reader = PdfReader(BytesIO(data), strict=True)
        names = reader.attachments
        for name, content in names:
            if name.lower().endswith(".xml") or content[:1] in (b"<", b"\xef"):
                if len(content) > 25 * 1024 * 1024:
                    continue
                reasons.append("Embedded XML attachment detected")
                return content, reasons
    except Exception:
        return None, ["Invalid or malformed PDF/A-3"]
    return None, ["No embedded XML attachment detected"]


def detect_invoice(data: bytes) -> tuple[DetectionResult, bytes]:
    hybrid = data.startswith(b"%PDF")
    xml_data = data
    reasons: list[str] = []
    if hybrid:
        extracted, reasons = extract_hybrid_xml(data)
        if extracted is None:
            return DetectionResult(
                country=None,
                format=None,
                specification=None,
                profile=None,
                version=None,
                syntax="unknown",
                hybrid_pdf=True,
                confidence="low",
                reasons=reasons,
                recognized_syntax=False,
                identified_specification=False,
                identified_profile=False,
                successfully_parsed=False,
            ), data
        xml_data = extracted

    try:
        root = parse_xml_secure(xml_data)
    except etree.XMLSyntaxError as exc:
        return DetectionResult(
            country=None,
            format=None,
            specification=None,
            profile=None,
            version=None,
            syntax="unknown",
            hybrid_pdf=hybrid,
            confidence="low",
            reasons=reasons + [f"Malformed XML: {exc.msg[:160]}"],
            recognized_syntax=False,
            identified_specification=False,
            identified_profile=False,
            successfully_parsed=False,
        ), xml_data

    root_name = local_name(root.tag)
    root.nsmap.get(None) or next(iter(root.nsmap.values()), "")
    text = etree.tostring(root, encoding="unicode")

    if root_name in UBL_ROOTS:
        syntax = "UBL 2.1"
        format_name = "EN 16931 UBL"
        specification = "EN 16931"
        profile = None
        country = None
        if "peppol" in text.lower() or "urn:cen.eu:en16931" in text:
            format_name = "Peppol BIS Billing 3.0"
            specification = "Peppol BIS Billing"
            profile = "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
            version = "3.0"
        else:
            version = "2.1"
        if "Germany" in text or "DE" in text:
            country = "Germany"
        if "XRechnung" in text:
            format_name = "XRechnung UBL"
            specification = "XRechnung"
            country = "Germany"
        return DetectionResult(
            country=country,
            format=format_name,
            specification=specification,
            profile=profile,
            version=version,
            syntax=syntax,
            hybrid_pdf=hybrid,
            embedded_xml_detected=hybrid,
            confidence="medium",
            reasons=reasons + ["UBL root element and namespace recognized"],
            recognized_syntax=True,
            identified_specification=profile is not None,
            identified_profile=profile is not None,
            successfully_parsed=False,
        ), xml_data

    if root_name in CII_ROOTS:
        profile = "ZUGFeRD" if "ZUGFeRD" in text or "zugferd" in text.lower() else None
        profile = (
            "Factur-X" if "Factur-X" in text or "factur-x" in text.lower() else profile
        )
        country = (
            "Germany"
            if profile == "ZUGFeRD"
            else "France"
            if profile == "Factur-X"
            else None
        )
        return DetectionResult(
            country=country,
            format="UN/CEFACT CII",
            specification="EN 16931"
            if "urn:cen.eu:en16931" in text
            else profile or "UN/CEFACT CII",
            profile=profile,
            version=None,
            syntax="UN/CEFACT CII",
            hybrid_pdf=hybrid,
            embedded_xml_detected=hybrid,
            confidence="medium",
            reasons=reasons + ["CII CrossIndustryInvoice root recognized"],
            recognized_syntax=True,
            identified_specification=profile is not None,
            identified_profile=profile is not None,
            successfully_parsed=False,
        ), xml_data

    if root_name == "FatturaElettronica":
        return DetectionResult(
            country="Italy",
            format="FatturaPA",
            specification="FatturaPA",
            profile=root_name,
            version="FPR12/FPA12",
            syntax="FatturaPA",
            hybrid_pdf=hybrid,
            embedded_xml_detected=hybrid,
            confidence="high",
            reasons=reasons + ["FatturaPA root element recognized"],
            recognized_syntax=True,
            identified_specification=True,
            identified_profile=True,
            successfully_parsed=False,
        ), xml_data

    return DetectionResult(
        country=None,
        format=None,
        specification=None,
        profile=None,
        version=None,
        syntax=root_name,
        hybrid_pdf=hybrid,
        embedded_xml_detected=hybrid,
        confidence="low",
        reasons=reasons + ["XML root is not a currently supported invoice syntax"],
        recognized_syntax=False,
        identified_specification=False,
        identified_profile=False,
        successfully_parsed=False,
    ), xml_data
