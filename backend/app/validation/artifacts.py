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
    sha256="FC4E6CFA8596BBA0C2ABD19038A98960C6EE9FC1F44566787C115EFD4F4ACA7C",
    path=ARTIFACT_ROOT / "en16931" / "ubl" / "xslt" / "EN16931-UBL-validation.xslt",
)

EN16931_CII_XSLT = ValidationArtifact(
    name="EN 16931 CII precompiled Schematron XSLT",
    version="1.3.17",
    license_name="EUPL-1.2",
    source_url="https://github.com/ConnectingEurope/eInvoicing-EN16931/releases/tag/validation-1.3.17",
    sha256="0757F07909938B1B297B8356AB7B66406C89F1B342325385D6A2DEF998C817F0",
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

NLCIUS_3_ROOT = ARTIFACT_ROOT / "nlcius" / "2026-11-27"

ISDOC_602_ROOT = ARTIFACT_ROOT / "isdoc" / "6.0.2"

ESLOG_20_ROOT = ARTIFACT_ROOT / "eslog" / "2.0"

ESLOG_20_INVOICE_XSD = ValidationArtifact(
    name="e-SLOG 2.0 invoice XSD",
    version="August 2020",
    license_name="GZS published-use terms",
    source_url="https://epos.si/assets/docs/e-SLOG-2.0-08-2020-EN.zip",
    sha256="CC6CD50A390E0F5DB72F42A532E2FC6947D7346C52F71C54BE86DB0C0F9C9FCE",
    path=ESLOG_20_ROOT / "xsd" / "eSLOG20_INVOIC_v200.xsd",
)

ESLOG_20_XMLDSIG_XSD = ValidationArtifact(
    name="e-SLOG 2.0 XML Signature XSD",
    version="August 2020",
    license_name="W3C XML Signature schema notice",
    source_url="https://epos.si/assets/docs/e-SLOG-2.0-08-2020-EN.zip",
    sha256="95662DAEF3F30B699409017FAC9E210E8F8870E9268DE7496FED3D0D75AB058F",
    path=ESLOG_20_ROOT / "xsd" / "xmldsig-core-schema.xsd",
)

ISDOC_INVOICE_602_XSD = ValidationArtifact(
    name="ISDOC invoice 6.0.2 XSD",
    version="6.0.2",
    license_name="ISDOC permissive copyright notice",
    source_url="https://isdoc.cz/dist/isdoc-schema-6.0.2-20220323.zip",
    sha256="FB5DE36FE7B5517ACB8AA0C7950D91F8E28910E63B8CDCAAF7DB0B0F4F0420BB",
    path=ISDOC_602_ROOT / "xsd" / "isdoc-invoice-6.0.2.xsd",
)

ISDOC_INVOICE_DSIG_602_XSD = ValidationArtifact(
    name="ISDOC invoice digital-signature 6.0.2 XSD",
    version="6.0.2",
    license_name="ISDOC permissive copyright notice",
    source_url="https://isdoc.cz/dist/isdoc-schema-6.0.2-20220323.zip",
    sha256="B09F376DC8D5E1D87E29337B7B2FD0FF557FEA52A4C7E41699479094F781860E",
    path=ISDOC_602_ROOT / "xsd" / "isdoc-invoice-dsig-6.0.2.xsd",
)

ISDOC_602_SCHEMATRON = ValidationArtifact(
    name="ISDOC 6.0.2 Schematron",
    version="6.0.2",
    license_name="ISDOC permissive copyright notice",
    source_url="https://isdoc.cz/dist/isdoc-schema-6.0.2-20220323.zip",
    sha256="A992AE3DE6432B01D8C27CA86A10FF33B20A2EFE9B5F88C9948D2479F2972CE3",
    path=ISDOC_602_ROOT / "sch" / "isdoc-6.0.2.sch",
)

KSEF_1_0E_ROOT = ARTIFACT_ROOT / "ksef" / "1-0E"

KSEF_FA3_1_0E_XSD = ValidationArtifact(
    name="KSeF FA(3) 1-0E XSD",
    version="1-0E",
    license_name="MIT",
    source_url="https://github.com/CIRFMF/ksef-api",
    sha256="ADCFBB10CF0D4D7537DD18D3E86440F2F092F8DCE6BAD68E77A8F191A2C10709",
    path=KSEF_1_0E_ROOT / "xsd" / "FA" / "schemat_FA(3)_v1-0E.xsd",
)

SIUBL_20314_XSLT = ValidationArtifact(
    name="SI-UBL 2.0.3.14 NLCIUS Schematron",
    version="2.0.3.14",
    license_name="MIT / Apache-2.0 CEN-PC434 dependencies",
    source_url="https://github.com/peppolautoriteit-nl/validation/releases/tag/2026-11-27",
    sha256="F16127F410C02A25FB92E45ADCB1F1C8E87F957F1D28769DC25AFE5A790A20D1",
    path=NLCIUS_3_ROOT / "xsl" / "si-ubl-2.0.xsl",
)

SIUBL_GACCOUNT_10214_XSLT = ValidationArtifact(
    name="SI-UBL G-account 1.0.2.14 Schematron",
    version="1.0.2.14",
    license_name="MIT / Apache-2.0 CEN-PC434 dependencies",
    source_url="https://github.com/peppolautoriteit-nl/validation/releases/tag/2026-11-27",
    sha256="4C6F99B376CB5690340BED88F5AC39669C4A2E1B14A22F5EF88026FB7C8C24FC",
    path=NLCIUS_3_ROOT / "xsl" / "si-ubl-2.0-ext-gaccount.xsl",
)

NLCIUS_CII_10314_XSLT = ValidationArtifact(
    name="NLCIUS-CII 1.0.3.14 Schematron",
    version="1.0.3.14",
    license_name="MIT / Apache-2.0 CEN-PC434 dependencies",
    source_url="https://github.com/peppolautoriteit-nl/validation/releases/tag/2026-11-27",
    sha256="AD3FA923295064B47F6FB3458131D06680A7C2A9CF1CEDCE2AA35E57961DC44F",
    path=NLCIUS_3_ROOT / "xsl" / "nlcius-cii-1.0.xsl",
)
