from lxml import etree


def decimal_or_none(value: str | None):
    if value is None:
        return None
    from decimal import Decimal, InvalidOperation

    try:
        return Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        return None


def first(root: etree._Element, paths: tuple[str, ...]) -> str | None:
    for path in paths:
        result = root.xpath(path)
        if result:
            value = result[0].text if hasattr(result[0], "text") else str(result[0])
            if value is not None:
                return value.strip()
    return None


def local_xpath(root: etree._Element, local_name: str) -> list[etree._Element]:
    return root.xpath(f"//*[local-name()='{local_name}']")
