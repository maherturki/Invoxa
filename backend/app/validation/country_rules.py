from dataclasses import dataclass

from lxml import etree

from app.validation.models import StageStatus, ValidationFinding

BELGIAN_FAQ_VERSION = "2026-05-06"
BELGIAN_FAQ_SOURCE = (
    "https://einvoice.belgium.be/en/FAQ/specific-questions-about-e-invoicing"
)


@dataclass(frozen=True)
class CountryValidation:
    status: StageStatus
    country: str | None
    scope: str | None
    findings: list[ValidationFinding]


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


def _direct_text(parent: etree._Element | None, name: str) -> str | None:
    node = _direct_child(parent, name)
    if node is None or node.text is None:
        return None
    value = node.text.strip()
    return value or None


def _party_country(root: etree._Element, party_name: str) -> str | None:
    party = _direct_child(root, party_name)
    party = _direct_child(party, "Party")
    address = _direct_child(party, "PostalAddress")
    country = _direct_child(address, "Country")
    return _direct_text(country, "IdentificationCode")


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


def _elements(root: etree._Element, name: str) -> list[etree._Element]:
    return [
        node
        for node in root.iter()
        if isinstance(node.tag, str) and etree.QName(node).localname == name
    ]


def _finding(
    root: etree._Element,
    rule_id: str,
    message: str,
    location: etree._Element | None = None,
) -> ValidationFinding:
    target = location if location is not None else root
    return ValidationFinding(
        rule_id=rule_id,
        severity="error",
        message=message,
        location=target.getroottree().getpath(target),
        source_artifact="Belgian FPS Finance e-invoicing FAQ",
        source_artifact_version=BELGIAN_FAQ_VERSION,
    )


