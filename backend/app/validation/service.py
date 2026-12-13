import hashlib
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal

from lxml import etree
from saxonche import PySaxonProcessor

from app.detection.detector import is_xml_mime_type
from app.normalization.invoice_model import DetectionResult
from app.profiles.peppol import identify_peppol_profile
from app.validation.artifacts import (
    CII_D16B_INVOICE_XSD,
    EN16931_CII_XSLT,
    EN16931_UBL_XSLT,
    ESLOG_20_INVOICE_XSD,
    ISDOC_602_SCHEMATRON,
    ISDOC_INVOICE_602_XSD,
    ISDOC_INVOICE_DSIG_602_XSD,
    KSEF_FA3_1_0E_XSD,
    NLCIUS_CII_10314_XSLT,
    SIUBL_20314_XSLT,
    SIUBL_GACCOUNT_10214_XSLT,
    UBL_21_CREDIT_NOTE_XSD,
    UBL_21_INVOICE_XSD,
    XRECHNUNG_CII_CIUS_XSLT,
    XRECHNUNG_CII_INVOICE_XSD,
    XRECHNUNG_EN16931_CII_XSLT,
    XRECHNUNG_EN16931_UBL_XSLT,
    XRECHNUNG_UBL_CIUS_XSLT,
    XRECHNUNG_UBL_CREDIT_NOTE_XSD,
    XRECHNUNG_UBL_INVOICE_XSD,
)
from app.validation.country_rules import validate_country_specific_ubl
from app.validation.manifest import (
    ArtifactAccess,
    ArtifactManifestError,
    inspect_artifact,
    inspect_artifact_path,
    load_manifest,
    select_peppol_release,
    select_validation_release,
)
from app.validation.models import (
    OverallStatus,
    StageStatus,
    ValidationFinding,
    ValidationResult,
)

SVRL_NS = {"svrl": "http://purl.oclc.org/dsdl/svrl"}

KSEF_FA3_NAMESPACE = "http://crd.gov.pl/wzor/2025/06/25/13775/"
KSEF_STRUCTURES_NAMESPACE = (
    "http://crd.gov.pl/xml/schematy/dziedzinowe/mf/2022/01/05/eD/DefinicjeTypy/"
)
ISDOC_NAMESPACE = "http://isdoc.cz/namespace/2013"
XMLDSIG_NAMESPACE = "http://www.w3.org/2000/09/xmldsig#"
ROCIUS_ID = "urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:1.0.1"
FATTURAPA_CODE_LIST_VERSION = "1.2.3"
FATTURAPA_CODE_LISTS = {
    "TipoDocumento": {
        "TD01",
        "TD02",
        "TD03",
        "TD04",
        "TD05",
        "TD06",
        "TD16",
        "TD17",
        "TD18",
        "TD19",
        "TD20",
        "TD21",
        "TD22",
        "TD23",
        "TD24",
        "TD25",
        "TD26",
        "TD27",
        "TD28",
        "TD29",
    },
    "Natura": {
        "N1",
        "N2",
        "N2.1",
        "N2.2",
        "N3",
        "N3.1",
        "N3.2",
        "N3.3",
        "N3.4",
        "N3.5",
        "N3.6",
        "N4",
        "N5",
        "N6",
        "N6.1",
        "N6.2",
        "N6.3",
        "N6.4",
        "N6.5",
        "N6.6",
        "N6.7",
        "N6.8",
        "N6.9",
        "N7",
    },
    "ModalitaPagamento": {f"MP{number:02}" for number in range(1, 24)},
    "CondizioniPagamento": {"TP01", "TP02", "TP03"},
    "TipoRitenuta": {f"RT{number:02}" for number in range(1, 7)},
    "CausalePagamento": {
        "A",
        "B",
        "C",
        "D",
        "E",
        "G",
        "H",
        "I",
        "L",
        "M",
        "N",
        "O",
        "P",
        "Q",
        "R",
        "S",
        "T",
        "U",
        "V",
        "W",
        "X",
        "Y",
        "Z",
        "L1",
        "M1",
        "M2",
        "O1",
        "V1",
        "ZO",
    },
    "EsigibilitaIVA": {"D", "I", "S"},
    "Ritenuta": {"SI"},
    "BolloVirtuale": {"SI"},
    "Tipo": {"SC", "MG"},
}
FATTURAPA_TRANSMISSION_CODES = {"FPA12", "FPR12"}

NLCIUS_CIUS_ID = "urn:cen.eu:en16931:2017#compliant#urn:fdc:nen.nl:nlcius:v1.0"
NLCIUS_GACCOUNT_ID = NLCIUS_CIUS_ID + "#conformant#urn:fdc:nen.nl:gaccount:v1.0"


def _decimal_text(node: etree._Element | None) -> Decimal | None:
    if node is None or node.text is None:
        return None
    try:
        amount = Decimal(node.text.strip())
    except (InvalidOperation, AttributeError):
        return None
    return amount if amount.is_finite() else None


def _validate_monetary_consistency(
    root: etree._Element,
    syntax: str,
) -> tuple[StageStatus, StageStatus, list[ValidationFinding]]:
    findings: list[ValidationFinding] = []
    if syntax not in {"UBL", "UN/CEFACT CII"}:
        return "NOT_APPLICABLE", "NOT_APPLICABLE", findings

    def named_children(node: etree._Element, name: str) -> list[etree._Element]:
        return [
            child
            for child in node
            if isinstance(child.tag, str) and etree.QName(child).localname == name
        ]

    def first_child(node: etree._Element, name: str) -> etree._Element | None:
        children = named_children(node, name)
        return children[0] if children else None

    def finding(rule_id: str, message: str, node: etree._Element) -> None:
        findings.append(
            ValidationFinding(
                rule_id=rule_id,
                severity="error",
                message=message,
                location=node.getroottree().getpath(node),
                source_artifact="INVOXA cross-field consistency",
                source_artifact_version="1",
            )
        )

    checks_run = 0
    relevant_values_present = False
    if syntax == "UBL":
        line_name = (
            "CreditNoteLine"
            if etree.QName(root).localname == "CreditNote"
            else "InvoiceLine"
        )
        lines = [
            node
            for node in root
            if isinstance(node.tag, str) and etree.QName(node).localname == line_name
        ]
        monetary_total = first_child(root, "LegalMonetaryTotal")
        line_amounts = [
            _decimal_text(first_child(line, "LineExtensionAmount")) for line in lines
        ]
        line_total_node = (
            first_child(monetary_total, "LineExtensionAmount")
            if monetary_total is not None
            else None
        )
        line_total = _decimal_text(line_total_node)
        relevant_values_present = bool(lines or monetary_total)

        if lines and all(amount is not None for amount in line_amounts) and line_total is not None:
            checks_run += 1
            line_sum = sum(
                (amount for amount in line_amounts if amount is not None), Decimal("0")
            )
            if line_sum != line_total:
                finding(
                    "INVOXA-MON-001",
                    f"Invoice line amounts sum to {line_sum}, but "
                    f"LegalMonetaryTotal/LineExtensionAmount is {line_total}.",
                    line_total_node,
                )

        payable_node = (
            first_child(monetary_total, "PayableAmount")
            if monetary_total is not None
            else None
        )
        payable = _decimal_text(payable_node)
        tax_total_nodes = named_children(root, "TaxTotal")
        tax_amount_nodes = [
            amount_node
            for tax_total in tax_total_nodes
            for amount_node in named_children(tax_total, "TaxAmount")
        ]
        tax_amounts = [_decimal_text(node) for node in tax_amount_nodes]
        if (
            monetary_total is not None
            and payable is not None
            and line_total is not None
            and tax_amount_nodes
            and all(amount is not None for amount in tax_amounts)
        ):
            checks_run += 1
            allowance_node = first_child(monetary_total, "AllowanceTotalAmount")
            charge_node = first_child(monetary_total, "ChargeTotalAmount")
            prepaid_node = first_child(monetary_total, "PrepaidAmount")
            allowance = _decimal_text(allowance_node) or Decimal("0")
            charge = _decimal_text(charge_node) or Decimal("0")
            prepaid = _decimal_text(prepaid_node) or Decimal("0")
            tax_amount = sum(
                (amount for amount in tax_amounts if amount is not None), Decimal("0")
            )
            expected = line_total - allowance + charge + tax_amount - prepaid
            if abs(expected - payable) > Decimal("0.01"):
                finding(
                    "INVOXA-MON-002",
                    f"Payable amount {payable} does not reconcile to {expected} "
                    "(line total - allowances + charges + tax - prepaid).",
                    payable_node,
                )
    else:
        line_items = [
            node
            for node in root.iter()
            if isinstance(node.tag, str)
            and etree.QName(node).localname == "IncludedSupplyChainTradeLineItem"
        ]
        header_settlements = [
            node
            for node in root.iter()
            if isinstance(node.tag, str)
            and etree.QName(node).localname
            == "SpecifiedTradeSettlementHeaderMonetarySummation"
        ]
        header_summary = header_settlements[0] if len(header_settlements) == 1 else None
        line_amount_nodes = [
            amount_node
            for line in line_items
            for settlement in named_children(line, "SpecifiedLineTradeSettlement")
            for summation in named_children(
                settlement, "SpecifiedTradeSettlementLineMonetarySummation"
            )
            for amount_node in named_children(summation, "LineTotalAmount")
        ]
        line_amounts = [_decimal_text(node) for node in line_amount_nodes]
        line_total_node = (
            first_child(header_summary, "LineTotalAmount")
            if header_summary is not None
            else None
        )
        line_total = _decimal_text(line_total_node)
        relevant_values_present = bool(line_items) or header_summary is not None

        if (
            line_items
            and len(line_amount_nodes) == len(line_items)
            and all(amount is not None for amount in line_amounts)
            and line_total is not None
        ):
            checks_run += 1
            line_sum = sum(
                (amount for amount in line_amounts if amount is not None), Decimal("0")
            )
            if line_sum != line_total:
                finding(
                    "INVOXA-MON-001",
                    f"CII line amounts sum to {line_sum}, but header "
                    f"LineTotalAmount is {line_total}.",
                    line_total_node,
                )

        payable_node = (
            first_child(header_summary, "DuePayableAmount")
            if header_summary is not None
            else None
        )
        payable = _decimal_text(payable_node)
        if header_summary is not None and payable is not None:
            line_total = _decimal_text(first_child(header_summary, "LineTotalAmount"))
            tax_amount = _decimal_text(
                first_child(header_summary, "TaxTotalAmount")
            )
            if line_total is not None and tax_amount is not None:
                checks_run += 1
                allowance = _decimal_text(
                    first_child(header_summary, "AllowanceTotalAmount")
                ) or Decimal("0")
                charge = _decimal_text(
                    first_child(header_summary, "ChargeTotalAmount")
                ) or Decimal("0")
                prepaid = _decimal_text(
                    first_child(header_summary, "TotalPrepaidAmount")
                ) or Decimal("0")
                expected = line_total - allowance + charge + tax_amount - prepaid
                if abs(expected - payable) > Decimal("0.01"):
                    finding(
                        "INVOXA-MON-002",
                        f"DuePayableAmount {payable} does not reconcile to {expected} "
                        "(header line total - allowances + charges + tax - prepaid).",
                        payable_node,
                    )

    if findings:
        cross_status: StageStatus = "FAILED"
    elif checks_run == 2:
        cross_status = "PASSED"
    elif relevant_values_present:
        cross_status = "NOT_RUN"
    else:
        cross_status = "NOT_APPLICABLE"
    return cross_status, cross_status, findings


