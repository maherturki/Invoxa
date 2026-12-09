from io import BytesIO

from fastapi.testclient import TestClient
from pypdf import PdfReader

from app.core.config import settings
from app.main import app

UBL_INVOICE = b"""<?xml version="1.0" encoding="UTF-8"?>
<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:ID>INV-2026-001</cbc:ID>
 <cbc:IssueDate>2026-12-09</cbc:IssueDate>
 <cbc:DocumentCurrencyCode>EUR</cbc:DocumentCurrencyCode>
 <cac:AccountingSupplierParty><cac:Party><cac:PartyName><cbc:Name>Acme GmbH</cbc:Name></cac:PartyName></cac:Party></cac:AccountingSupplierParty>
 <cac:AccountingCustomerParty><cac:Party><cac:PartyName><cbc:Name>Example SA</cbc:Name></cac:PartyName></cac:Party></cac:AccountingCustomerParty>
 <cac:TaxTotal><cbc:TaxAmount currencyID="EUR">21.00</cbc:TaxAmount></cac:TaxTotal>
 <cac:LegalMonetaryTotal><cbc:TaxExclusiveAmount currencyID="EUR">100.00</cbc:TaxExclusiveAmount><cbc:TaxInclusiveAmount currencyID="EUR">121.00</cbc:TaxInclusiveAmount><cbc:PayableAmount currencyID="EUR">121.00</cbc:PayableAmount></cac:LegalMonetaryTotal>
 <cac:InvoiceLine><cbc:ID>1</cbc:ID><cbc:InvoicedQuantity>2</cbc:InvoicedQuantity><cbc:LineExtensionAmount currencyID="EUR">100.00</cbc:LineExtensionAmount><cac:Item><cbc:Description>Consulting service</cbc:Description></cac:Item><cac:Price><cbc:PriceAmount currencyID="EUR">50.00</cbc:PriceAmount></cac:Price></cac:InvoiceLine>
</Invoice>"""


def test_ubl_conversion_and_pdf() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.xml", UBL_INVOICE, "application/xml")},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["detection"]["recognized_syntax"] is True
        assert body["detection"]["syntax"] == "UBL 2.1"
        assert body["invoice"]["invoice_number"] == "INV-2026-001"
        assert body["invoice"]["lines"][0]["description"] == "Consulting service"
        assert body["validation_status"] == "valid_with_warnings"

        pdf_response = client.post(
            f"/api/conversions/{body['session_id']}/pdf",
            json={"language": "en"},
        )
        assert pdf_response.status_code == 200
        assert pdf_response.headers["content-type"].startswith("application/pdf")
        assert pdf_response.headers["cache-control"].startswith("no-store")
        assert pdf_response.content.startswith(b"%PDF-")
        reader = PdfReader(BytesIO(pdf_response.content))
        pdf_text = reader.pages[0].extract_text()
        assert "INV-2026-001" in pdf_text
        assert "Consulting service" in pdf_text
        assert "100.00 EUR" in pdf_text

        unsupported_language = client.post(
            f"/api/conversions/{body['session_id']}/pdf",
            json={"language": "xx"},
        )
        assert unsupported_language.status_code == 422

        deleted = client.delete(f"/api/conversions/{body['session_id']}")
        assert deleted.status_code == 204
        assert client.get(f"/api/conversions/{body['session_id']}").status_code == 404


def test_malformed_xml_is_parsing_failed() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("broken.xml", b"<Invoice>", "application/xml")},
        )
        assert response.status_code == 200
        assert response.json()["validation_status"] == "parsing_failed"


def test_upload_limit_rejects_oversized_documents() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={
                "file": (
                    "large.xml",
                    b"x" * (settings.max_upload_bytes + 1),
                    "application/xml",
                )
            },
        )
        assert response.status_code == 413