def validate_country_specific_ubl(
    root: etree._Element,
    syntax: str,
) -> CountryValidation:
    document_type = etree.QName(root).localname
    if syntax not in {"UBL", "UN/CEFACT CII"}:
        return CountryValidation("NOT_APPLICABLE", None, None, [])
    if syntax == "UBL" and document_type not in {"Invoice", "CreditNote"}:
        return CountryValidation("NOT_APPLICABLE", None, None, [])
    if syntax == "UN/CEFACT CII" and document_type != "CrossIndustryInvoice":
        return CountryValidation("NOT_APPLICABLE", None, None, [])

    if syntax == "UBL":
        seller_country = _party_country(root, "AccountingSupplierParty")
        buyer_country = _party_country(root, "AccountingCustomerParty")
        customization_id = _direct_text(root, "CustomizationID")
        profile_id = _direct_text(root, "ProfileID")
    else:
        seller_country = _cii_party_country(root, "SellerTradeParty")
        buyer_country = _cii_party_country(root, "BuyerTradeParty")
        customization_id = None
        profile_id = None
    document_type = etree.QName(root).localname
    if (
        seller_country == "GR" or buyer_country == "GR"
    ) and customization_id == (
        "urn:cen.eu:en16931:2017#compliant#"
        "urn:fdc:peppol.eu:2017:poacc:billing:3.0"
    ) and (
        profile_id == "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0"
        or (
            profile_id == "urn:peppol:bis:billing_with_response"
            and document_type == "Invoice"
        )
    ):
        return CountryValidation(
            status="PASSED",
            country="Greece",
            scope=(
                "Greece has no separately established invoice CIUS in this "
                "implementation. The confirmed Greek invoice exchange format is "
                "Peppol BIS Billing 3.0 / EN 16931; myDATA is a separate tax "
                "reporting integration and is not treated as an invoice format."
            ),
            findings=[],
        )

    if seller_country == "GR" or buyer_country == "GR":
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Greece",
            scope=(
                "A Greek party was identified, but the document is not an "
                "confirmed Greek Peppol BIS Billing 3.0 invoice profile."
            ),
            findings=[],
        )

    if (
        seller_country == "RO"
        or buyer_country == "RO"
        or (
            customization_id
            and customization_id.startswith(
                "urn:cen.eu:en16931:2017#compliant#urn:efactura.mfinante.ro:CIUS-RO:"
            )
        )
    ):
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Romania",
            scope=(
                "Romanian UBL RO_CIUS identification is available, but official "
                "redistributable XSD/Schematron/code-list artifacts have not been "
                "pinned or license-cleared for runtime validation."
            ),
            findings=[],
        )

    if seller_country == "HR" or buyer_country == "HR":
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Croatia",
            scope=(
                "Croatian eRačun UBL syntax is recognized only through generic "
                "UBL/Peppol paths. The national Croatian CIUS identifier, KPD "
                "code-list release and redistributable XSD/Schematron package "
                "are not sufficiently pinned or license-cleared."
            ),
            findings=[],
        )
    if seller_country == "BE" and buyer_country == "BE":
        findings: list[ValidationFinding] = []
        document_currency = _direct_text(root, "DocumentCurrencyCode")
        if document_currency and document_currency != "EUR":
            tax_currency = _direct_text(root, "TaxCurrencyCode")
            document_tax_totals = [
                node
                for node in root
                if isinstance(node.tag, str)
                and etree.QName(node).localname == "TaxTotal"
            ]
            has_eur_tax_total = any(
                (amount := _direct_child(total, "TaxAmount")) is not None
                and amount.get("currencyID") == "EUR"
                for total in document_tax_totals
            )
            if tax_currency != "EUR" or not has_eur_tax_total:
                findings.append(
                    _finding(
                        root,
                        "BE-DOMESTIC-VAT-CURRENCY",
                        "A Belgian domestic invoice in a non-EUR document currency "
                        "must state its VAT total in EUR using TaxCurrencyCode and "
                        "a document-level TaxTotal.",
                    )
                )

        reverse_charge_categories = [
            node
            for node in _elements(root, "TaxCategory")
            if _direct_text(node, "ID") == "AE"
        ]
        invoice_note = _direct_text(root, "Note") is not None
        if reverse_charge_categories and not invoice_note:
            for category in reverse_charge_categories:
                if not _direct_text(category, "TaxExemptionReason"):
                    findings.append(
                        _finding(
                            root,
                            "BE-DOMESTIC-REVERSE-CHARGE-NOTE",
                            "A Belgian domestic reverse-charge invoice must carry "
                            "the required VAT clause in an invoice Note or the "
                            "TaxExemptionReason text.",
                            category,
                        )
                    )

        return CountryValidation(
            status="FAILED" if findings else "PASSED",
            country="Belgium",
            scope=(
                "Belgian domestic BE-to-BE invoice checks: EUR VAT total for "
                "foreign-currency documents and VAT clause text for reverse charge."
            ),
            findings=findings,
        )

    if buyer_country == "LU":
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Luxembourg",
            scope=(
                "Luxembourg public procurement requires EN 16931, but the public "
                "contracting context is not identifiable from UBL alone; no "
                "national CIUS or additional invoice-format rule is published."
            ),
            findings=[],
        )

    if seller_country == "LV" or buyer_country == "LV":
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Latvia",
            scope=(
                "Latvia is covered through shared UBL/CII, EN 16931 and Peppol BIS "
                "Billing reuse. No separately established Latvian CIUS, extension "
                "identifier or redistributable national validation package is confirmed."
            ),
            findings=[],
        )

    if seller_country == "SK" or buyer_country == "SK":
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Slovakia",
            scope=(
                "Slovakia is represented through shared UBL/CII and EN 16931/Peppol "
                "reuse. Proposed 2027 domestic implementation rules and any national "
                "release artifacts are not treated as effective, and no speculative "
                "Slovak CIUS profile is claimed."
            ),
            findings=[],
        )

    if seller_country == "IE" or buyer_country == "IE":
        exact_peppol = (
            customization_id
            == "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
            and profile_id
            in {
                "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
                "urn:peppol:bis:billing_with_response",
            }
            and document_type == "Invoice"
        )
        if exact_peppol:
            return CountryValidation(
                status="PASSED",
                country="Ireland",
                scope=(
                    "Irish public-sector Peppol BIS Billing 3.0 reuse is confirmed "
                    "for exact profile identifiers. No domestic B2B mandate or extra "
                    "Irish national CIUS is treated as effective."
                ),
                findings=[],
            )
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Ireland",
            scope=(
                "Irish parties were identified, but exact Peppol BIS Billing 3.0 "
                "public-sector profile identifiers were not confirmed. Future "
                "domestic B2B arrangements are not treated as effective."
            ),
            findings=[],
        )

    if seller_country == "BG" or buyer_country == "BG":
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Bulgaria",
            scope=(
                "Bulgaria reuses shared UBL/CII, EN 16931 and Peppol capabilities "
                "only. No established Bulgarian national CIUS or additional mandatory "
                "domestic B2B profile validation is claimed."
            ),
            findings=[],
        )

    if seller_country == "BE" or buyer_country == "BE":
        return CountryValidation(
            status="NOT_APPLICABLE",
            country="Belgium",
            scope=(
                "Only Belgian domestic BE-to-BE conditions are checked; a "
                "cross-border or non-domestic Belgian VAT context is not inferred."
            ),
            findings=[],
        )

    return CountryValidation("NOT_APPLICABLE", None, None, [])