def _validate_hybrid_consistency(
    data: bytes,
    detection: DetectionResult,
) -> tuple[StageStatus, list[ValidationFinding]]:
    if not detection.pdf_received or not detection.embedded_xml_detected:
        return "NOT_APPLICABLE", []

    def finding(rule_id: str, message: str, location: str) -> ValidationFinding:
        return ValidationFinding(
            rule_id=rule_id,
            severity="error",
            message=message,
            location=location,
            source_artifact="INVOXA hybrid consistency",
            source_artifact_version="1",
        )

    if not detection.embedded_xml_extracted:
        if any(
            reason == "Malformed embedded XML attachment."
            or "Multiple ambiguous Factur-X/ZUGFeRD" in reason
            for reason in detection.reasons
        ):
            return "FAILED", [
                finding(
                    "INVOXA-HYBRID-001",
                    "The PDF contains malformed or ambiguous embedded invoice XML.",
                    "PDF /EmbeddedFiles",
                )
            ]
        return "UNSUPPORTED", []

    if detection.specification != "Factur-X/ZUGFeRD":
        return "UNSUPPORTED", []

    findings: list[ValidationFinding] = []
    if detection.embedded_xml_checksum is None or hashlib.sha256(data).hexdigest() != (
        detection.embedded_xml_checksum
    ):
        findings.append(
            finding(
                "INVOXA-HYBRID-003",
                "The extracted XML checksum is missing or does not match the "
                "validation payload.",
                "PDF /EmbeddedFiles",
            )
        )
    if detection.embedded_xml_relationship != "/Alternative":
        findings.append(
            finding(
                "INVOXA-HYBRID-001",
                "The embedded invoice XML must be listed in the PDF /AF array "
                "with /AFRelationship /Alternative.",
                "PDF /AF",
            )
        )
    if not is_xml_mime_type(detection.embedded_xml_mime_type):
        findings.append(
            finding(
                "INVOXA-HYBRID-002",
                "The embedded invoice XML must have an XML MIME type.",
                "PDF /EmbeddedFiles",
            )
        )
    return ("FAILED", findings) if findings else ("PASSED", [])


def _manifest_integrity_status() -> tuple[
    StageStatus,
    dict[str, str],
    dict[str, str],
    dict[str, str],
    str | None,
]:
    try:
        manifest = load_manifest()
    except ArtifactManifestError as exc:
        return "EXECUTION_ERROR", {}, {}, {}, str(exc)
    states: dict[str, str] = {}
    reasons: dict[str, str] = {}
    checksums: dict[str, str] = {}
    for artifact in manifest["artifacts"]:
        access = inspect_artifact(artifact["id"])
        states[artifact["id"]] = access.state
        if access.reason:
            reasons[artifact["id"]] = access.reason
        if access.available and access.sha256:
            checksums[artifact["id"]] = access.sha256
    return "PASSED", states, reasons, checksums, None


def _artifact_failure_status(access: ArtifactAccess) -> StageStatus:
    if access.state in {
        "BLOCKED_LICENSE_REVIEW",
        "BLOCKED_MISSING_PROVENANCE",
        "UNSUPPORTED_VERSION",
        "DISABLED",
    }:
        return "UNSUPPORTED"
    return "EXECUTION_ERROR"


def _artifact_failure_finding(
    access: ArtifactAccess,
    name: str,
    version: str,
    stage: str,
) -> ValidationFinding:
    return ValidationFinding(
        rule_id=None,
        severity="error",
        message=f"{stage} validation blocked ({access.state}): {access.reason}",
        location=None,
        source_artifact=name,
        source_artifact_version=version,
    )


def _combine_stage_statuses(*statuses: StageStatus) -> StageStatus:
    for status in ("EXECUTION_ERROR", "FAILED", "UNSUPPORTED", "PASSED", "NOT_RUN"):
        if status in statuses:
            return status
    return "NOT_APPLICABLE"


XRECHNUNG_CIUS_ID = (
    "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
)
XRECHNUNG_EXTENSION_ID = (
    XRECHNUNG_CIUS_ID + "#conformant#urn:xeinkauf.de:kosit:extension:xrechnung_3.0"
)
XRECHNUNG_CVD_ID = (
    XRECHNUNG_CIUS_ID + "#compliant#urn:xeinkauf.de:kosit:xrechnung:cvd_0.9"
)


def secure_xml_root(data: bytes) -> etree._Element:
    parser = etree.XMLParser(
        resolve_entities=False,
        no_network=True,
        load_dtd=False,
        huge_tree=False,
        recover=False,
    )
    return etree.fromstring(data, parser)


FATTURAPA_OFFICIAL_XSD_SHA256 = "152944F6EEF9F5D69EF6E955EE173B32142B00A8C1C5222FC97DFAB5910E8A8C"


def _validate_fatturapa_xsd(
    root: etree._Element,
    profile: str | None,
) -> tuple[StageStatus, list[ValidationFinding]]:
    profile_key = profile or ""
    environment_name = (
        "INVOXA_FATTURAPA_FPA12_XSD"
        if profile_key == "FPA12"
        else "INVOXA_FATTURAPA_FPR12_XSD"
        if profile_key == "FPR12"
        else "INVOXA_FATTURAPA_XSD_PATH"
    )
    path_value = os.environ.get(environment_name) or os.environ.get(
        "INVOXA_FATTURAPA_XSD_PATH"
    )
    if not path_value:
        return "UNSUPPORTED", []

    path = Path(path_value)
    if not path.is_file():
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"Configured FatturaPA XSD is missing: {path}",
                location=None,
                source_artifact="Agenzia delle Entrate FatturaPA XSD",
                source_artifact_version="1.2.3",
            )
        ]
    actual_checksum = hashlib.sha256(path.read_bytes()).hexdigest().upper()
    if actual_checksum != FATTURAPA_OFFICIAL_XSD_SHA256:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message="Configured FatturaPA XSD SHA-256 does not match the pinned official download.",
                location=None,
                source_artifact="Agenzia delle Entrate FatturaPA XSD",
                source_artifact_version="1.2.3",
            )
        ]
    try:
        parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            huge_tree=False,
            recover=False,
        )
        schema = etree.XMLSchema(etree.parse(str(path), parser))
        if schema.validate(root):
            return "PASSED", []
        findings = [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=error.message,
                location=error.path or None,
                source_artifact="Agenzia delle Entrate FatturaPA XSD",
                source_artifact_version="1.2.3",
            )
            for error in schema.error_log
        ]
        return "FAILED", findings
    except (etree.XMLSchemaParseError, etree.XMLSyntaxError, OSError) as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"FatturaPA XSD execution error: {type(exc).__name__}",
                location=None,
                source_artifact="Agenzia delle Entrate FatturaPA XSD",
                source_artifact_version="1.2.3",
            )
        ]


def _validate_fatturapa_code_lists(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    findings: list[ValidationFinding] = []
    checked = 0

    def report(code: str, value: str, path: str) -> None:
        findings.append(
            ValidationFinding(
                rule_id=f"FATTURAPA-CODE-{code}",
                severity="error",
                message=f"Unrecognized FatturaPA {code} code: {value!r}.",
                location=path,
                source_artifact="Agenzia delle Entrate FatturaPA XSD",
                source_artifact_version=FATTURAPA_CODE_LIST_VERSION,
            )
        )

    profile = root.get("versione")
    if profile is not None:
        checked += 1
        if profile not in FATTURAPA_TRANSMISSION_CODES:
            report("versione", profile, "/FatturaElettronica/@versione")

    for node in root.iter():
        if not isinstance(node.tag, str):
            continue
        name = etree.QName(node).localname
        value = node.text
        parent_name = (
            etree.QName(node.getparent()).localname
            if node.getparent() is not None and isinstance(node.getparent().tag, str)
            else None
        )
        if name == "Tipo" and parent_name != "ScontoMaggiorazione":
            continue
        if value is not None and name in FATTURAPA_CODE_LISTS:
            checked += 1
            if value not in FATTURAPA_CODE_LISTS[name]:
                report(name, value, node.getroottree().getpath(node))
        elif name == "FormatoTrasmissione" and value is not None:
            checked += 1
            if value not in FATTURAPA_TRANSMISSION_CODES:
                report(name, value, node.getroottree().getpath(node))

    status: StageStatus = "FAILED" if findings else "PASSED" if checked else "NOT_RUN"
    return status, findings


def _direct_text(parent: etree._Element | None, name: str) -> str | None:
    if parent is None:
        return None
    for node in parent:
        if isinstance(node.tag, str) and etree.QName(node).localname == name:
            if node.text and node.text.strip():
                return node.text.strip()
    return None


def _peppol_eligible(root: etree._Element, detection: DetectionResult) -> bool:
    return identify_peppol_profile(root, detection.syntax) is not None


def _nlcius_profile(
    root: etree._Element,
    detection: DetectionResult,
) -> tuple[str | None, str | None, str | None]:
    if detection.syntax == "UBL":
        customization = _direct_text(root, "CustomizationID")
        if customization == NLCIUS_GACCOUNT_ID:
            return "gaccount", etree.QName(root).localname, customization
        if customization and customization.startswith(NLCIUS_CIUS_ID):
            return "si-ubl", etree.QName(root).localname, customization
        return None, etree.QName(root).localname, None
    if detection.syntax == "UN/CEFACT CII":
        context = next(
            (
                node
                for node in root
                if isinstance(node.tag, str)
                and etree.QName(node).localname == "ExchangedDocumentContext"
            ),
            None,
        )
        guideline = (
            next(
                (
                    node
                    for node in context
                    if isinstance(node.tag, str)
                    and etree.QName(node).localname
                    == "GuidelineSpecifiedDocumentContextParameter"
                ),
                None,
            )
            if context is not None
            else None
        )
        guideline_id = _direct_text(guideline, "ID")
        if guideline_id == NLCIUS_GACCOUNT_ID:
            return "gaccount-cii", "CII", guideline_id
        if guideline_id == NLCIUS_CIUS_ID:
            return "nlcius-cii", "CII", guideline_id
    return None, None, None


def _xrechnung_profile(
    root: etree._Element,
    detection: DetectionResult,
) -> tuple[str | None, str | None]:
    if detection.syntax == "UBL":
        customization = _direct_text(root, "CustomizationID")
        if customization == XRECHNUNG_EXTENSION_ID:
            return "extension", etree.QName(root).localname
        if customization == XRECHNUNG_CVD_ID:
            return "cvd", etree.QName(root).localname
        if customization == XRECHNUNG_CIUS_ID:
            return "cius", etree.QName(root).localname
        return None, etree.QName(root).localname

    if detection.syntax == "UN/CEFACT CII":
        context = next(
            (
                node
                for node in root
                if isinstance(node.tag, str)
                and etree.QName(node).localname == "ExchangedDocumentContext"
            ),
            None,
        )
        guideline = (
            next(
                (
                    node
                    for node in context
                    if isinstance(node.tag, str)
                    and etree.QName(node).localname
                    == "GuidelineSpecifiedDocumentContextParameter"
                ),
                None,
            )
            if context is not None
            else None
        )
        guideline_id = _direct_text(guideline, "ID")
        if guideline_id == XRECHNUNG_EXTENSION_ID:
            return "extension", detection.profile_resolution.document_type
        if guideline_id == XRECHNUNG_CVD_ID:
            return "cvd", detection.profile_resolution.document_type
        if guideline_id == XRECHNUNG_CIUS_ID:
            return "cius", detection.profile_resolution.document_type
    return None, None


class _KsefSchemaResolver(etree.Resolver):
    def resolve(self, url, pubid, context):
        if url == (KSEF_STRUCTURES_NAMESPACE + "StrukturyDanych_v10-0E.xsd"):
            path = (
                KSEF_FA3_1_0E_XSD.path.parent.parent
                / "bazowe"
                / "StrukturyDanych_v10-0E.xsd"
            )
            return self.resolve_filename(str(path), context)
        return None


def _ksef_enum_values(type_name: str) -> set[str]:
    values: set[str] = set()
    for path in (
        KSEF_FA3_1_0E_XSD.path,
        KSEF_FA3_1_0E_XSD.path.parent.parent / "bazowe" / "KodyKrajow_v10-0E.xsd",
        KSEF_FA3_1_0E_XSD.path.parent.parent
        / "bazowe"
        / "ElementarneTypyDanych_v10-0E.xsd",
    ):
        if not path.exists():
            continue
        try:
            document = etree.parse(str(path))
        except (OSError, etree.XMLSyntaxError):
            continue
        ns = {"xs": "http://www.w3.org/2001/XMLSchema"}
        for node in document.xpath(".//xs:simpleType", namespaces=ns):
            if node.get("name") != type_name:
                continue
            values.update(
                enumeration.get("value")
                for enumeration in node.xpath(".//xs:enumeration", namespaces=ns)
                if enumeration.get("value") is not None
            )
    return values


def _validate_ksef_xsd(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    access = inspect_artifact(
        "ksef-fa3-1-0e-main",
        expected_version=KSEF_FA3_1_0E_XSD.version,
        expected_path=KSEF_FA3_1_0E_XSD.path,
        expected_sha256=KSEF_FA3_1_0E_XSD.sha256,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(
                access,
                KSEF_FA3_1_0E_XSD.name,
                KSEF_FA3_1_0E_XSD.version,
                "KSeF FA(3) XSD",
            )
        ]
    if not KSEF_FA3_1_0E_XSD.path.exists():
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message="Pinned KSeF FA(3) 1-0E XSD is missing.",
                location=None,
                source_artifact=KSEF_FA3_1_0E_XSD.name,
                source_artifact_version=KSEF_FA3_1_0E_XSD.version,
            )
        ]
    try:
        parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            huge_tree=False,
            recover=False,
        )
        parser.resolvers.add(_KsefSchemaResolver())
        schema_doc = etree.parse(str(KSEF_FA3_1_0E_XSD.path), parser)
        schema = etree.XMLSchema(schema_doc)
        if schema.validate(root):
            return "PASSED", []
        findings = [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=error.message,
                location=error.path or None,
                source_artifact=KSEF_FA3_1_0E_XSD.name,
                source_artifact_version=KSEF_FA3_1_0E_XSD.version,
            )
            for error in schema.error_log
        ]
        return "FAILED", findings
    except (etree.XMLSchemaParseError, etree.XMLSyntaxError, OSError) as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"KSeF FA(3) XSD execution error: {type(exc).__name__}",
                location=None,
                source_artifact=KSEF_FA3_1_0E_XSD.name,
                source_artifact_version=KSEF_FA3_1_0E_XSD.version,
            )
        ]


