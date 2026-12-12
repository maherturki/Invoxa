from decimal import Decimal, InvalidOperation
from typing import Protocol

from lxml import etree

from app.normalization.invoice_model import (
    DocumentType,
    InvoiceModel,
    UnmappedField,
)


class InvoiceParser(Protocol):
    def __call__(self, root: etree._Element) -> InvoiceModel: ...


def decimal_or_none(value: str | None) -> Decimal | None:
    if value is None:
        return None

    try:
        return Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        return None


def children(parent: etree._Element | None, name: str) -> list[etree._Element]:
    if parent is None:
        return []
    return [
        node
        for node in parent
        if isinstance(node.tag, str) and etree.QName(node).localname == name
    ]


def child(parent: etree._Element | None, name: str) -> etree._Element | None:
    if parent is None:
        return None
    return next(iter(children(parent, name)), None)


def node_text(node: etree._Element | None) -> str | None:
    if node is None or node.text is None or not node.text.strip():
        return None
    return node.text


def text_child(parent: etree._Element | None, name: str) -> str | None:
    return node_text(child(parent, name))


def text_path(parent: etree._Element | None, *names: str) -> str | None:
    current = parent
    for name in names[:-1]:
        current = child(current, name)
        if current is None:
            return None
    return text_child(current, names[-1]) if names else None


def attribute(node: etree._Element | None, name: str) -> str | None:
    if node is None:
        return None
    value = node.get(name)
    return value if value and value.strip() else None


def xml_value(node: etree._Element) -> str:
    return etree.tostring(node, encoding="unicode", with_tail=False)


def untdid_document_type(code: str | None) -> DocumentType:
    return {
        "325": "proforma",
        "380": "invoice",
        "381": "credit_note",
        "383": "debit_note",
        "384": "correction",
        "386": "advance",
        "389": "self_billed",
    }.get((code or "").strip(), "unknown")


def fatturapa_document_type(code: str | None) -> DocumentType:
    normalized = (code or "").strip().upper()
    return {
        "TD01": "invoice",
        "TD02": "advance",
        "TD03": "advance",
        "TD04": "credit_note",
        "TD05": "debit_note",
        "TD06": "invoice",
        "TD16": "invoice",
        "TD17": "self_billed",
        "TD18": "invoice",
        "TD19": "self_billed",
        "TD20": "self_billed",
        "TD21": "self_billed",
        "TD22": "other",
        "TD23": "other",
        "TD24": "invoice",
        "TD25": "invoice",
        "TD26": "invoice",
        "TD27": "invoice",
        "TD28": "invoice",
        "TD29": "other",
    }.get(normalized, "unknown")


def ksef_document_type(code: str | None) -> DocumentType:
    normalized = (code or "").strip().upper()
    if normalized in {"KOR", "KOR_ZAL", "KOR_ROZ"}:
        return "correction"
    if normalized in {"VAT", "UPR"}:
        return "invoice"
    if normalized == "ZAL":
        return "advance"
    if normalized == "ROZ":
        return "invoice"
    return "unknown"


def ebinterface_document_type(code: str | None) -> DocumentType:
    normalized = (code or "").strip().lower().replace("-", "_").replace(" ", "_")
    if normalized in {"invoice", "commercial_invoice"}:
        return "invoice"
    if normalized in {"credit_note", "creditnote"}:
        return "credit_note"
    if normalized in {"debit_note", "debitnote"}:
        return "debit_note"
    if normalized in {"cancellation", "cancelled_invoice"}:
        return "cancellation"
    if normalized in {"correction", "corrective_invoice"}:
        return "correction"
    if normalized in {"proforma", "pro_forma"}:
        return "proforma"
    if normalized in {"advance", "advance_invoice"}:
        return "advance"
    return "unknown"


def append_unmapped(
    target: list[UnmappedField],
    parent: etree._Element | None,
    names: tuple[str, ...],
) -> None:
    for name in names:
        for node in children(parent, name) if parent is not None else []:
            target.append(
                UnmappedField(
                    label=name,
                    value=xml_value(node),
                    source_path=node.getroottree().getpath(node),
                    context={
                        "parent": etree.QName(parent).localname,
                        "namespace": etree.QName(parent).namespace or "",
                    },
                )
            )
