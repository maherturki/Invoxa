from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ValidationArtifact:
    name: str
    version: str
    license_name: str
    source_url: str
    sha256: str | None
    path: Path


ARTIFACT_ROOT = Path(__file__).parent / "artifacts"

EN16931_UBL_XSLT = ValidationArtifact(
    name="EN 16931 UBL precompiled Schematron XSLT",
    version="1.3.17",
    license_name="EUPL-1.2",
    source_url="https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.17",
    sha256="BF02A0E3F6CBE692A4A28E70BE7BDCADED5612B4169B543E13D6CB4F33C29E92",
    path=ARTIFACT_ROOT / "en16931" / "ubl" / "xslt" / "EN16931-UBL-validation.xslt",
)

EN16931_CII_XSLT = ValidationArtifact(
    name="EN 16931 CII precompiled Schematron XSLT",
    version="1.3.17",
    license_name="EUPL-1.2",
    source_url="https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.17",
    sha256="E5F3235824B6B38454B1D54CF3F14E01EFB5B33971FBEFC4E64997D0EF619E89",
    path=ARTIFACT_ROOT / "en16931" / "cii" / "xslt" / "EN16931-CII-validation.xslt",
)

UBL_21_ROOT = ARTIFACT_ROOT / "ubl21" / "xsd"
UBL_21_INVOICE_XSD = UBL_21_ROOT / "maindoc" / "UBL-Invoice-2.1.xsd"
UBL_21_CREDIT_NOTE_XSD = UBL_21_ROOT / "maindoc" / "UBL-CreditNote-2.1.xsd"

CII_D16B_ROOT = (
    ARTIFACT_ROOT / "cii-d16b" / "coupled" / "CII" / "uncefact" / "data" / "standard"
)
CII_D16B_INVOICE_XSD = CII_D16B_ROOT / "CrossIndustryInvoice_100pD16B.xsd"

XRECHNUNG_3_ROOT = ARTIFACT_ROOT / "xrechnung" / "3.0.2"
XRECHNUNG_UBL_INVOICE_XSD = (
    XRECHNUNG_3_ROOT / "xsd" / "ubl" / "xsd" / "maindoc" / "UBL-Invoice-2.1.xsd"
)
XRECHNUNG_UBL_CREDIT_NOTE_XSD = (
    XRECHNUNG_3_ROOT / "xsd" / "ubl" / "xsd" / "maindoc" / "UBL-CreditNote-2.1.xsd"
)
XRECHNUNG_CII_INVOICE_XSD = (
    XRECHNUNG_3_ROOT / "xsd" / "cii" / "xsd" / "CrossIndustryInvoice_100pD16B.xsd"
)

XRECHNUNG_EN16931_UBL_XSLT = ValidationArtifact(
    name="XRechnung 3.0.2 CEN EN 16931 UBL Schematron",
    version="1.3.16",
    license_name="EUPL-1.2",
    source_url="https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.16",
    sha256="759F2D2E830C7FD1D5A6E8B4F61E5DBAFC7A7805862C4AE1C749EEAC6ADDE698",
    path=XRECHNUNG_3_ROOT / "xsl" / "EN16931-UBL-validation.xsl",
)

XRECHNUNG_EN16931_CII_XSLT = ValidationArtifact(
    name="XRechnung 3.0.2 CEN EN 16931 CII Schematron",
    version="1.3.16",
    license_name="EUPL-1.2",
    source_url="https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.16",
    sha256="0911E927F13F9AE2CDC7F973643F27BF0AD3C5DA02483C04A5B8A47EB4822199",
    path=XRECHNUNG_3_ROOT / "xsl" / "EN16931-CII-validation.xsl",
)

XRECHNUNG_UBL_CIUS_XSLT = ValidationArtifact(
    name="XRechnung 3.0.2 UBL CIUS/Extension Schematron",
    version="2.6.0",
    license_name="Apache-2.0 and CEN reproduction permission",
    source_url="https://projekte.kosit.org/api/v4/projects/356/packages/maven/de/xeinkauf/xrechnung-3.0.2-schematron/2.6.0/xrechnung-3.0.2-schematron-2.6.0.zip",
    sha256="E32D831668FACBBD5136CC0119BF1DD6F92AC20738AA3B3F021586F5A305C738",
    path=XRECHNUNG_3_ROOT / "xsl" / "XRechnung-UBL-validation.xsl",
)

XRECHNUNG_CII_CIUS_XSLT = ValidationArtifact(
    name="XRechnung 3.0.2 CII CIUS Schematron",
    version="2.6.0",
    license_name="Apache-2.0 and CEN reproduction permission",
    source_url="https://projekte.kosit.org/api/v4/projects/356/packages/maven/de/xeinkauf/xrechnung-3.0.2-schematron/2.6.0/xrechnung-3.0.2-schematron-2.6.0.zip",
    sha256="EC54F662803A87F527EC606D1320BC404F1657A848AF6A76F37F32905E4AAC40",
    path=XRECHNUNG_3_ROOT / "xsl" / "XRechnung-CII-validation.xsl",
)