def _validate_eslog_xsd(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    access = inspect_artifact("eslog-2.0-invoice-xsd")
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(
                access,
                ESLOG_20_INVOICE_XSD.name,
                ESLOG_20_INVOICE_XSD.version,
                "XSD",
            )
        ]

    try:
        parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            huge_tree=False,
            recover=False,
        )
        schema_doc = etree.parse(str(ESLOG_20_INVOICE_XSD.path), parser)
        schema = etree.XMLSchema(schema_doc)
    except (OSError, etree.XMLSchemaParseError) as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id="ESLOG-XSD-LOAD",
                severity="error",
                message=f"e-SLOG 2.0 XSD could not be loaded: {exc}.",
                source_artifact=ESLOG_20_INVOICE_XSD.name,
                source_artifact_version=ESLOG_20_INVOICE_XSD.version,
            )
        ]

    if schema.validate(root):
        return "PASSED", []
    return "FAILED", [
        ValidationFinding(
            rule_id="ESLOG-XSD",
            severity="error",
            message=error.message,
            location=error.path,
            source_artifact=ESLOG_20_INVOICE_XSD.name,
            source_artifact_version=ESLOG_20_INVOICE_XSD.version,
        )
        for error in schema.error_log
    ]


def _validate_eslog_business_rules(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    findings: list[ValidationFinding] = []
    invoic = next(
        (
            node
            for node in root
            if isinstance(node.tag, str) and etree.QName(node).localname == "M_INVOIC"
        ),
        None,
    )

    def report(rule_id: str, message: str, node: etree._Element | None) -> None:
        findings.append(
            ValidationFinding(
                rule_id=rule_id,
                severity="error",
                message=message,
                location=(
                    node.getroottree().getpath(node)
                    if node is not None
                    else "/Invoice/M_INVOIC"
                ),
                source_artifact="e-SLOG 2.0 Electronic Invoice documentation",
                source_artifact_version="August 2020",
            )
        )

    if invoic is None:
        report("ESLOG-BR-M_INVOIC", "M_INVOIC is required.", root)
        return "FAILED", findings

    def direct(parent: etree._Element | None, name: str) -> etree._Element | None:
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

    def text(parent: etree._Element | None, name: str) -> str | None:
        node = direct(parent, name)
        if node is None or node.text is None or not node.text.strip():
            return None
        return node.text.strip()

    unh = direct(invoic, "S_UNH")
    message_identifier = direct(unh, "C_S009")
    message_type = text(message_identifier, "D_0065")
    if message_type != "INVOIC":
        report(
            "ESLOG-BR-INVOIC",
            "S_UNH/C_S009/D_0065 must identify INVOIC.",
            message_identifier,
        )
    if text(message_identifier, "D_0052") != "D":
        report(
            "ESLOG-BR-MESSAGE-VERSION",
            "The e-SLOG 2.0 message version indicator must be D.",
            message_identifier,
        )
    if text(message_identifier, "D_0054") != "01B":
        report(
            "ESLOG-BR-MESSAGE-RELEASE",
            "The e-SLOG 2.0 release indicator must be 01B.",
            message_identifier,
        )
    if text(message_identifier, "D_0051") != "UN":
        report(
            "ESLOG-BR-MESSAGE-AGENCY",
            "The e-SLOG 2.0 controlling agency must be UN.",
            message_identifier,
        )

    bgm = direct(invoic, "S_BGM")
    document_code = text(direct(bgm, "C_C002"), "D_1001")
    if document_code not in {"380", "381"}:
        report(
            "ESLOG-BR-DOCUMENT-TYPE",
            "D_1001 must be 380 (Invoice) or 381 (CreditNote).",
            direct(direct(bgm, "C_C002"), "D_1001"),
        )

    issue_dates = []
    for dtm in (
        node
        for node in invoic
        if isinstance(node.tag, str) and etree.QName(node).localname == "S_DTM"
    ):
        if text(direct(dtm, "C_C507"), "D_2005") == "137":
            issue_dates.append(dtm)
    if not issue_dates:
        report(
            "ESLOG-BR-ISSUE-DATE",
            "An issue date qualifier 137 is required.",
            invoic,
        )

    party_roles = {
        text(direct(group, "S_NAD"), "D_3035")
        for group in invoic
        if isinstance(group.tag, str) and etree.QName(group).localname == "G_SG2"
    }
    for required_role in ("SE", "BY"):
        if required_role not in party_roles:
            report(
                "ESLOG-BR-PARTY",
                f"An e-SLOG party with role {required_role} is required.",
                invoic,
            )

    return ("FAILED" if findings else "PASSED"), findings


def _validate_eslog_code_lists(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    findings: list[ValidationFinding] = []
    checked = 0
    vat_categories = {"S", "Z", "E", "AE", "K", "G", "O", "L", "M"}

    def report(rule_id: str, message: str, node: etree._Element) -> None:
        findings.append(
            ValidationFinding(
                rule_id=rule_id,
                severity="error",
                message=message,
                location=node.getroottree().getpath(node),
                source_artifact="e-SLOG 2.0 code lists",
                source_artifact_version="August 2020",
            )
        )

    for node in root.iter():
        if not isinstance(node.tag, str) or node.text is None:
            continue
        name = etree.QName(node).localname
        value = node.text.strip()
        if name == "D_1001":
            checked += 1
            if value not in {"380", "381"}:
                report(
                    "ESLOG-CODE-DOCUMENT-TYPE",
                    f"Unrecognized e-SLOG document type code: {value!r}.",
                    node,
                )
        elif name == "D_5305":
            checked += 1
            if value not in vat_categories:
                report(
                    "ESLOG-CODE-VAT-CATEGORY",
                    f"Unrecognized e-SLOG VAT category code: {value!r}.",
                    node,
                )

    return (
        "FAILED" if findings else "PASSED" if checked else "NOT_RUN",
        findings,
    )


def _validate_ksef_code_lists(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    field_types = {
        "KodWaluty": "TKodWaluty",
        "KodKraju": "TKodKraju",
        "KodUE": "TKodyKrajowUE",
        "FormaPlatnosci": "TFormaPlatnosci",
        "RodzajFaktury": "TRodzajFaktury",
        "TypKorekty": "TTypKorekty",
        "GTU": "TGTU",
        "RodzajTransportu": "TRodzajTransportu",
        "Rola": "TRolaPodmiotu3",
        "RolaPU": "TRolaPodmiotuUpowaznionego",
        "StatusInfoPodatnika": "TStatusInfoPodatnika",
        "P_12": "TStawkaPodatku",
    }
    enum_cache = {
        type_name: _ksef_enum_values(type_name)
        for type_name in set(field_types.values())
    }
    if not any(enum_cache.values()):
        return "UNSUPPORTED", [
            ValidationFinding(
                rule_id="KSEF-CODELIST-ARTIFACT",
                severity="error",
                message="Official FA(3) code-list data is unavailable in the runtime artifact set.",
                location=None,
                source_artifact=KSEF_FA3_1_0E_XSD.name,
                source_artifact_version=KSEF_FA3_1_0E_XSD.version,
            )
        ]
    findings: list[ValidationFinding] = []
    checked = 0
    for node in root.iter():
        if not isinstance(node.tag, str):
            continue
        name = etree.QName(node).localname
        type_name = field_types.get(name)
        if type_name is None:
            continue
        value = node.text.strip() if node.text and node.text.strip() else None
        allowed = enum_cache.get(type_name, set())
        if value is not None and allowed:
            checked += 1
            if value not in allowed:
                findings.append(
                    ValidationFinding(
                        rule_id=f"KSEF-CODE-{type_name}",
                        severity="error",
                        message=f"Value '{value}' is not in the official FA(3) {type_name} code list.",
                        location=root.getroottree().getpath(node),
                        source_artifact=KSEF_FA3_1_0E_XSD.name,
                        source_artifact_version=KSEF_FA3_1_0E_XSD.version,
                    )
                )
    if checked == 0:
        return "NOT_RUN", findings
    return ("FAILED" if findings else "PASSED"), findings


def _validate_ksef_business_rules(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    fa = next(
        (
            node
            for node in root.iter()
            if isinstance(node.tag, str) and etree.QName(node).localname == "Fa"
        ),
        None,
    )
    if fa is None:
        return "NOT_APPLICABLE", []
    document_type = _direct_text(fa, "RodzajFaktury")
    findings: list[ValidationFinding] = []
    if document_type in {"KOR", "KOR_ZAL", "KOR_ROZ"}:
        correction_type = _direct_text(fa, "TypKorekty")
        corrected = [
            node
            for node in fa
            if isinstance(node.tag, str)
            and etree.QName(node).localname == "DaneFaKorygowanej"
        ]
        if correction_type not in {"1", "2", "3"}:
            findings.append(
                ValidationFinding(
                    rule_id="KSEF-BR-CORRECTION-TYPE",
                    severity="error",
                    message="A correction invoice requires TypKorekty with value 1, 2 or 3.",
                    location=fa.getroottree().getpath(fa),
                    source_artifact=KSEF_FA3_1_0E_XSD.name,
                    source_artifact_version=KSEF_FA3_1_0E_XSD.version,
                )
            )
        if not corrected:
            findings.append(
                ValidationFinding(
                    rule_id="KSEF-BR-CORRECTED-INVOICE",
                    severity="error",
                    message="A correction invoice requires at least one DaneFaKorygowanej reference.",
                    location=fa.getroottree().getpath(fa),
                    source_artifact=KSEF_FA3_1_0E_XSD.name,
                    source_artifact_version=KSEF_FA3_1_0E_XSD.version,
                )
            )
        for correction in corrected:
            identifier = _direct_text(correction, "NrFaKorygowanej")
            ksef_identifier = _direct_text(correction, "NrKSeFFaKorygowanej")
            if not identifier and not ksef_identifier:
                findings.append(
                    ValidationFinding(
                        rule_id="KSEF-BR-CORRECTED-INVOICE-ID",
                        severity="error",
                        message="DaneFaKorygowanej requires NrFaKorygowanej or NrKSeFFaKorygowanej.",
                        location=correction.getroottree().getpath(correction),
                        source_artifact=KSEF_FA3_1_0E_XSD.name,
                        source_artifact_version=KSEF_FA3_1_0E_XSD.version,
                    )
                )
    return ("FAILED" if findings else "PASSED"), findings


def _isdoc_signature_present(root: etree._Element) -> bool:
    return bool(root.xpath(".//ds:Signature", namespaces={"ds": XMLDSIG_NAMESPACE}))


def _validate_isdoc_schematron(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    artifact = ISDOC_602_SCHEMATRON
    access = inspect_artifact(
        "isdoc-6.0.2-schematron",
        expected_version=artifact.version,
        expected_path=artifact.path,
        expected_sha256=artifact.sha256,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(
                access, artifact.name, artifact.version, "ISDOC Schematron"
            )
        ]

    def local_text(parent: etree._Element | None, name: str) -> str | None:
        if parent is None:
            return None
        node = next(
            (
                child
                for child in parent
                if isinstance(child.tag, str) and etree.QName(child).localname == name
            ),
            None,
        )
        return node.text.strip() if node is not None and node.text else None

    def elements(name: str) -> list[etree._Element]:
        return [
            node
            for node in root.iter()
            if isinstance(node.tag, str) and etree.QName(node).localname == name
        ]

    def finding(rule_id: str, message: str, node: etree._Element) -> ValidationFinding:
        return ValidationFinding(
            rule_id=rule_id,
            severity="error",
            message=message,
            location=node.getroottree().getpath(node),
            source_artifact=artifact.name,
            source_artifact_version=artifact.version,
        )

    findings: list[ValidationFinding] = []
    document_type = local_text(root, "DocumentType")
    if document_type in {"2", "3", "6"}:
        reference_containers = [
            node
            for node in root.iter()
            if isinstance(node.tag, str)
            and etree.QName(node).localname == "OriginalDocumentReferences"
        ]
        references_exist = any(
            len(container) > 0
            for container in reference_containers
        )
        if not references_exist:
            findings.append(
                finding(
                    "ISDOC-SCH-ORIGINAL-DOCUMENT",
                    "Document types 2, 3 and 6 require OriginalDocumentReferences.",
                    root,
                )
            )

    foreign_currency = local_text(root, "ForeignCurrencyCode")
    local_currency = local_text(root, "LocalCurrencyCode")
    amount_names = (
        "LineExtensionAmount",
        "LineExtensionAmountTaxInclusive",
        "DepositAmount",
        "TaxableDepositAmount",
        "TaxInclusiveDepositAmount",
        "TaxAmount",
        "TaxableAmount",
        "TaxInclusiveAmount",
        "AlreadyClaimedTaxableAmount",
        "AlreadyClaimedTaxAmount",
        "AlreadyClaimedTaxInclusiveAmount",
        "DifferenceTaxableAmount",
        "DifferenceTaxAmount",
        "DifferenceTaxInclusiveAmount",
        "TaxExclusiveAmount",
        "AlreadyClaimedTaxExclusiveAmount",
        "DifferenceTaxExclusiveAmount",
        "PayableRoundingAmount",
        "PaidDepositsAmount",
        "PayableAmount",
    )
    if foreign_currency:
        if local_currency and foreign_currency == local_currency:
            findings.append(
                finding(
                    "ISDOC-SCH-CURRENCY-DISTINCT",
                    "ForeignCurrencyCode must differ from LocalCurrencyCode.",
                    root,
                )
            )
        for amount_name in amount_names:
            for amount in elements(amount_name):
                currency_amount_name = f"{amount_name}Curr"
                has_currency_amount = any(
                    isinstance(sibling.tag, str)
                    and etree.QName(sibling).localname == currency_amount_name
                    for sibling in amount.itersiblings(preceding=True)
                ) or any(
                    isinstance(sibling.tag, str)
                    and etree.QName(sibling).localname == currency_amount_name
                    for sibling in amount.itersiblings(preceding=False)
                )
                if not has_currency_amount:
                    parent = amount.getparent()
                    if parent is not None:
                        has_currency_amount = any(
                            isinstance(sibling.tag, str)
                            and etree.QName(sibling).localname == currency_amount_name
                            for sibling in parent
                        )
                if not has_currency_amount:
                    findings.append(
                        finding(
                            "ISDOC-SCH-FOREIGN-CURRENCY-AMOUNT",
                            f"{amount_name} requires the corresponding "
                            f"{currency_amount_name} amount.",
                            amount,
                        )
                    )
    else:
        curr_rate = local_text(root, "CurrRate")
        ref_curr_rate = local_text(root, "RefCurrRate")
        if curr_rate not in {None, "1"}:
            findings.append(
                finding(
                    "ISDOC-SCH-LOCAL-CURRENCY-RATE",
                    "CurrRate must be 1 when no ForeignCurrencyCode is present.",
                    root,
                )
            )
        if ref_curr_rate not in {None, "1"}:
            findings.append(
                finding(
                    "ISDOC-SCH-LOCAL-CURRENCY-REF-RATE",
                    "RefCurrRate must be 1 when no ForeignCurrencyCode is present.",
                    root,
                )
            )
        for amount in root.iter():
            if (
                isinstance(amount.tag, str)
                and etree.QName(amount).localname.endswith("Curr")
            ):
                findings.append(
                    finding(
                        "ISDOC-SCH-LOCAL-CURRENCY-AMOUNT",
                        "Foreign-currency amounts must not be present for a "
                        "domestic-currency document.",
                        amount,
                    )
                )

    vat_applicable = local_text(root, "VATApplicable")
    if vat_applicable == "false":
        for line in elements("InvoiceLine"):
            line_vat = [
                node
                for node in line.iter()
                if isinstance(node.tag, str)
                and etree.QName(node).localname == "VATApplicable"
            ]
            if any(node.text and node.text.strip() == "true" for node in line_vat):
                findings.append(
                    finding(
                        "ISDOC-SCH-NONTAX-INVOICE-LINES",
                        "A non-tax invoice must not contain VAT-bearing invoice lines.",
                        line,
                    )
                )

    secondary = elements("SecondarySellersItemIdentification")
    for node in secondary:
        parent = node.getparent()
        if parent is None or not any(
            isinstance(sibling.tag, str)
            and etree.QName(sibling).localname == "SellersItemIdentification"
            for sibling in parent
        ):
            findings.append(
                finding(
                    "ISDOC-SCH-SECONDARY-SELLER-ID",
                    "SecondarySellersItemIdentification requires "
                    "SellersItemIdentification.",
                    node,
                )
            )

    tertiary = elements("TertiarySellersItemIdentification")
    for node in tertiary:
        parent = node.getparent()
        if parent is None:
            continue
        names = {
            etree.QName(sibling).localname
            for sibling in parent
            if isinstance(sibling.tag, str)
        }
        if "SellersItemIdentification" not in names or "SecondarySellersItemIdentification" not in names:
            findings.append(
                finding(
                    "ISDOC-SCH-TERTIARY-SELLER-ID",
                    "TertiarySellersItemIdentification requires both seller "
                    "item identification elements.",
                    node,
                )
            )

    return ("FAILED" if findings else "PASSED"), findings


def _validate_isdoc_xsd(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    signed = _isdoc_signature_present(root)
    artifact = ISDOC_INVOICE_DSIG_602_XSD if signed else ISDOC_INVOICE_602_XSD
    artifact_id = (
        "isdoc-invoice-dsig-6.0.2-xsd" if signed else "isdoc-invoice-6.0.2-xsd"
    )
    access = inspect_artifact(
        artifact_id,
        expected_version=artifact.version,
        expected_path=artifact.path,
        expected_sha256=artifact.sha256,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(
                access, artifact.name, artifact.version, "ISDOC XSD"
            )
        ]
    try:
        parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            huge_tree=False,
            recover=False,
        )
        schema_doc = etree.parse(str(artifact.path), parser)
        schema = etree.XMLSchema(schema_doc)
        if schema.validate(root):
            return "PASSED", []
        findings = [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=error.message,
                location=error.path or None,
                source_artifact=artifact.name,
                source_artifact_version=artifact.version,
            )
            for error in schema.error_log
        ]
        return "FAILED", findings
    except (etree.XMLSchemaParseError, etree.XMLSyntaxError, OSError) as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"ISDOC XSD execution error: {type(exc).__name__}",
                location=None,
                source_artifact=artifact.name,
                source_artifact_version=artifact.version,
            )
        ]


def _validate_ubl_xsd(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    root_name = etree.QName(root).localname
    xsd_path = (
        UBL_21_INVOICE_XSD
        if root_name == "Invoice"
        else UBL_21_CREDIT_NOTE_XSD
        if root_name == "CreditNote"
        else None
    )
    if xsd_path is None:
        return "NOT_APPLICABLE", []
    artifact_id = (
        "ubl21-invoice-xsd" if root_name == "Invoice" else "ubl21-credit-note-xsd"
    )
    access = inspect_artifact(
        artifact_id,
        expected_version="2.1",
        expected_path=xsd_path,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(access, "OASIS UBL 2.1", "2.1", "UBL 2.1 XSD")
        ]

    try:
        parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            huge_tree=False,
            recover=False,
        )
        schema_doc = etree.parse(str(xsd_path), parser)
        schema = etree.XMLSchema(schema_doc)
        if schema.validate(root):
            return "PASSED", []
        findings = []
        for error in schema.error_log:
            findings.append(
                ValidationFinding(
                    rule_id=None,
                    severity="error",
                    message=error.message,
                    location=error.path or None,
                    source_artifact="OASIS UBL 2.1",
                    source_artifact_version="2.1",
                )
            )
        return "FAILED", findings
    except (etree.XMLSchemaParseError, etree.XMLSyntaxError, OSError) as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"UBL XSD execution error: {type(exc).__name__}",
                location=None,
                source_artifact="OASIS UBL 2.1",
                source_artifact_version="2.1",
            )
        ]


