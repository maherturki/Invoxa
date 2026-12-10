from decimal import Decimal, InvalidOperation
from typing import Protocol

from lxml import etree

from app.normalization.invoice_model import InvoiceModel, UnmappedField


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
                )
            )
