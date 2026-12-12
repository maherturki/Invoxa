from dataclasses import dataclass

from lxml import etree

PEPPOL_CUSTOMIZATION_ID = (
    "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
)
PEPPOL_CUSTOMIZATION_PREFIX = (
    "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:"
)
PEPPOL_PROFILE_IDS = {
    "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0",
    "urn:peppol:bis:billing_with_response",
}
PEPPOL_PROFILE_02 = "urn:peppol:bis:billing_with_response"


@dataclass(frozen=True)
class PeppolProfile:
    profile_id: str
    document_type: str


def _direct_text(parent: etree._Element, name: str) -> str | None:
    for node in parent:
        if isinstance(node.tag, str) and etree.QName(node).localname == name:
            if node.text and node.text.strip():
                return node.text.strip()
    return None


def identify_peppol_profile(
    root: etree._Element,
    syntax: str,
) -> PeppolProfile | None:
    document_type = etree.QName(root).localname
    if (
        syntax != "UBL"
        or document_type not in {"Invoice", "CreditNote"}
        or _direct_text(root, "CustomizationID") != PEPPOL_CUSTOMIZATION_ID
    ):
        return None

    profile_id = _direct_text(root, "ProfileID")
    if profile_id not in PEPPOL_PROFILE_IDS:
        return None
    if document_type == "CreditNote" and profile_id == PEPPOL_PROFILE_02:
        return None
    return PeppolProfile(profile_id=profile_id, document_type=document_type)