def _validate_cii_xsd(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    access = inspect_artifact(
        "cii-d16b-xsd",
        expected_version="D16B",
        expected_path=CII_D16B_INVOICE_XSD,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(
                access, "UN/CEFACT CII D16B", "D16B", "CII D16B XSD"
            )
        ]
    try:
        parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            huge_tree=False,
            recover=False,
        )
        schema_doc = etree.parse(str(CII_D16B_INVOICE_XSD), parser)
        schema = etree.XMLSchema(schema_doc)
        if schema.validate(root):
            return "PASSED", []
        findings = [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=error.message,
                location=error.path or None,
                source_artifact="UN/CEFACT CII D16B",
                source_artifact_version="D16B",
            )
            for error in schema.error_log
        ]
        return "FAILED", findings
    except (etree.XMLSchemaParseError, etree.XMLSyntaxError, OSError) as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"CII D16B XSD execution error: {type(exc).__name__}",
                location=None,
                source_artifact="UN/CEFACT CII D16B",
                source_artifact_version="D16B",
            )
        ]


def _validate_xrechnung_xsd(
    root: etree._Element,
    syntax: str,
) -> tuple[StageStatus, list[ValidationFinding]]:
    root_name = etree.QName(root).localname
    if syntax == "UBL":
        xsd_path = (
            XRECHNUNG_UBL_INVOICE_XSD
            if root_name == "Invoice"
            else XRECHNUNG_UBL_CREDIT_NOTE_XSD
            if root_name == "CreditNote"
            else None
        )
        source_artifact = "KoSIT XRechnung 3.0.2 UBL 2.1 XSD"
    else:
        xsd_path = XRECHNUNG_CII_INVOICE_XSD
        source_artifact = "KoSIT XRechnung 3.0.2 CII D16B XSD"

    if xsd_path is None:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message="Pinned XRechnung 3.0.2 XSD package is missing.",
                location=None,
                source_artifact=source_artifact,
                source_artifact_version="3.0.2",
            )
        ]
    artifact_id = (
        "xrechnung-ubl-invoice-xsd"
        if syntax == "UBL" and root_name == "Invoice"
        else "xrechnung-ubl-credit-note-xsd"
        if syntax == "UBL"
        else "xrechnung-cii-d16b-xsd"
    )
    access = inspect_artifact(
        artifact_id,
        expected_version="3.0.2",
        expected_path=xsd_path,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(access, source_artifact, "3.0.2", "XRechnung XSD")
        ]

    try:
        parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            load_dtd=False,
            huge_tree=False,
            recover=False,
        )
        schema_doc = etree.parse(str(xsd_path), parser)
        schema = etree.XMLSchema(schema_doc)
        if schema.validate(root):
            return "PASSED", []
        findings = [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=error.message,
                location=error.path or None,
                source_artifact=source_artifact,
                source_artifact_version="3.0.2",
            )
            for error in schema.error_log
        ]
        return "FAILED", findings
    except (etree.XMLSchemaParseError, etree.XMLSyntaxError, OSError) as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"XRechnung 3.0.2 XSD execution error: {type(exc).__name__}",
                location=None,
                source_artifact=source_artifact,
                source_artifact_version="3.0.2",
            )
        ]


