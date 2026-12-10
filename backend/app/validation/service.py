from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from lxml import etree
from saxonche import PySaxonProcessor

from app.normalization.invoice_model import DetectionResult
from app.validation.artifacts import (
    CII_D16B_INVOICE_XSD,
    EN16931_CII_XSLT,
    EN16931_UBL_XSLT,
    UBL_21_CREDIT_NOTE_XSD,
    UBL_21_INVOICE_XSD,
)
from app.validation.models import (
    OverallStatus,
    StageStatus,
    ValidationFinding,
    ValidationResult,
)

SVRL_NS = {"svrl": "http://purl.oclc.org/dsdl/svrl"}


def secure_xml_root(data: bytes) -> etree._Element:
    parser = etree.XMLParser(
        resolve_entities=False,
        no_network=True,
        load_dtd=False,
        huge_tree=False,
        recover=False,
    )
    return etree.fromstring(data, parser)


def _direct_text(parent: etree._Element | None, name: str) -> str | None:
    if parent is None:
        return None
    for node in parent:
        if isinstance(node.tag, str) and etree.QName(node).localname == name:
            if node.text and node.text.strip():
                return node.text.strip()
    return None


def _peppol_eligible(root: etree._Element, detection: DetectionResult) -> bool:
    if detection.syntax != "UBL":
        return False
    customization = _direct_text(root, "CustomizationID")
    profile_id = _direct_text(root, "ProfileID")
    return (
        customization
        == "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
        and profile_id == "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0"
    )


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
    if xsd_path is None or not xsd_path.exists():
        return "NOT_APPLICABLE", []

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
    if not CII_D16B_INVOICE_XSD.exists():
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message="Pinned CII D16B XSD package is missing.",
                location=None,
                source_artifact="UN/CEFACT CII D16B",
                source_artifact_version="D16B",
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
        findings = []
        for error in schema.error_log:
            findings.append(
                ValidationFinding(
                    rule_id=None,
                    severity="error",
                    message=error.message,
                    location=error.path or None,
                    source_artifact="UN/CEFACT CII D16B",
                    source_artifact_version="D16B",
                )
            )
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


def _run_xslt(
    root: etree._Element,
    artifact_path: Path,
    artifact_name: str,
    artifact_version: str,
    stage_name: str = "EN 16931",
) -> tuple[StageStatus, list[ValidationFinding]]:
    if not artifact_path.exists():
        return "EXECUTION_ERROR", [
            ValidationFinding(
                rule_id=None,
                severity="error",
                message=f"Pinned {stage_name} validation artifact is missing.",
                location=None,
                source_artifact=artifact_name,
                source_artifact_version=artifact_version,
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
        return _parse_svrl(svrl, artifact_name, artifact_version)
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


def _parse_svrl(
    svrl: etree._Element,
    artifact_name: str,
    artifact_version: str,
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
        severity: Literal["error", "warning", "info"]
        if "warning" in role:
            severity = "warning"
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
        else:
            severity = "error"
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
        "FAILED" if errors or warnings else "PASSED",
        errors + warnings + informational,
    )


def validate_invoice(
    data: bytes,
    detection: DetectionResult,
) -> ValidationResult:
    timestamp = datetime.now(timezone.utc)
    artifact_versions = {
        "en16931-ubl": EN16931_UBL_XSLT.version,
        "en16931-cii": EN16931_CII_XSLT.version,
        "cii-d16b-xsd": "D16B",
        "ubl21": "2.1",
        "peppol-bis-billing": "UNSUPPORTED",
    }
    findings_errors: list[ValidationFinding] = []
    findings_warnings: list[ValidationFinding] = []
    findings_info: list[ValidationFinding] = []

    syntax_status: StageStatus = "PASSED"
    xsd_status: StageStatus = "NOT_RUN"
    en_status: StageStatus = "NOT_RUN"
    code_status: StageStatus = "NOT_RUN"
    profile_status: StageStatus = "NOT_APPLICABLE"
    peppol_status: StageStatus = "NOT_RUN"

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
            errors=[finding],
            warnings=[],
            informational=[],
            peppol_status="NOT_RUN",
        )

    profile_key = (detection.profile or "").lower()
    peppol_eligible = _peppol_eligible(root, detection)
    if any(marker in profile_key for marker in ("xrechnung", "factur-x", "ferd")):
        profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
    elif peppol_eligible:
        profile_status = "UNSUPPORTED"
        peppol_status = "UNSUPPORTED"
    else:
        profile_status = "NOT_APPLICABLE"
        peppol_status = "NOT_APPLICABLE"

    if detection.syntax == "UBL":
        xsd_status, xsd_findings = _validate_ubl_xsd(root)
        findings_errors.extend(
            finding for finding in xsd_findings if finding.severity == "error"
        )
        findings_warnings.extend(
            finding for finding in xsd_findings if finding.severity == "warning"
        )
        en_status, en_findings = _run_xslt(
            root,
            EN16931_UBL_XSLT.path,
            EN16931_UBL_XSLT.name,
            EN16931_UBL_XSLT.version,
        )
        code_status = en_status
        if peppol_eligible:
            peppol_status = "UNSUPPORTED"
        profile_status = peppol_status
    elif detection.syntax == "UN/CEFACT CII":
        xsd_status, xsd_findings = _validate_cii_xsd(root)
        findings_errors.extend(
            finding for finding in xsd_findings if finding.severity == "error"
        )
        en_status, en_findings = _run_xslt(
            root,
            EN16931_CII_XSLT.path,
            EN16931_CII_XSLT.name,
            EN16931_CII_XSLT.version,
        )
        code_status = en_status
        peppol_status = "NOT_APPLICABLE"
        profile_status = "NOT_APPLICABLE"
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
    ):
        overall: OverallStatus = "EXECUTION_ERROR"
    elif en_status == "FAILED" or xsd_status == "FAILED" or peppol_status == "FAILED":
        overall = "FAILED"
    elif (
        en_status == "PASSED"
        and xsd_status in {"PASSED", "UNSUPPORTED"}
        and peppol_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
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
        peppol_status=peppol_status,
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
