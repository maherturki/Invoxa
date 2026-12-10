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