def _run_xslt(
    root: etree._Element,
    artifact_path: Path,
    artifact_name: str,
    artifact_version: str,
    stage_name: str = "EN 16931",
    severity_overrides: dict[str, Literal["error", "warning", "info"]] | None = None,
) -> tuple[StageStatus, list[ValidationFinding]]:
    artifact_sha256 = next(
        (
            artifact.sha256
            for artifact in (
                EN16931_UBL_XSLT,
                EN16931_CII_XSLT,
                XRECHNUNG_EN16931_UBL_XSLT,
                XRECHNUNG_EN16931_CII_XSLT,
                XRECHNUNG_UBL_CIUS_XSLT,
                XRECHNUNG_CII_CIUS_XSLT,
                SIUBL_20314_XSLT,
                SIUBL_GACCOUNT_10214_XSLT,
                NLCIUS_CII_10314_XSLT,
            )
            if artifact.path == artifact_path
        ),
        None,
    )
    access = inspect_artifact_path(
        artifact_path,
        expected_version=artifact_version,
        expected_sha256=artifact_sha256,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(
                access, artifact_name, artifact_version, stage_name
            )
        ]
    try:
        xml_bytes = etree.tostring(root, encoding="utf-8", xml_declaration=False)
        processor = PySaxonProcessor()
        builder = processor.new_document_builder()
        document = builder.parse_xml(xml_text=xml_bytes.decode("utf-8"))
        xslt = processor.new_xslt30_processor()
        executable = xslt.compile_stylesheet(stylesheet_file=str(artifact_path))
        svrl_text = executable.transform_to_string(xdm_node=document)
        if not svrl_text:
            raise RuntimeError("EN 16931 XSLT returned no SVRL output.")
        svrl = etree.fromstring(
            svrl_text.encode("utf-8"),
            parser=etree.XMLParser(
                resolve_entities=False,
                no_network=True,
                load_dtd=False,
                recover=False,
            ),
        )
        return _parse_svrl(
            svrl,
            artifact_name,
            artifact_version,
            severity_overrides,
        )
    except Exception as exc:
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"{stage_name} rule execution error: {type(exc).__name__}",
                location=None,
                source_artifact=artifact_name,
                source_artifact_version=artifact_version,
            )
        ]


def _run_xrechnung_schematrons(
    root: etree._Element,
    syntax: str,
    profile: str = "cius",
) -> tuple[
    StageStatus,
    list[ValidationFinding],
    StageStatus,
    list[ValidationFinding],
    dict[str, str],
]:
    if syntax == "UBL":
        cen_artifact = XRECHNUNG_EN16931_UBL_XSLT
        xrechnung_artifact = XRECHNUNG_UBL_CIUS_XSLT
    else:
        cen_artifact = XRECHNUNG_EN16931_CII_XSLT
        xrechnung_artifact = XRECHNUNG_CII_CIUS_XSLT

    if syntax == "UBL" and profile == "extension":
        xrechnung_overrides: dict[
            str,
            Literal["error", "warning", "info"],
        ] = {
            "BR-CL-10": "info",
            "BR-CL-11": "info",
            "BR-CL-21": "info",
            "BR-CL-23": "warning",
            "BR-CL-24": "info",
            "BR-CL-25": "info",
            "BR-CL-26": "info",
            "BR-CO-16": "info",
            "UBL-CR-470": "info",
            "UBL-CR-646": "info",
        }
    elif syntax == "UBL":
        xrechnung_overrides = {
            "BR-CL-21": "warning",
            "BR-CL-23": "warning",
            "UBL-CR-646": "error",
        }
    else:
        xrechnung_overrides = {
            "BR-CL-21": "warning",
            "BR-CL-23": "warning",
            "CII-SR-452": "error",
            "CII-SR-453": "error",
            "CII-SR-454": "error",
            "CII-SR-465": "error",
            "CII-SR-466": "error",
            "CII-SR-475": "info",
            "CII-SR-476": "info",
        }

    cen_status, cen_findings = _run_xslt(
        root,
        cen_artifact.path,
        cen_artifact.name,
        cen_artifact.version,
        "XRechnung 3.0.2 CEN 16931",
    )
    xrechnung_status, xrechnung_findings = _run_xslt(
        root,
        xrechnung_artifact.path,
        xrechnung_artifact.name,
        xrechnung_artifact.version,
        "XRechnung 3.0.2",
        xrechnung_overrides,
    )
    executed = {}
    if cen_status in {"PASSED", "FAILED"}:
        executed[
            "xrechnung-ubl-en16931-1.3.16"
            if syntax == "UBL"
            else "xrechnung-cii-en16931-1.3.16"
        ] = cen_artifact.version
    if xrechnung_status in {"PASSED", "FAILED"}:
        executed[
            "xrechnung-3.0.2-ubl" if syntax == "UBL" else "xrechnung-3.0.2-cii"
        ] = xrechnung_artifact.version
    return (
        cen_status,
        cen_findings,
        xrechnung_status,
        xrechnung_findings,
        executed,
    )


@dataclass(frozen=True)
class _XRechnungStages:
    xsd_status: StageStatus
    en16931_status: StageStatus
    profile_rules_status: StageStatus
    profile_status: StageStatus
    findings: list[ValidationFinding]
    executed_artifacts: dict[str, str]


def _run_xrechnung_profile_stages(
    root: etree._Element,
    syntax: str,
    profile: str,
    document_type: str,
) -> _XRechnungStages:
    if document_type not in {"Invoice", "CreditNote"}:
        return _XRechnungStages(
            xsd_status="UNSUPPORTED",
            en16931_status="UNSUPPORTED",
            profile_rules_status="UNSUPPORTED",
            profile_status="UNSUPPORTED",
            findings=[],
            executed_artifacts={},
        )

    (
        en16931_status,
        en16931_findings,
        profile_rules_status,
        profile_findings,
        executed_artifacts,
    ) = _run_xrechnung_schematrons(root, syntax, profile)
    xsd_status, xsd_findings = _validate_xrechnung_xsd(root, syntax)
    if xsd_status in {"PASSED", "FAILED"}:
        if syntax == "UBL":
            artifact_id = (
                "xrechnung-ubl-invoice-xsd"
                if document_type == "Invoice"
                else "xrechnung-ubl-credit-note-xsd"
            )
        else:
            artifact_id = "xrechnung-cii-d16b-xsd"
        executed_artifacts[artifact_id] = "3.0.2"

    findings = xsd_findings + en16931_findings + profile_findings
    profile_status = _combine_stage_statuses(
        xsd_status,
        en16931_status,
        profile_rules_status,
    )
    return _XRechnungStages(
        xsd_status=xsd_status,
        en16931_status=en16931_status,
        profile_rules_status=profile_rules_status,
        profile_status=profile_status,
        findings=findings,
        executed_artifacts=executed_artifacts,
    )


def _parse_svrl(
    svrl: etree._Element,
    artifact_name: str,
    artifact_version: str,
    severity_overrides: dict[str, Literal["error", "warning", "info"]] | None = None,
) -> tuple[StageStatus, list[ValidationFinding]]:
    errors: list[ValidationFinding] = []
    warnings: list[ValidationFinding] = []
    informational: list[ValidationFinding] = []

    for failure in svrl.xpath(".//svrl:failed-assert", namespaces=SVRL_NS):
        rule_id = failure.get("id") or failure.get("test")
        location = failure.get("location")
        message_nodes = failure.xpath("./svrl:text", namespaces=SVRL_NS)
        message = (
            " ".join(
                "".join(node.itertext()).strip()
                for node in message_nodes
                if "".join(node.itertext()).strip()
            )
            or "Official EN 16931 rule failed."
        )
        role = (failure.get("role") or "").lower()
        flag = (failure.get("flag") or "").lower()
        severity: Literal["error", "warning", "info"] = (
            severity_overrides.get(rule_id)
            if severity_overrides and rule_id in severity_overrides
            else "warning"
            if "warning" in role or "warning" in flag
            else "error"
        )
        if severity == "warning":
            warnings.append(
                ValidationFinding(
                    rule_id=rule_id,
                    severity=severity,
                    message=message,
                    location=location,
                    source_artifact=artifact_name,
                    source_artifact_version=artifact_version,
                )
            )
        elif severity == "error":
            errors.append(
                ValidationFinding(
                    rule_id=rule_id,
                    severity=severity,
                    message=message,
                    location=location,
                    source_artifact=artifact_name,
                    source_artifact_version=artifact_version,
                )
            )
        else:
            informational.append(
                ValidationFinding(
                    rule_id=rule_id,
                    severity="info",
                    message=message,
                    location=location,
                    source_artifact=artifact_name,
                    source_artifact_version=artifact_version,
                )
            )

    for report in svrl.xpath(".//svrl:successful-report", namespaces=SVRL_NS):
        rule_id = report.get("id") or report.get("test")
        message_nodes = report.xpath("./svrl:text", namespaces=SVRL_NS)
        message = (
            " ".join(
                "".join(node.itertext()).strip()
                for node in message_nodes
                if "".join(node.itertext()).strip()
            )
            or "Official EN 16931 informational result."
        )
        informational.append(
            ValidationFinding(
                rule_id=rule_id,
                severity="info",
                message=message,
                location=report.get("location"),
                source_artifact=artifact_name,
                source_artifact_version=artifact_version,
            )
        )

    return (
        "FAILED" if errors else "PASSED",
        errors + warnings + informational,
    )


