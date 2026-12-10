from dataclasses import dataclass

from app.normalization.invoice_model import CapabilityStatus, ValidationLevel


@dataclass(frozen=True)
class FormatRegistryEntry:
    country: str | None
    format_name: str
    syntax: str
    specification: str | None
    profile: str | None
    version: str | None
    capability_status: CapabilityStatus
    official_source: str
    parser_adapter: str | None
    hybrid_pdf: bool
    validation_level: ValidationLevel


REGISTRY: tuple[FormatRegistryEntry, ...] = (
    FormatRegistryEntry(
        country=None,
        format_name="UBL XML",
        syntax="UBL",
        specification=None,
        profile=None,
        version=None,
        capability_status="PARSING_AND_PDF_TESTED",
        official_source="https://docs.oasis-open.org/ubl/",
        parser_adapter="ubl",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country=None,
        format_name="EN 16931 UBL",
        syntax="UBL",
        specification="EN 16931",
        profile="urn:cen.eu:en16931:2017",
        version=None,
        capability_status="PARTIALLY_SUPPORTED",
        official_source="https://ec.europa.eu/digital-building-blocks/sites/display/DIGITAL/eInvoicing",
        parser_adapter="ubl",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country=None,
        format_name="Peppol BIS Billing",
        syntax="UBL",
        specification="Peppol BIS Billing",
        profile="urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0",
        version="3.0",
        capability_status="PARTIALLY_SUPPORTED",
        official_source="https://docs.peppol.eu/poacc/billing/3.0/",
        parser_adapter="ubl",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country=None,
        format_name="EN 16931 CII",
        syntax="UN/CEFACT CII",
        specification="EN 16931",
        profile="urn:cen.eu:en16931:2017",
        version=None,
        capability_status="PARTIALLY_SUPPORTED",
        official_source="https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108974/Registry+of+supporting+artefacts+to+implement+EN16931",
        parser_adapter="cii",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country="Germany",
        format_name="XRechnung UBL",
        syntax="UBL",
        specification="XRechnung",
        profile="urn:xeinkauf.de:kosit:xrechnung",
        version=None,
        capability_status="PARTIALLY_SUPPORTED",
        official_source="https://xeinkauf.de/xrechnung/versionen-und-bundles/",
        parser_adapter="ubl",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country="Germany",
        format_name="XRechnung CII",
        syntax="UN/CEFACT CII",
        specification="XRechnung",
        profile="urn:xeinkauf.de:kosit:xrechnung",
        version=None,
        capability_status="PARTIALLY_SUPPORTED",
        official_source="https://xeinkauf.de/xrechnung/versionen-und-bundles/",
        parser_adapter="cii",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country=None,
        format_name="UN/CEFACT CII",
        syntax="UN/CEFACT CII",
        specification=None,
        profile=None,
        version=None,
        capability_status="PARSING_AND_PDF_TESTED",
        official_source="https://unece.org/trade/uncefact",
        parser_adapter="cii",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country=None,
        format_name="Factur-X/ZUGFeRD CII",
        syntax="UN/CEFACT CII",
        specification="Factur-X/ZUGFeRD",
        profile=None,
        version=None,
        capability_status="PARTIALLY_SUPPORTED",
        official_source="https://fnfe-mpe.org/factur-x/",
        parser_adapter="cii",
        hybrid_pdf=True,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country="Italy",
        format_name="FatturaPA",
        syntax="FatturaPA XML",
        specification="FatturaPA",
        profile="FPR12/FPA12",
        version="1.2",
        capability_status="PARSING_AND_PDF_TESTED",
        official_source="https://www.fatturapa.gov.it/it/norme-e-regole/documentazione-fattura-elettronica/formato-fatturapa/",
        parser_adapter="fatturapa",
        hybrid_pdf=False,
        validation_level="NOT_VALIDATED",
    ),
    FormatRegistryEntry(
        country="Austria",
        format_name="ebInterface",
        syntax="XML",
        specification="ebInterface",
        profile=None,
        version="6.1",
        capability_status="PARSING_AND_PDF_TESTED",
        official_source="https://www.wko.at/netzwerke/ebinterface",
        parser_adapter="ebinterface",
        hybrid_pdf=False,
        validation_level="NOT_VALIDATED",
    ),
)

PLANNED_COUNTRY_FORMATS = (
    ("Belgium", "Peppol BIS Billing 3.0"),
    ("Netherlands", "NLCIUS", "SI-UBL"),
    ("Poland", "KSeF", "FA(3)"),
    ("Spain", "Facturae"),
    ("Romania", "RO e-Factura", "RO_CIUS"),
    ("Denmark", "OIOUBL"),
    ("Norway", "EHF"),
    ("Finland", "Finvoice", "TEAPPSXML"),
    ("Sweden", "Peppol BIS", "Svefaktura"),
    ("Portugal", "CIUS-PT"),
    ("Czechia", "ISDOC"),
    ("Slovenia", "e-SLOG"),
    ("Croatia", "HR CIUS", "eRačun"),
    ("Luxembourg", "Peppol BIS Billing 3.0"),
    ("Ireland", "Peppol BIS Billing 3.0"),
    ("Greece", "Peppol BIS Billing 3.0"),
    ("Bulgaria", "Peppol BIS Billing 3.0"),
    ("Estonia", "Peppol BIS Billing 3.0"),
    ("Latvia", "Peppol BIS Billing 3.0"),
    ("Lithuania", "Peppol BIS Billing 3.0"),
    ("Slovakia", "Peppol BIS Billing 3.0"),
    ("Cyprus", "Peppol BIS Billing 3.0"),
    ("Hungary", "Peppol BIS Billing 3.0"),
    ("Malta", "Peppol BIS Billing 3.0"),
)
