from dataclasses import dataclass


@dataclass(frozen=True)
class FormatRegistryEntry:
    country: str | None
    format_name: str
    syntax: str
    specification: str
    profile: str | None
    version: str | None
    status: str
    official_source: str
    parser_adapter: str
    hybrid_pdf: bool
    validation_coverage: str


REGISTRY: tuple[FormatRegistryEntry, ...] = (
    FormatRegistryEntry(
        "Cross-border",
        "EN 16931 UBL",
        "UBL 2.1",
        "EN 16931",
        "EN16931 UBL 2.1",
        "EN 16931",
        "partially_implemented",
        "https://ec.europa.eu/digital-building-blocks/sites/display/DIGITAL/eInvoicing",
        "UBL",
        True,
        "XML well-formedness only",
    ),
    FormatRegistryEntry(
        "Cross-border",
        "EN 16931 CII",
        "UN/CEFACT CII",
        "EN 16931",
        "EN16931 CII",
        "EN 16931",
        "partially_implemented",
        "https://ec.europa.eu/digital-building-blocks/sites/display/DIGITAL/eInvoicing",
        "CII",
        True,
        "XML well-formedness only",
    ),
    FormatRegistryEntry(
        "Cross-border",
        "Peppol BIS Billing 3.0",
        "UBL 2.1",
        "Peppol BIS Billing",
        "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0",
        "3.0",
        "detection_only",
        "https://docs.peppol.eu/poacc/billing/3.0/",
        "UBL",
        True,
        "XML well-formedness only",
    ),
    FormatRegistryEntry(
        "Germany",
        "XRechnung UBL",
        "UBL 2.1",
        "XRechnung",
        "UBL",
        None,
        "detection_only",
        "https://erechnung-bund.de/",
        "UBL",
        True,
        "XML well-formedness only",
    ),
    FormatRegistryEntry(
        "Germany",
        "XRechnung CII",
        "UN/CEFACT CII",
        "XRechnung",
        "CII",
        None,
        "detection_only",
        "https://erechnung-bund.de/",
        "CII",
        True,
        "XML well-formedness only",
    ),
    FormatRegistryEntry(
        "Germany",
        "ZUGFeRD",
        "CII",
        "ZUGFeRD",
        "ZUGFeRD",
        None,
        "detection_only",
        "https://www.ferd-net.de/",
        "CII",
        True,
        "XML well-formedness only",
    ),
    FormatRegistryEntry(
        "France",
        "Factur-X",
        "CII",
        "Factur-X",
        "Factur-X",
        None,
        "detection_only",
        "https://fnfe-mpe.org/factur-x/",
        "CII",
        True,
        "XML well-formedness only",
    ),
    FormatRegistryEntry(
        "Italy",
        "FatturaPA",
        "FatturaPA",
        "FatturaPA",
        "FatturaPA",
        "FPR12/FPA12",
        "detection_only",
        "https://www.fatturapa.gov.it/",
        "FatturaPA",
        False,
        "XML well-formedness only",
    ),
)

PLANNED_COUNTRY_FORMATS = (
    ("Netherlands", "NLCIUS", "SI-UBL"),
    ("Poland", "KSeF", "FA(3)"),
    ("Spain", "Facturae"),
    ("Austria", "ebInterface"),
    ("Romania", "RO e-Factura", "RO_CIUS"),
    ("Denmark", "OIOUBL"),
    ("Norway", "EHF"),
    ("Finland", "Finvoice", "TEAPPSXML"),
    ("Sweden", "Peppol BIS", "Svefaktura"),
    ("Portugal", "CIUS-PT"),
    ("Czechia", "ISDOC"),
    ("Slovenia", "e-SLOG"),
    ("Croatia", "HR CIUS", "eRačun"),
)