def validate_invoice(
    data: bytes,
    detection: DetectionResult,
) -> ValidationResult:
    timestamp = datetime.now(timezone.utc)
    hybrid_consistency_status, hybrid_findings = _validate_hybrid_consistency(
        data,
        detection,
    )
    (
        manifest_status,
        artifact_states,
        artifact_block_reasons,
        artifact_checksums,
        manifest_error,
    ) = _manifest_integrity_status()
    executed_artifacts: dict[str, str] = {}
    if manifest_status == "EXECUTION_ERROR":
        finding = ValidationFinding(
            rule_id=None,
            severity="error",
            message=f"Validation artifact manifest could not be loaded: {manifest_error}",
            location=None,
            source_artifact="INVOXA validation artifact manifest",
            source_artifact_version="1.1",
        )
        return ValidationResult(
            overall_status="EXECUTION_ERROR",
            syntax_status="NOT_RUN",
            xsd_status="EXECUTION_ERROR",
            en16931_status="EXECUTION_ERROR",
            code_list_status="EXECUTION_ERROR",
            profile_status="EXECUTION_ERROR",
            artifact_states=artifact_states,
            artifact_block_reasons=artifact_block_reasons,
            artifact_checksums=artifact_checksums,
            validation_timestamp=timestamp,
            errors=[*hybrid_findings, finding],
            manifest_status=manifest_status,
            hybrid_consistency_status=hybrid_consistency_status,
        )
    selected_profile = None
    if (
        detection.syntax in {"UBL", "UN/CEFACT CII"}
        and detection.specification == "XRechnung"
        and detection.profile == XRECHNUNG_CIUS_ID
    ):
        selected_profile = "XRECHNUNG_CIUS"
    elif detection.specification == "EN 16931":
        selected_profile = "EN16931"
    detection_document_type = detection.profile_resolution.document_type
    document_type = (
        detection_document_type
        if detection_document_type in {"Invoice", "CreditNote"}
        else "Invoice"
    )
    selected_release = select_validation_release(
        detection.syntax,
        selected_profile,
        document_type,
    )
    artifact_versions = {
        "en16931-ubl": EN16931_UBL_XSLT.version,
        "en16931-cii": EN16931_CII_XSLT.version,
        "cii-d16b-xsd": "D16B",
        "ubl21": "2.1",
        "xrechnung": "3.0.2",
        "xrechnung-kosit-config": "2026-08-31",
        "xrechnung-cen-schematron": "1.3.16",
        "xrechnung-schematron": "2.6.0",
        "facturx-current-release": "Factur-X 1.10.0 / ZUGFeRD 2.6",
        "facturx-document-release": "UNDETERMINED_FROM_GUIDELINE_ID",
        "facturx-cii-release": "D25A-1 (current release; not enforced)",
        "facturx-status": "IDENTIFICATION_ONLY_BLOCKED_LICENSE_REVIEW",
        "fatturapa-xsd": "1.2.3",
        "fatturapa-code-lists": FATTURAPA_CODE_LIST_VERSION,
        "ebinterface-6.1-xsd": "UNSUPPORTED",
        "validation-manifest-status": manifest_status,
        "selected-validation-release": (
            selected_release["id"] if selected_release is not None else "none"
        ),
        "nlcius-si-ubl": "2.0.3.14",
        "nlcius-g-account": "1.0.2.14",
        "nlcius-cii": "1.0.3.14",
        "ksef-fa3": "1-0E",
        "isdoc": "6.0.2",
        "eslog": "2.0",
        "rocius": "1.0.1",
        "rocius-status": "IDENTIFICATION_ONLY",
    }
    findings_errors: list[ValidationFinding] = []
    findings_warnings: list[ValidationFinding] = []
    findings_info: list[ValidationFinding] = []
    findings_errors.extend(hybrid_findings)

    syntax_status: StageStatus = "PASSED"
    xsd_status: StageStatus = "NOT_RUN"
    en_status: StageStatus = "NOT_RUN"
    code_status: StageStatus = "NOT_RUN"
    profile_status: StageStatus = "NOT_APPLICABLE"
    peppol_status: StageStatus = "NOT_RUN"
    peppol_profile: str | None = None
    peppol_validation_status: StageStatus = "NOT_RUN"
    peppol_release: str | None = None
    peppol_artifact_version: str | None = None
    peppol_code_list_status: StageStatus = "NOT_APPLICABLE"
    peppol_document_type: str | None = None
    peppol_block_reason: str | None = None
    country_specific_status: StageStatus = "NOT_APPLICABLE"
    country_specific_country: str | None = None
    country_specific_scope: str | None = None
    xrechnung_status: StageStatus = "NOT_RUN"
    xrechnung_xsd_status: StageStatus = "NOT_RUN"
    xrechnung_en16931_status: StageStatus = "NOT_RUN"
    xrechnung_cius_status: StageStatus = "NOT_RUN"
    xrechnung_extension_status: StageStatus = "NOT_RUN"
    xrechnung_cvd_status: StageStatus = "NOT_RUN"
    xrechnung_block_reason: str | None = None
    facturx_status: StageStatus = "NOT_RUN"
    facturx_profile: str | None = None
    facturx_validation_status: StageStatus = "NOT_RUN"
    facturx_block_reason: str | None = None
    zugferd_status: StageStatus = "NOT_RUN"
    pdfa3_status: StageStatus = detection.pdfa3_status
    fatturapa_status: StageStatus = "NOT_RUN"
    fatturapa_profile: str | None = None
    fatturapa_xsd_status: StageStatus = "NOT_RUN"
    fatturapa_business_rule_status: StageStatus = "NOT_RUN"
    fatturapa_code_list_status: StageStatus = "NOT_RUN"
    fatturapa_block_reason: str | None = None
    ebinterface_status: StageStatus = "NOT_RUN"
    ebinterface_version: str | None = None
    isdoc_status: StageStatus = "NOT_RUN"
    isdoc_version: str | None = None
    isdoc_document_type: str | None = None
    isdoc_schematron_status: StageStatus = "NOT_RUN"
    isdoc_signature_status: StageStatus = "NOT_RUN"
    isdoc_signature_present: bool | None = None
    isdoc_block_reason: str | None = None
    eslog_status: StageStatus = "NOT_RUN"
    eslog_version: str | None = None
    eslog_xsd_status: StageStatus = "NOT_RUN"
    eslog_business_rule_status: StageStatus = "NOT_RUN"
    eslog_code_list_status: StageStatus = "NOT_RUN"
    eslog_signature_status: StageStatus = "NOT_RUN"
    eslog_block_reason: str | None = None
    rocius_status: StageStatus = "NOT_RUN"
    rocius_version: str | None = None
    rocius_document_type: str | None = None
    rocius_block_reason: str | None = None
    facturae_status: StageStatus = "NOT_RUN"
    facturae_version: str | None = None
    facturae_validation_status: StageStatus = "NOT_RUN"
    facturae_xsd_status: StageStatus = "NOT_RUN"
    facturae_business_rule_status: StageStatus = "NOT_RUN"
    facturae_code_list_status: StageStatus = "NOT_RUN"
    facturae_signature_status: StageStatus = "NOT_RUN"
    facturae_signature_present: bool | None = None
    facturae_block_reason: str | None = None
    ksef_status: StageStatus = "NOT_RUN"
    ksef_version: str | None = None
    ksef_schema_status: StageStatus = "NOT_RUN"
    ksef_business_rule_status: StageStatus = "NOT_RUN"
    ksef_code_list_status: StageStatus = "NOT_RUN"
    ksef_block_reason: str | None = None
    cross_field_status: StageStatus = "NOT_RUN"
    monetary_consistency_status: StageStatus = "NOT_RUN"
    si_ubl_status: StageStatus = "NOT_RUN"
    si_ubl_version: str | None = None
    nlcius_status: StageStatus = "NOT_RUN"
    nlcius_version: str | None = None
    nlcius_document_type: str | None = None
    g_account_status: StageStatus = "NOT_RUN"

    try:
        root = secure_xml_root(data)
    except etree.XMLSyntaxError as exc:
        finding = ValidationFinding(
            rule_id=None,
            severity="error",
            message=f"Malformed XML: {exc.msg[:160]}",
            location=None,
            source_artifact="INVOXA secure XML parser",
            source_artifact_version="1",
        )
        return ValidationResult(
            overall_status="FAILED",
            syntax_status="FAILED",
            xsd_status="NOT_RUN",
            en16931_status="NOT_RUN",
            code_list_status="NOT_RUN",
            profile_status=profile_status,
            detected_syntax=detection.syntax,
            detected_profile=detection.profile,
            artifact_versions=artifact_versions,
            validation_timestamp=timestamp,
            errors=[*hybrid_findings, finding],
            warnings=[],
            informational=[],
            peppol_status="NOT_RUN",
            peppol_profile=None,
            peppol_validation_status="NOT_RUN",
            peppol_release=None,
            peppol_document_type=None,
            peppol_block_reason=None,
            xrechnung_status="NOT_RUN",
            xrechnung_extension_status="NOT_RUN",
            xrechnung_cvd_status="NOT_RUN",
            facturx_status="NOT_RUN",
            facturx_profile=None,
            facturx_validation_status="NOT_RUN",
            facturx_block_reason=None,
            hybrid_consistency_status=hybrid_consistency_status,
            zugferd_status="NOT_RUN",
            pdfa3_status="NOT_RUN",
            fatturapa_status="NOT_RUN",
            fatturapa_profile=None,
            ebinterface_status="NOT_RUN",
            ebinterface_version=None,
            isdoc_status="NOT_RUN",
            isdoc_version=None,
            isdoc_document_type=None,
            isdoc_schematron_status="NOT_RUN",
            isdoc_signature_status="NOT_RUN",
            isdoc_signature_present=None,
            isdoc_block_reason=None,
            eslog_status="NOT_RUN",
            eslog_version=None,
            eslog_xsd_status="NOT_RUN",
            eslog_signature_status="NOT_RUN",
            eslog_block_reason=None,
            facturae_status="NOT_RUN",
            facturae_version=None,
            facturae_validation_status="NOT_RUN",
            facturae_xsd_status="NOT_RUN",
            facturae_business_rule_status="NOT_RUN",
            facturae_code_list_status="NOT_RUN",
            facturae_signature_status="NOT_RUN",
            facturae_signature_present=None,
            facturae_block_reason=None,
            ksef_status="NOT_RUN",
            ksef_version=None,
            ksef_schema_status="NOT_RUN",
            ksef_business_rule_status="NOT_RUN",
            ksef_code_list_status="NOT_RUN",
            ksef_block_reason=None,
            validation_engine="SaxonCHE 13.1.1",
            manifest_status=manifest_status,
            executed_artifacts=executed_artifacts,
            artifact_states=artifact_states,
            artifact_block_reasons=artifact_block_reasons,
            artifact_checksums=artifact_checksums,
            si_ubl_status="NOT_RUN",
            si_ubl_version=None,
            nlcius_status="NOT_RUN",
            nlcius_version=None,
            nlcius_document_type=None,
            g_account_status="NOT_RUN",
        )

    if detection.syntax in {"UBL", "UN/CEFACT CII"}:
        cross_field_status, monetary_consistency_status, monetary_findings = (
            _validate_monetary_consistency(root, detection.syntax)
        )
        findings_errors.extend(
            finding for finding in monetary_findings if finding.severity == "error"
        )
        findings_warnings.extend(
            finding for finding in monetary_findings if finding.severity == "warning"
        )

    if detection.syntax == "FatturaPA":
        code_status, fatturapa_code_findings = _validate_fatturapa_code_lists(root)
        fatturapa_code_list_status = code_status
        fatturapa_business_rule_status = "UNSUPPORTED"
        fatturapa_xsd_status, fatturapa_xsd_findings = _validate_fatturapa_xsd(
            root,
            detection.profile,
        )
        fatturapa_block_reason = (
            "The official FatturaPA 1.2.3 XSD (technical-spec release 1.4) is "
            "published, but its redistribution terms are not stated on the "
            "Agenzia delle Entrate source page. It is not bundled; a lawful local "
            "acquisition path may be configured for execution. The 1.2.3 XSD code "
            "enumerations are checked separately; "
            "complete FatturaPA/SdI business-rule validation is not implemented. "
            "This result does not indicate SdI acceptance."
        )
        if fatturapa_xsd_status in {"PASSED", "FAILED"}:
            executed_artifacts["fatturapa-1.2.3-xsd"] = "1.2.3"
        findings_errors.extend(fatturapa_code_findings)
        findings_errors.extend(fatturapa_xsd_findings)

    peppol_eligible = _peppol_eligible(root, detection)
    peppol_identification = identify_peppol_profile(root, detection.syntax)
    xrechnung_profile, xrechnung_document_type = _xrechnung_profile(root, detection)
    nlcius_profile, nlcius_document_type, nlcius_profile_id = _nlcius_profile(
        root,
        detection,
    )
    facturx_identified = detection.specification == "Factur-X/ZUGFeRD"
    en16931_validation_applicable = detection.specification in {
        "EN 16931",
        "Peppol BIS Billing",
        "XRechnung",
        "XRechnung Extension",
        "XRechnung CVD",
        "SI-UBL 2.0 / NLCIUS",
        "NLCIUS-CII",
    }
    if detection.syntax == "FatturaPA":
        fatturapa_status = "UNSUPPORTED"
        fatturapa_profile = detection.profile
        profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
    elif detection.syntax == "ebInterface XML" and detection.version == "6.1":
        ebinterface_status = "UNSUPPORTED"
        ebinterface_version = detection.version
        profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
    elif facturx_identified:
        facturx_profile = detection.profile_resolution.identifiers.get("profile_family")
        facturx_status = "UNSUPPORTED"
        facturx_validation_status = "UNSUPPORTED"
        facturx_block_reason = (
            "Profile-specific validation is blocked: the official Factur-X 1.10 / "
            "ZUGFeRD 2.6 package uses CII D25A-1, but its terms do not establish "
            "redistribution clearance. The guideline ID does not determine the "
            "document release; generic CII parsing is not profile validation."
        )
        zugferd_status = (
            "UNSUPPORTED"
            if detection.profile and "zugferd.de" in detection.profile
            else "NOT_APPLICABLE"
        )
        profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
    elif xrechnung_profile == "cius":
        peppol_status = "NOT_APPLICABLE"
        xrechnung_status = "NOT_RUN"
        profile_status = "NOT_RUN"
    elif xrechnung_profile == "extension":
        peppol_status = "NOT_APPLICABLE"
        xrechnung_status = "NOT_APPLICABLE"
        xrechnung_extension_status = "NOT_RUN"
        profile_status = "NOT_RUN"
    elif xrechnung_profile == "cvd":
        peppol_status = "NOT_APPLICABLE"
        xrechnung_status = "NOT_APPLICABLE"
        xrechnung_extension_status = "NOT_APPLICABLE"
        xrechnung_cvd_status = "UNSUPPORTED"
        profile_status = "UNSUPPORTED"
    elif peppol_eligible:
        profile_status = "UNSUPPORTED"
    else:
        profile_status = "NOT_APPLICABLE"
        peppol_status = "NOT_APPLICABLE"
        peppol_profile = None
        peppol_validation_status = "NOT_APPLICABLE"

    country_validation = validate_country_specific_ubl(root, detection.syntax)
    country_specific_status = country_validation.status
    country_specific_country = country_validation.country
    country_specific_scope = country_validation.scope
    findings_errors.extend(country_validation.findings)

    if peppol_eligible and peppol_identification is not None:
        peppol_release_selection = select_peppol_release(timestamp.date())
        peppol_status = "UNSUPPORTED"
        peppol_profile = peppol_identification.profile_id
        peppol_validation_status = "UNSUPPORTED"
        peppol_code_list_status = "UNSUPPORTED"
        peppol_document_type = peppol_identification.document_type
        if peppol_release_selection is None:
            peppol_block_reason = (
                "No applicable Peppol BIS Billing validation release is registered "
                "for the validation date."
            )
        else:
            peppol_release = peppol_release_selection["specification_release"]
            peppol_artifact_version = peppol_release_selection["artifact_version"]
            peppol_block_reason = peppol_release_selection["block_reason"]

    if detection.syntax == "UBL":
        xrechnung_stage_active = xrechnung_profile in {
            "cius",
            "extension",
            "cvd",
        }
        xsd_status, xsd_findings = _validate_ubl_xsd(root)
        if xsd_status in {"PASSED", "FAILED"}:
            executed_artifacts[
                "ubl21-invoice-xsd"
                if etree.QName(root).localname == "Invoice"
                else "ubl21-credit-note-xsd"
            ] = "2.1"
        findings_errors.extend(
            finding for finding in xsd_findings if finding.severity == "error"
        )
        findings_warnings.extend(
            finding for finding in xsd_findings if finding.severity == "warning"
        )
        if en16931_validation_applicable and not xrechnung_stage_active:
            en_status, en_findings = _run_xslt(
                root,
                EN16931_UBL_XSLT.path,
                EN16931_UBL_XSLT.name,
                EN16931_UBL_XSLT.version,
            )
            code_status = en_status
            if en_status in {"PASSED", "FAILED"}:
                executed_artifacts["en16931-ubl-1.3.17"] = EN16931_UBL_XSLT.version
        else:
            en_status = "NOT_RUN" if xrechnung_stage_active else "NOT_APPLICABLE"
            code_status = en_status
            en_findings = []
        if detection.country == "Romania" and detection.profile == ROCIUS_ID:
            rocius_status = "UNSUPPORTED"
            rocius_version = "1.0.1"
            rocius_document_type = document_type
            rocius_block_reason = (
                "RO_CIUS 1.0.1 has been identified, but the official redistributable "
                "national Schematron, Romanian code lists and CII national artifacts "
                "have not been pinned or license-cleared."
            )
            findings_info.append(
                ValidationFinding(
                    rule_id="RO-CIUS-IDENTIFICATION",
                    severity="info",
                    message="RO_CIUS 1.0.1 UBL identification is supported; national rule validation is blocked.",
                    location=None,
                    source_artifact="ANAF / RO_CIUS",
                    source_artifact_version="1.0.1",
                )
            )
            profile_status = rocius_status
        if nlcius_profile in {"si-ubl", "gaccount"}:
            if nlcius_document_type in {"Invoice", "CreditNote"}:
                si_ubl_status, si_ubl_findings = _run_xslt(
                    root,
                    SIUBL_20314_XSLT.path,
                    SIUBL_20314_XSLT.name,
                    SIUBL_20314_XSLT.version,
                    "SI-UBL 2.0",
                )
                if si_ubl_status in {"PASSED", "FAILED"}:
                    executed_artifacts["nlcius-si-ubl-2.0.3.14"] = (
                        SIUBL_20314_XSLT.version
                    )
                for finding in si_ubl_findings:
                    if finding.severity == "error":
                        findings_errors.append(finding)
                    elif finding.severity == "warning":
                        findings_warnings.append(finding)
                    else:
                        findings_info.append(finding)
            else:
                si_ubl_status = "UNSUPPORTED"
            if nlcius_profile == "gaccount":
                g_account_status, g_account_findings = _run_xslt(
                    root,
                    SIUBL_GACCOUNT_10214_XSLT.path,
                    SIUBL_GACCOUNT_10214_XSLT.name,
                    SIUBL_GACCOUNT_10214_XSLT.version,
                    "SI-UBL G-account",
                )
                if g_account_status in {"PASSED", "FAILED"}:
                    executed_artifacts["nlcius-g-account-1.0.2.14"] = (
                        SIUBL_GACCOUNT_10214_XSLT.version
                    )
                for finding in g_account_findings:
                    if finding.severity == "error":
                        findings_errors.append(finding)
                    elif finding.severity == "warning":
                        findings_warnings.append(finding)
                    else:
                        findings_info.append(finding)
            else:
                g_account_status = "NOT_APPLICABLE"
            si_ubl_version = SIUBL_20314_XSLT.version
            profile_status = (
                si_ubl_status
                if g_account_status in {"NOT_APPLICABLE", "PASSED", "FAILED"}
                else g_account_status
            )
        if peppol_eligible:
            peppol_status = "UNSUPPORTED"
        if xrechnung_stage_active:
            stages = _run_xrechnung_profile_stages(
                root,
                "UBL",
                xrechnung_profile or "cius",
                xrechnung_document_type or "",
            )
            xrechnung_xsd_status = stages.xsd_status
            xrechnung_en16931_status = stages.en16931_status
            en_status = stages.en16931_status
            code_status = stages.en16931_status
            executed_artifacts.update(stages.executed_artifacts)
            for finding in stages.findings:
                if finding.severity == "error":
                    findings_errors.append(finding)
                elif finding.severity == "warning":
                    findings_warnings.append(finding)
                else:
                    findings_info.append(finding)
            if xrechnung_profile == "cius":
                xrechnung_cius_status = stages.profile_rules_status
                xrechnung_status = stages.profile_status
            elif xrechnung_profile == "extension":
                xrechnung_extension_status = stages.profile_rules_status
            else:
                xrechnung_cvd_status = stages.profile_rules_status
            if xrechnung_document_type not in {"Invoice", "CreditNote"}:
                xrechnung_block_reason = (
                    "This XRechnung profile has no verified validation combination "
                    f"for document type {xrechnung_document_type or 'unknown'}."
                )
            elif "UNSUPPORTED" in {
                stages.xsd_status,
                stages.en16931_status,
                stages.profile_rules_status,
            }:
                xrechnung_block_reason = (
                    "One or more XRechnung validation stages are blocked; see the "
                    "stage statuses and artifact_block_reasons for the exact artifact."
                )
            elif "EXECUTION_ERROR" in {
                stages.xsd_status,
                stages.en16931_status,
                stages.profile_rules_status,
            }:
                xrechnung_block_reason = (
                    "One or more XRechnung validation stages failed to execute; "
                    "see the corresponding findings."
                )
            profile_status = stages.profile_status
        if peppol_eligible:
            profile_status = peppol_status
    elif detection.syntax == "UN/CEFACT CII":
        xrechnung_stage_active = xrechnung_profile in {
            "cius",
            "extension",
            "cvd",
        }
        if facturx_identified:
            xsd_status = "UNSUPPORTED"
            en_status = "UNSUPPORTED"
            code_status = "UNSUPPORTED"
            en_findings = []
        else:
            xsd_status, xsd_findings = _validate_cii_xsd(root)
            if xsd_status in {"PASSED", "FAILED"}:
                executed_artifacts["cii-d16b-xsd"] = "D16B"
            findings_errors.extend(
                finding for finding in xsd_findings if finding.severity == "error"
            )
            if en16931_validation_applicable and not xrechnung_stage_active:
                en_status, en_findings = _run_xslt(
                    root,
                    EN16931_CII_XSLT.path,
                    EN16931_CII_XSLT.name,
                    EN16931_CII_XSLT.version,
                )
                code_status = en_status
                if en_status in {"PASSED", "FAILED"}:
                    executed_artifacts["en16931-cii-1.3.17"] = EN16931_CII_XSLT.version
            else:
                en_status = "NOT_RUN" if xrechnung_stage_active else "NOT_APPLICABLE"
                code_status = en_status
                en_findings = []
            if nlcius_profile == "nlcius-cii" and nlcius_document_type == "CII":
                nlcius_status, nlcius_findings = _run_xslt(
                    root,
                    NLCIUS_CII_10314_XSLT.path,
                    NLCIUS_CII_10314_XSLT.name,
                    NLCIUS_CII_10314_XSLT.version,
                    "NLCIUS-CII",
                )
                if nlcius_status in {"PASSED", "FAILED"}:
                    executed_artifacts["nlcius-cii-1.0.3.14"] = (
                        NLCIUS_CII_10314_XSLT.version
                    )
                nlcius_version = NLCIUS_CII_10314_XSLT.version
                nlcius_document_type = "CrossIndustryInvoice"
                for finding in nlcius_findings:
                    if finding.severity == "error":
                        findings_errors.append(finding)
                    elif finding.severity == "warning":
                        findings_warnings.append(finding)
                    else:
                        findings_info.append(finding)
                profile_status = nlcius_status
            elif nlcius_profile == "gaccount-cii":
                nlcius_status = "UNSUPPORTED"
                g_account_status = "UNSUPPORTED"
                nlcius_document_type = "CrossIndustryInvoice"
                profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
        peppol_validation_status = "NOT_APPLICABLE"
        if xrechnung_stage_active:
            stages = _run_xrechnung_profile_stages(
                root,
                "CII",
                xrechnung_profile or "cius",
                xrechnung_document_type or "",
            )
            xrechnung_xsd_status = stages.xsd_status
            xrechnung_en16931_status = stages.en16931_status
            en_status = stages.en16931_status
            code_status = stages.en16931_status
            executed_artifacts.update(stages.executed_artifacts)
            for finding in stages.findings:
                if finding.severity == "error":
                    findings_errors.append(finding)
                elif finding.severity == "warning":
                    findings_warnings.append(finding)
                else:
                    findings_info.append(finding)
            if xrechnung_profile == "cius":
                xrechnung_cius_status = stages.profile_rules_status
                xrechnung_status = stages.profile_status
            elif xrechnung_profile == "extension":
                xrechnung_extension_status = stages.profile_rules_status
            else:
                xrechnung_cvd_status = stages.profile_rules_status
            if xrechnung_document_type not in {"Invoice", "CreditNote"}:
                xrechnung_block_reason = (
                    "This XRechnung profile has no verified validation combination "
                    f"for document type {xrechnung_document_type or 'unknown'}."
                )
            elif "UNSUPPORTED" in {
                stages.xsd_status,
                stages.en16931_status,
                stages.profile_rules_status,
            }:
                xrechnung_block_reason = (
                    "One or more XRechnung validation stages are blocked; see the "
                    "stage statuses and artifact_block_reasons for the exact artifact."
                )
            elif "EXECUTION_ERROR" in {
                stages.xsd_status,
                stages.en16931_status,
                stages.profile_rules_status,
            }:
                xrechnung_block_reason = (
                    "One or more XRechnung validation stages failed to execute; "
                    "see the corresponding findings."
                )
            profile_status = stages.profile_status
        else:
            profile_status = "NOT_APPLICABLE"
        if facturx_identified:
            profile_status = facturx_status
    elif detection.syntax == "e-SLOG":
        eslog_version = "2.0"
        eslog_xsd_status, eslog_xsd_findings = _validate_eslog_xsd(root)
        eslog_business_rule_status, eslog_business_findings = (
            _validate_eslog_business_rules(root)
        )
        eslog_code_list_status, eslog_code_findings = _validate_eslog_code_lists(root)
        eslog_signature_status = "NOT_RUN"
        eslog_status = _combine_stage_statuses(
            eslog_xsd_status,
            eslog_business_rule_status,
            eslog_code_list_status,
        )
        eslog_block_reason = (
            "The official e-SLOG package publishes no Schematron; semantic "
            "business checks are implemented separately. Cryptographic signature "
            "verification is not implemented."
        )
        xsd_status = eslog_xsd_status
        en_status = "NOT_APPLICABLE"
        code_status = eslog_code_list_status
        en_findings = []
        profile_status = eslog_status
        peppol_status = "NOT_APPLICABLE"
        for finding in (
            eslog_xsd_findings + eslog_business_findings + eslog_code_findings
        ):
            if finding.severity == "error":
                findings_errors.append(finding)
            elif finding.severity == "warning":
                findings_warnings.append(finding)
            else:
                findings_info.append(finding)
    elif detection.syntax == "ISDOC":
        isdoc_status = "NOT_RUN"
        isdoc_version = detection.version
        document_type = _direct_text(root, "DocumentType")
        isdoc_document_type = {
            "1": "Invoice",
            "2": "CreditNote",
            "3": "DebitNote",
            "4": "ProformaInvoice",
            "5": "AdvanceInvoice",
            "6": "AdvanceInvoiceCreditNote",
            "7": "SimplifiedTaxDocument",
        }.get(document_type or "", "Unsupported")
        isdoc_signature_present = _isdoc_signature_present(root)
        isdoc_signature_status = "UNSUPPORTED"
        isdoc_block_reason = (
            "ISDOC signature structure may be XSD-validated, but cryptographic "
            "signature verification is not implemented. A direct implementation "
            "of the official selected 6.0.2 Schematron rules is executed; the "
            "remaining source rules are not claimed as executed."
        )
        xsd_status, isdoc_xsd_findings = _validate_isdoc_xsd(root)
        if xsd_status in {"PASSED", "FAILED"}:
            executed_artifacts[
                "isdoc-invoice-dsig-6.0.2-xsd"
                if isdoc_signature_present
                else "isdoc-invoice-6.0.2-xsd"
            ] = "6.0.2"
        findings_errors.extend(
            finding for finding in isdoc_xsd_findings if finding.severity == "error"
        )
        isdoc_schematron_status, isdoc_schematron_findings = (
            _validate_isdoc_schematron(root)
        )
        if isdoc_schematron_status in {"PASSED", "FAILED"}:
            executed_artifacts["isdoc-6.0.2-schematron"] = "6.0.2"
        findings_errors.extend(
            finding
            for finding in isdoc_schematron_findings
            if finding.severity == "error"
        )
        isdoc_status = _combine_stage_statuses(
            xsd_status,
            isdoc_schematron_status,
        )
        en_status = "NOT_APPLICABLE"
        code_status = "NOT_APPLICABLE"
        en_findings = []
        profile_status = isdoc_status
        peppol_status = "NOT_APPLICABLE"
    elif detection.syntax == "KSeF FA(3)":
        ksef_status, ksef_findings = _validate_ksef_xsd(root)
        if ksef_status in {"PASSED", "FAILED"}:
            executed_artifacts["ksef-fa3-1-0e-main"] = KSEF_FA3_1_0E_XSD.version
        ksef_schema_status = ksef_status
        ksef_version = "1-0E"
        ksef_code_list_status, ksef_code_findings = _validate_ksef_code_lists(root)
        ksef_business_rule_status, ksef_business_findings = (
            _validate_ksef_business_rules(root)
        )
        ksef_block_reason = None
        if ksef_status in {"EXECUTION_ERROR", "UNSUPPORTED"}:
            ksef_business_rule_status = "NOT_RUN"
            ksef_code_list_status = "NOT_RUN"
            ksef_block_reason = "KSeF validation stages were blocked by unavailable or unsupported XSD validation."
        xsd_status = ksef_status
        en_status = "NOT_APPLICABLE"
        code_status = ksef_code_list_status
        en_findings = []
        findings_errors.extend(
            finding for finding in ksef_findings if finding.severity == "error"
        )
        findings_errors.extend(
            finding for finding in ksef_code_findings if finding.severity == "error"
        )
        findings_errors.extend(
            finding for finding in ksef_business_findings if finding.severity == "error"
        )
        if (
            ksef_status == "FAILED"
            or code_status == "FAILED"
            or ksef_business_rule_status == "FAILED"
        ):
            ksef_status = "FAILED"
        elif (
            ksef_status == "PASSED"
            and code_status == "PASSED"
            and ksef_business_rule_status in {"PASSED", "NOT_APPLICABLE"}
        ):
            ksef_status = "PASSED"
        profile_status = ksef_status
        peppol_status = "NOT_APPLICABLE"
    elif detection.syntax == "Facturae XML":
        facturae_status = "UNSUPPORTED"
        facturae_version = detection.version
        facturae_validation_status = "UNSUPPORTED"
        facturae_xsd_status = "UNSUPPORTED"
        facturae_business_rule_status = "UNSUPPORTED"
        facturae_code_list_status = "UNSUPPORTED"
        facturae_signature_present = any(
            isinstance(node.tag, str) and etree.QName(node).localname == "Signature"
            for node in root.iter()
        )
        facturae_signature_status = "UNSUPPORTED"
        facturae_block_reason = (
            "Facturae XSD, business-rule and signature packages could not be "
            "verified from an authoritative current source."
        )
        xsd_status = "UNSUPPORTED"
        en_status = "NOT_APPLICABLE"
        code_status = "NOT_APPLICABLE"
        en_findings = []
        profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
    elif detection.syntax == "FatturaPA":
        xsd_status = fatturapa_xsd_status
        en_status = "NOT_APPLICABLE"
        en_findings = []
        fatturapa_profile = detection.profile
        fatturapa_status = _combine_stage_statuses(
            fatturapa_xsd_status,
            fatturapa_code_list_status,
            fatturapa_business_rule_status,
        )
        profile_status = fatturapa_status
        peppol_status = "NOT_APPLICABLE"
    elif detection.syntax == "ebInterface XML":
        xsd_status = "UNSUPPORTED"
        en_status = "NOT_APPLICABLE"
        code_status = "NOT_APPLICABLE"
        en_findings = []
        ebinterface_status = (
            "UNSUPPORTED" if detection.version == "6.1" else "NOT_APPLICABLE"
        )
        ebinterface_version = detection.version
        profile_status = (
            "UNSUPPORTED" if detection.version == "6.1" else "NOT_APPLICABLE"
        )
        peppol_status = "NOT_APPLICABLE"
    else:
        xsd_status = "UNSUPPORTED"
        en_status = "NOT_APPLICABLE"
        code_status = "NOT_APPLICABLE"
        en_findings = []

    for finding in en_findings:
        if finding.severity == "error":
            findings_errors.append(finding)
        elif finding.severity == "warning":
            findings_warnings.append(finding)
        else:
            findings_info.append(finding)

    if (
        en_status == "EXECUTION_ERROR"
        or xsd_status == "EXECUTION_ERROR"
        or peppol_status == "EXECUTION_ERROR"
        or xrechnung_status == "EXECUTION_ERROR"
        or xrechnung_xsd_status == "EXECUTION_ERROR"
        or xrechnung_en16931_status == "EXECUTION_ERROR"
        or xrechnung_cius_status == "EXECUTION_ERROR"
        or xrechnung_extension_status == "EXECUTION_ERROR"
        or xrechnung_cvd_status == "EXECUTION_ERROR"
        or si_ubl_status == "EXECUTION_ERROR"
        or nlcius_status == "EXECUTION_ERROR"
        or g_account_status == "EXECUTION_ERROR"
        or isdoc_status == "EXECUTION_ERROR"
        or ksef_status == "EXECUTION_ERROR"
        or eslog_status == "EXECUTION_ERROR"
        or manifest_status == "EXECUTION_ERROR"
        or manifest_status == "FAILED"
        or country_specific_status == "EXECUTION_ERROR"
    ):
        overall: OverallStatus = "EXECUTION_ERROR"
    elif (
        en_status == "FAILED"
        or xsd_status == "FAILED"
        or cross_field_status == "FAILED"
        or monetary_consistency_status == "FAILED"
        or hybrid_consistency_status == "FAILED"
        or (detection.syntax == "FatturaPA" and fatturapa_code_list_status == "FAILED")
        or peppol_status == "FAILED"
        or xrechnung_status == "FAILED"
        or xrechnung_xsd_status == "FAILED"
        or xrechnung_en16931_status == "FAILED"
        or xrechnung_cius_status == "FAILED"
        or xrechnung_extension_status == "FAILED"
        or xrechnung_cvd_status == "FAILED"
        or si_ubl_status == "FAILED"
        or nlcius_status == "FAILED"
        or g_account_status == "FAILED"
        or isdoc_status == "FAILED"
        or ksef_status == "FAILED"
        or eslog_status == "FAILED"
        or country_specific_status == "FAILED"
    ):
        overall = "FAILED"
    elif (
        (detection.syntax == "e-SLOG" and eslog_status == "PASSED")
        or (detection.syntax == "ISDOC" and isdoc_status == "PASSED")
        or (detection.syntax == "KSeF FA(3)" and ksef_status == "PASSED")
    ):
        overall = "PARTIALLY_VALIDATED"
    elif (
        en_status == "PASSED"
        and xsd_status in {"PASSED", "UNSUPPORTED"}
        and peppol_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_xsd_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_en16931_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_cius_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_extension_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_cvd_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and si_ubl_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and nlcius_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and g_account_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
    ):
        if profile_status == "UNSUPPORTED":
            overall = "PARTIALLY_VALIDATED"
        else:
            overall = "PARTIALLY_VALIDATED" if xsd_status == "UNSUPPORTED" else "PASSED"
    elif en_status == "PASSED":
        overall = "PARTIALLY_VALIDATED"
    else:
        overall = "UNSUPPORTED"

    return ValidationResult(
        overall_status=overall,
        syntax_status=syntax_status,
        xsd_status=xsd_status,
        en16931_status=en_status,
        cross_field_status=cross_field_status,
        monetary_consistency_status=monetary_consistency_status,
        hybrid_consistency_status=hybrid_consistency_status,
        peppol_status=peppol_status,
        peppol_profile=peppol_profile,
        peppol_validation_status=peppol_validation_status,
        peppol_release=peppol_release,
        peppol_artifact_version=peppol_artifact_version,
        peppol_code_list_status=peppol_code_list_status,
        peppol_document_type=peppol_document_type,
        peppol_block_reason=peppol_block_reason,
        country_specific_status=country_specific_status,
        country_specific_country=country_specific_country,
        country_specific_scope=country_specific_scope,
        xrechnung_status=xrechnung_status,
        xrechnung_xsd_status=xrechnung_xsd_status,
        xrechnung_en16931_status=xrechnung_en16931_status,
        xrechnung_cius_status=xrechnung_cius_status,
        xrechnung_extension_status=xrechnung_extension_status,
        xrechnung_cvd_status=xrechnung_cvd_status,
        xrechnung_block_reason=xrechnung_block_reason,
        facturx_status=facturx_status,
        facturx_profile=facturx_profile,
        facturx_validation_status=facturx_validation_status,
        facturx_block_reason=facturx_block_reason,
        zugferd_status=zugferd_status,
        pdfa3_status=pdfa3_status,
        fatturapa_status=fatturapa_status,
        fatturapa_profile=fatturapa_profile,
        fatturapa_xsd_status=fatturapa_xsd_status,
        fatturapa_business_rule_status=fatturapa_business_rule_status,
        fatturapa_code_list_status=fatturapa_code_list_status,
        fatturapa_block_reason=fatturapa_block_reason,
        ebinterface_status=ebinterface_status,
        ebinterface_version=ebinterface_version,
        isdoc_status=isdoc_status,
        isdoc_version=isdoc_version,
        isdoc_document_type=isdoc_document_type,
        isdoc_schematron_status=isdoc_schematron_status,
        isdoc_signature_status=isdoc_signature_status,
        isdoc_signature_present=isdoc_signature_present,
        isdoc_block_reason=isdoc_block_reason,
        eslog_status=eslog_status,
        eslog_version=eslog_version,
        eslog_xsd_status=eslog_xsd_status,
        eslog_business_rule_status=eslog_business_rule_status,
        eslog_code_list_status=eslog_code_list_status,
        eslog_signature_status=eslog_signature_status,
        eslog_block_reason=eslog_block_reason,
        rocius_status=rocius_status,
        rocius_version=rocius_version,
        rocius_document_type=rocius_document_type,
        rocius_block_reason=rocius_block_reason,
        facturae_status=facturae_status,
        facturae_version=facturae_version,
        facturae_validation_status=facturae_validation_status,
        facturae_xsd_status=facturae_xsd_status,
        facturae_business_rule_status=facturae_business_rule_status,
        facturae_code_list_status=facturae_code_list_status,
        facturae_signature_status=facturae_signature_status,
        facturae_signature_present=facturae_signature_present,
        facturae_block_reason=facturae_block_reason,
        ksef_status=ksef_status,
        ksef_version=ksef_version,
        ksef_schema_status=ksef_schema_status,
        ksef_business_rule_status=ksef_business_rule_status,
        ksef_code_list_status=ksef_code_list_status,
        ksef_block_reason=ksef_block_reason,
        si_ubl_status=si_ubl_status,
        si_ubl_version=si_ubl_version,
        nlcius_status=nlcius_status,
        nlcius_version=nlcius_version,
        nlcius_document_type=nlcius_document_type,
        g_account_status=g_account_status,
        validation_engine="SaxonCHE 13.1.1",
        manifest_status=manifest_status,
        executed_artifacts=executed_artifacts,
        artifact_states=artifact_states,
        artifact_block_reasons=artifact_block_reasons,
        artifact_checksums=artifact_checksums,
        code_list_status=code_status,
        profile_status=profile_status,
        detected_syntax=detection.syntax,
        detected_profile=detection.profile,
        artifact_versions=artifact_versions,
        validation_timestamp=timestamp,
        errors=findings_errors,
        warnings=findings_warnings,
        informational=findings_info,
    )
