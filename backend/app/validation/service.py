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
from app.validation.manifest import (
    ArtifactAccess,
    ArtifactManifestError,
    inspect_artifact,
    inspect_artifact_path,
    load_manifest,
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

NLCIUS_CIUS_ID = "urn:cen.eu:en16931:2017#compliant#urn:fdc:nen.nl:nlcius:v1.0"
NLCIUS_GACCOUNT_ID = (
    NLCIUS_CIUS_ID + "#conformant#urn:fdc:nen.nl:gaccount:v1.0"
)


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


XRECHNUNG_CIUS_ID = (
    "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
)
XRECHNUNG_EXTENSION_ID = (
    XRECHNUNG_CIUS_ID + "#conformant#urn:xeinkauf.de:kosit:extension:xrechnung_3.0"
)
XRECHNUNG_CVD_ID = (
    XRECHNUNG_CIUS_ID + "#compliant#urn:xeinkauf.de:kosit:xrechnung:cvd_0.9"
)
PEPPOL_CIUS_ID = (
    "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
)
PEPPOL_PROFILE_IDS = {
    "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
    "urn:peppol:bis:billing_with_response",
}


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
    document_type = etree.QName(root).localname
    return (
        customization == PEPPOL_CIUS_ID
        and profile_id in PEPPOL_PROFILE_IDS
        and document_type in {"Invoice", "CreditNote"}
        and not (
            document_type == "CreditNote"
            and profile_id == "urn:peppol:bis:billing_with_response"
        )
    )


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
            return "extension", "CII"
        if guideline_id == XRECHNUNG_CVD_ID:
            return "cvd", "CII"
        if guideline_id == XRECHNUNG_CIUS_ID:
            document = next(
                (
                    node
                    for node in root
                    if isinstance(node.tag, str)
                    and etree.QName(node).localname == "ExchangedDocument"
                ),
                None,
            )
            type_code = _direct_text(document, "TypeCode")
            if type_code == "381":
                return "cius-credit-note-unverified", "CII"
            return "cius", "CII"
    return None, None


class _KsefSchemaResolver(etree.Resolver):
    def resolve(self, url, pubid, context):
        if url == (
            KSEF_STRUCTURES_NAMESPACE
            + "StrukturyDanych_v10-0E.xsd"
        ):
            path = (
                KSEF_FA3_1_0E_XSD.path.parent.parent
                / "bazowe"
                / "StrukturyDanych_v10-0E.xsd"
            )
            return self.resolve_filename(str(path), context)
        return None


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


def _isdoc_signature_present(root: etree._Element) -> bool:
    return bool(root.xpath(".//ds:Signature", namespaces={"ds": XMLDSIG_NAMESPACE}))


def _validate_isdoc_xsd(
    root: etree._Element,
) -> tuple[StageStatus, list[ValidationFinding]]:
    signed = _isdoc_signature_present(root)
    artifact = ISDOC_INVOICE_DSIG_602_XSD if signed else ISDOC_INVOICE_602_XSD
    artifact_id = (
        "isdoc-invoice-dsig-6.0.2-xsd"
        if signed
        else "isdoc-invoice-6.0.2-xsd"
    )
    access = inspect_artifact(
        artifact_id,
        expected_version=artifact.version,
        expected_path=artifact.path,
        expected_sha256=artifact.sha256,
    )
    if not access.available:
        return _artifact_failure_status(access), [
            _artifact_failure_finding(access, artifact.name, artifact.version, "ISDOC XSD")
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
            _artifact_failure_finding(
                access, "OASIS UBL 2.1", "2.1", "UBL 2.1 XSD"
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
            _artifact_failure_finding(
                access, source_artifact, "3.0.2", "XRechnung XSD"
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
) -> tuple[StageStatus, list[ValidationFinding], dict[str, str]]:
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
    findings = cen_findings + xrechnung_findings
    executed = {}
    if cen_status in {"PASSED", "FAILED"}:
        executed[
            "xrechnung-ubl-en16931-1.3.16"
            if syntax == "UBL"
            else "xrechnung-cii-en16931-1.3.16"
        ] = cen_artifact.version
    if xrechnung_status in {"PASSED", "FAILED"}:
        executed[
            "xrechnung-3.0.2-ubl"
            if syntax == "UBL"
            else "xrechnung-3.0.2-cii"
        ] = xrechnung_artifact.version
    if "EXECUTION_ERROR" in {cen_status, xrechnung_status}:
        return "EXECUTION_ERROR", findings, executed
    if "UNSUPPORTED" in {cen_status, xrechnung_status}:
        return "UNSUPPORTED", findings, executed
    if "FAILED" in {cen_status, xrechnung_status}:
        return "FAILED", findings, executed
    return "PASSED", findings, executed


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
            errors=[finding],
            manifest_status=manifest_status,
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
    document_type = (
        "CreditNote"
        if detection.syntax == "UBL" and b"<CreditNote" in data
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
        "peppol-bis-billing": "3.1.0",
        "xrechnung": "3.0.2",
        "xrechnung-kosit-config": "2026-08-31",
        "xrechnung-cen-schematron": "1.3.16",
        "xrechnung-schematron": "2.6.0",
        "facturx": "1.09.2 / ZUGFeRD 2.5.2",
        "facturx-status": "IDENTIFICATION_ONLY",
        "peppol-bis-billing-status": "UNSUPPORTED",
        "fatturapa-xsd": "UNSUPPORTED",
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

    syntax_status: StageStatus = "PASSED"
    xsd_status: StageStatus = "NOT_RUN"
    en_status: StageStatus = "NOT_RUN"
    code_status: StageStatus = "NOT_RUN"
    profile_status: StageStatus = "NOT_APPLICABLE"
    peppol_status: StageStatus = "NOT_RUN"
    peppol_profile: str | None = None
    peppol_validation_status: StageStatus = "NOT_RUN"
    peppol_release: str | None = None
    peppol_document_type: str | None = None
    peppol_block_reason: str | None = None
    xrechnung_status: StageStatus = "NOT_RUN"
    xrechnung_extension_status: StageStatus = "NOT_RUN"
    xrechnung_cvd_status: StageStatus = "NOT_RUN"
    facturx_status: StageStatus = "NOT_RUN"
    facturx_profile: str | None = None
    facturx_validation_status: StageStatus = "NOT_RUN"
    facturx_block_reason: str | None = None
    zugferd_status: StageStatus = "NOT_RUN"
    pdfa3_status: StageStatus = "NOT_RUN"
    fatturapa_status: StageStatus = "NOT_RUN"
    fatturapa_profile: str | None = None
    ebinterface_status: StageStatus = "NOT_RUN"
    ebinterface_version: str | None = None
    isdoc_status: StageStatus = "NOT_RUN"
    isdoc_version: str | None = None
    isdoc_document_type: str | None = None
    isdoc_signature_status: StageStatus = "NOT_RUN"
    isdoc_signature_present: bool | None = None
    isdoc_block_reason: str | None = None
    eslog_status: StageStatus = "NOT_RUN"
    eslog_version: str | None = None
    eslog_xsd_status: StageStatus = "NOT_RUN"
    eslog_signature_status: StageStatus = "NOT_RUN"
    eslog_block_reason: str | None = None
    rocius_status: StageStatus = "NOT_RUN"
    rocius_version: str | None = None
    rocius_document_type: str | None = None
    rocius_block_reason: str | None = None
    facturae_status: StageStatus = "NOT_RUN"
    facturae_version: str | None = None
    facturae_validation_status: StageStatus = "NOT_RUN"
    facturae_signature_status: StageStatus = "NOT_RUN"
    facturae_block_reason: str | None = None
    ksef_status: StageStatus = "NOT_RUN"
    ksef_version: str | None = None
    ksef_schema_status: StageStatus = "NOT_RUN"
    ksef_business_rule_status: StageStatus = "NOT_RUN"
    ksef_code_list_status: StageStatus = "NOT_RUN"
    ksef_block_reason: str | None = None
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
            errors=[finding],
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
            zugferd_status="NOT_RUN",
            pdfa3_status="NOT_RUN",
            fatturapa_status="NOT_RUN",
            fatturapa_profile=None,
            ebinterface_status="NOT_RUN",
            ebinterface_version=None,
            isdoc_status="NOT_RUN",
            isdoc_version=None,
            isdoc_document_type=None,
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
            facturae_signature_status="NOT_RUN",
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

    peppol_eligible = _peppol_eligible(root, detection)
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
        facturx_profile = detection.version
        facturx_status = "UNSUPPORTED"
        facturx_validation_status = "UNSUPPORTED"
        facturx_block_reason = (
            "Factur-X/ZUGFeRD profile validation is blocked: no official "
            "redistribution-cleared profile XSD/XSLT release package was "
            "registered. XML guideline identification remains available."
        )
        zugferd_status = "NOT_APPLICABLE"
        pdfa3_status = "UNSUPPORTED" if detection.hybrid_pdf else "NOT_APPLICABLE"
        profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
    elif xrechnung_profile == "cius":
        peppol_status = "NOT_APPLICABLE"
        xrechnung_status = "NOT_RUN"
        profile_status = "NOT_RUN"
    elif xrechnung_profile == "cius-credit-note-unverified":
        peppol_status = "NOT_APPLICABLE"
        xrechnung_status = "UNSUPPORTED"
        profile_status = "UNSUPPORTED"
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
        peppol_status = "UNSUPPORTED"
        peppol_profile = _direct_text(root, "ProfileID")
        peppol_validation_status = "UNSUPPORTED"
        peppol_release = "3.1.0"
        peppol_document_type = etree.QName(root).localname
        peppol_block_reason = (
            "Official Peppol 3.1.0 validation artifacts are blocked: "
            "no clear license or NOTICE/redistribution evidence was established."
        )
    else:
        profile_status = "NOT_APPLICABLE"
        peppol_status = "NOT_APPLICABLE"
        peppol_profile = None
        peppol_validation_status = "NOT_APPLICABLE"

    if detection.syntax == "UBL":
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
        if en16931_validation_applicable:
            en_status, en_findings = _run_xslt(
                root,
                EN16931_UBL_XSLT.path,
                EN16931_UBL_XSLT.name,
                EN16931_UBL_XSLT.version,
            )
            code_status = en_status
            if en_status in {"PASSED", "FAILED"}:
                executed_artifacts["en16931-ubl-1.3.17"] = (
                    EN16931_UBL_XSLT.version
                )
        else:
            en_status = "NOT_APPLICABLE"
            code_status = "NOT_APPLICABLE"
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
        if xrechnung_profile == "cius" and xrechnung_document_type in {
            "Invoice",
            "CreditNote",
        }:
            (
                xrechnung_status,
                xrechnung_findings,
                xrechnung_executed,
            ) = _run_xrechnung_schematrons(root, "UBL")
            executed_artifacts.update(xrechnung_executed)
            xr_xsd_status, xr_xsd_findings = _validate_xrechnung_xsd(root, "UBL")
            if xr_xsd_status in {"PASSED", "FAILED"}:
                executed_artifacts[
                    "xrechnung-ubl-invoice-xsd"
                    if xrechnung_document_type == "Invoice"
                    else "xrechnung-ubl-credit-note-xsd"
                ] = "3.0.2"
            if xr_xsd_status == "EXECUTION_ERROR":
                xrechnung_status = "EXECUTION_ERROR"
            elif xr_xsd_status == "UNSUPPORTED":
                xrechnung_status = "UNSUPPORTED"
            elif xr_xsd_status == "FAILED":
                xrechnung_status = "FAILED"
            for finding in xr_xsd_findings:
                if finding.severity == "error":
                    findings_errors.append(finding)
            findings_warnings.extend(
                finding
                for finding in xrechnung_findings
                if finding.severity == "warning"
            )
            findings_info.extend(
                finding for finding in xrechnung_findings if finding.severity == "info"
            )
            findings_errors.extend(
                finding for finding in xrechnung_findings if finding.severity == "error"
            )
            profile_status = xrechnung_status
        elif xrechnung_profile == "extension" and xrechnung_document_type == "Invoice":
            (
                xrechnung_extension_status,
                extension_findings,
                extension_executed,
            ) = _run_xrechnung_schematrons(root, "UBL", "extension")
            executed_artifacts.update(extension_executed)
            xr_xsd_status, xr_xsd_findings = _validate_xrechnung_xsd(root, "UBL")
            if xr_xsd_status in {"PASSED", "FAILED"}:
                executed_artifacts["xrechnung-ubl-invoice-xsd"] = "3.0.2"
            if xr_xsd_status == "EXECUTION_ERROR":
                xrechnung_extension_status = "EXECUTION_ERROR"
            elif xr_xsd_status == "UNSUPPORTED":
                xrechnung_extension_status = "UNSUPPORTED"
            elif xr_xsd_status == "FAILED":
                xrechnung_extension_status = "FAILED"
            for finding in xr_xsd_findings:
                if finding.severity == "error":
                    findings_errors.append(finding)
            findings_warnings.extend(
                finding
                for finding in extension_findings
                if finding.severity == "warning"
            )
            findings_info.extend(
                finding for finding in extension_findings if finding.severity == "info"
            )
            findings_errors.extend(
                finding for finding in extension_findings if finding.severity == "error"
            )
            profile_status = xrechnung_extension_status
        elif xrechnung_profile == "extension":
            xrechnung_extension_status = "UNSUPPORTED"
            profile_status = "UNSUPPORTED"
        if peppol_eligible:
            profile_status = peppol_status
    elif detection.syntax == "UN/CEFACT CII":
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
            if en16931_validation_applicable:
                en_status, en_findings = _run_xslt(
                    root,
                    EN16931_CII_XSLT.path,
                    EN16931_CII_XSLT.name,
                    EN16931_CII_XSLT.version,
                )
                code_status = en_status
                if en_status in {"PASSED", "FAILED"}:
                    executed_artifacts["en16931-cii-1.3.17"] = (
                        EN16931_CII_XSLT.version
                    )
            else:
                en_status = "NOT_APPLICABLE"
                code_status = "NOT_APPLICABLE"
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
        if xrechnung_profile == "cius":
            (
                xrechnung_status,
                xrechnung_findings,
                xrechnung_executed,
            ) = _run_xrechnung_schematrons(root, "CII")
            executed_artifacts.update(xrechnung_executed)
            xr_xsd_status, xr_xsd_findings = _validate_xrechnung_xsd(root, "CII")
            if xr_xsd_status in {"PASSED", "FAILED"}:
                executed_artifacts["xrechnung-cii-d16b-xsd"] = "3.0.2"
            if xr_xsd_status == "EXECUTION_ERROR":
                xrechnung_status = "EXECUTION_ERROR"
            elif xr_xsd_status == "UNSUPPORTED":
                xrechnung_status = "UNSUPPORTED"
            elif xr_xsd_status == "FAILED":
                xrechnung_status = "FAILED"
            for finding in xr_xsd_findings:
                if finding.severity == "error":
                    findings_errors.append(finding)
            findings_warnings.extend(
                finding
                for finding in xrechnung_findings
                if finding.severity == "warning"
            )
            findings_info.extend(
                finding for finding in xrechnung_findings if finding.severity == "info"
            )
            findings_errors.extend(
                finding for finding in xrechnung_findings if finding.severity == "error"
            )
            profile_status = xrechnung_status
        elif xrechnung_profile == "cius-credit-note-unverified":
            xrechnung_status = "UNSUPPORTED"
            profile_status = "UNSUPPORTED"
        elif xrechnung_profile == "extension":
            xrechnung_extension_status = "UNSUPPORTED"
            profile_status = "UNSUPPORTED"
        elif xrechnung_profile == "cvd":
            xrechnung_cvd_status = "UNSUPPORTED"
            profile_status = "UNSUPPORTED"
        else:
            profile_status = "NOT_APPLICABLE"
    elif detection.syntax == "e-SLOG":
        eslog_status = "PASSED"
        eslog_version = "2.0"
        eslog_xsd_status = "UNSUPPORTED"
        eslog_signature_status = "NOT_RUN"
        eslog_block_reason = (
            "e-SLOG 2.0 XSD and envelope validation are blocked because no "
            "redistribution-cleared artifact package was registered."
        )
        xsd_status = "UNSUPPORTED"
        en_status = "NOT_APPLICABLE"
        code_status = "NOT_APPLICABLE"
        en_findings = []
        profile_status = "UNSUPPORTED"
        peppol_status = "NOT_APPLICABLE"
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
            "signature verification is not implemented. The official "
            "XSLT2 Schematron source is retained but is not executed."
        )
        xsd_status, isdoc_xsd_findings = _validate_isdoc_xsd(root)
        if xsd_status in {"PASSED", "FAILED"}:
            executed_artifacts[
                "isdoc-invoice-dsig-6.0.2-xsd"
                if isdoc_signature_present
                else "isdoc-invoice-6.0.2-xsd"
            ] = "6.0.2"
        findings_errors.extend(
            finding
            for finding in isdoc_xsd_findings
            if finding.severity == "error"
        )
        isdoc_status = "FAILED" if xsd_status == "FAILED" else xsd_status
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
        ksef_business_rule_status = "NOT_RUN"
        ksef_code_list_status = "NOT_RUN"
        ksef_block_reason = (
            "Official KSeF XSD validation is available; KSeF business rules "
            "and code-list validation are not implemented."
        )
        xsd_status = ksef_status
        en_status = "NOT_APPLICABLE"
        code_status = "NOT_APPLICABLE"
        en_findings = []
        findings_errors.extend(
            finding for finding in ksef_findings if finding.severity == "error"
        )
        profile_status = ksef_status
        peppol_status = "NOT_APPLICABLE"
    elif detection.syntax == "Facturae XML":
        facturae_status = "UNSUPPORTED"
        facturae_version = detection.version
        facturae_validation_status = "UNSUPPORTED"
        facturae_signature_status = "NOT_RUN"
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
        xsd_status = "UNSUPPORTED"
        en_status = "NOT_APPLICABLE"
        code_status = "NOT_APPLICABLE"
        en_findings = []
        fatturapa_status = "UNSUPPORTED"
        fatturapa_profile = detection.profile
        profile_status = "UNSUPPORTED"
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

    if eslog_status == "PASSED":
        overall: OverallStatus = "PARTIALLY_VALIDATED"
    elif isdoc_status == "PASSED":
        overall: OverallStatus = "PASSED"
    elif ksef_status == "PASSED":
        overall: OverallStatus = "PASSED"
    elif (
        en_status == "EXECUTION_ERROR"
        or xsd_status == "EXECUTION_ERROR"
        or peppol_status == "EXECUTION_ERROR"
        or xrechnung_status == "EXECUTION_ERROR"
        or xrechnung_extension_status == "EXECUTION_ERROR"
        or xrechnung_cvd_status == "EXECUTION_ERROR"
        or si_ubl_status == "EXECUTION_ERROR"
        or nlcius_status == "EXECUTION_ERROR"
        or g_account_status == "EXECUTION_ERROR"
        or isdoc_status == "EXECUTION_ERROR"
        or ksef_status == "EXECUTION_ERROR"
        or manifest_status == "EXECUTION_ERROR"
        or manifest_status == "FAILED"
    ):
        overall: OverallStatus = "EXECUTION_ERROR"
    elif (
        en_status == "FAILED"
        or xsd_status == "FAILED"
        or peppol_status == "FAILED"
        or xrechnung_status == "FAILED"
        or xrechnung_extension_status == "FAILED"
        or si_ubl_status == "FAILED"
        or nlcius_status == "FAILED"
        or g_account_status == "FAILED"
        or isdoc_status == "FAILED"
        or ksef_status == "FAILED"
    ):
        overall = "FAILED"
    elif (
        en_status == "PASSED"
        and xsd_status in {"PASSED", "UNSUPPORTED"}
        and peppol_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
        and xrechnung_extension_status in {"PASSED", "NOT_APPLICABLE", "NOT_RUN"}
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
        peppol_status=peppol_status,
        peppol_profile=peppol_profile,
        peppol_validation_status=peppol_validation_status,
        peppol_release=peppol_release,
        peppol_document_type=peppol_document_type,
        peppol_block_reason=peppol_block_reason,
        xrechnung_status=xrechnung_status,
        xrechnung_extension_status=xrechnung_extension_status,
        xrechnung_cvd_status=xrechnung_cvd_status,
        facturx_status=facturx_status,
        facturx_profile=facturx_profile,
        facturx_validation_status=facturx_validation_status,
        facturx_block_reason=facturx_block_reason,
        zugferd_status=zugferd_status,
        pdfa3_status=pdfa3_status,
        fatturapa_status=fatturapa_status,
        fatturapa_profile=fatturapa_profile,
        ebinterface_status=ebinterface_status,
        ebinterface_version=ebinterface_version,
        isdoc_status=isdoc_status,
        isdoc_version=isdoc_version,
        isdoc_document_type=isdoc_document_type,
        isdoc_signature_status=isdoc_signature_status,
        isdoc_signature_present=isdoc_signature_present,
        isdoc_block_reason=isdoc_block_reason,
        eslog_status=eslog_status,
        eslog_version=eslog_version,
        eslog_xsd_status=eslog_xsd_status,
        eslog_signature_status=eslog_signature_status,
        eslog_block_reason=eslog_block_reason,
        rocius_status=rocius_status,
        rocius_version=rocius_version,
        rocius_document_type=rocius_document_type,
        rocius_block_reason=rocius_block_reason,
        facturae_status=facturae_status,
        facturae_version=facturae_version,
        facturae_validation_status=facturae_validation_status,
        facturae_signature_status=facturae_signature_status,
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
