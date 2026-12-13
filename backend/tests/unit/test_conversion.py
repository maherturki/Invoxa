from io import BytesIO

from conftest import read_fixture
from fastapi.testclient import TestClient
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, NameObject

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

CII_INVOICE = b"""<rsm:CrossIndustryInvoice xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100"
 xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100">
 <rsm:ExchangedDocument><ram:ID>CII-API-1</ram:ID></rsm:ExchangedDocument>
 <rsm:SupplyChainTradeTransaction>
  <ram:ApplicableHeaderTradeAgreement><ram:SellerTradeParty><ram:Name>Seller</ram:Name></ram:SellerTradeParty><ram:BuyerTradeParty><ram:Name>Buyer</ram:Name></ram:BuyerTradeParty></ram:ApplicableHeaderTradeAgreement>
  <ram:ApplicableHeaderTradeSettlement><ram:InvoiceCurrencyCode>EUR</ram:InvoiceCurrencyCode><ram:SpecifiedTradeSettlementHeaderMonetarySummation><ram:GrandTotalAmount>1.00</ram:GrandTotalAmount></ram:SpecifiedTradeSettlementHeaderMonetarySummation></ram:ApplicableHeaderTradeSettlement>
 </rsm:SupplyChainTradeTransaction>
</rsm:CrossIndustryInvoice>"""

FATTURAPA_INVOICE = b"""<FatturaElettronica xmlns="http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2" versione="FPA12">
 <FatturaElettronicaHeader/>
 <FatturaElettronicaBody><DatiGenerali><DatiGeneraliDocumento><Numero>FPA-API-1</Numero></DatiGeneraliDocumento></DatiGenerali></FatturaElettronicaBody>
</FatturaElettronica>"""

EBINTERFACE_INVOICE = b"""<Invoice xmlns="http://www.ebinterface.at/schema/6p1/" InvoiceCurrency="EUR">
 <InvoiceNumber>EBI-API-1</InvoiceNumber><Biller/><InvoiceRecipient/>
 <Details/><TotalGrossAmount>1.00</TotalGrossAmount>
</Invoice>"""

FACTURX_CII_INVOICE = CII_INVOICE.replace(
    b"<rsm:ExchangedDocument>",
    (
        b"<rsm:ExchangedDocumentContext>"
        b"<ram:GuidelineSpecifiedDocumentContextParameter>"
        b"<ram:ID>urn:factur-x.eu:1p0:en16931</ram:ID>"
        b"</ram:GuidelineSpecifiedDocumentContextParameter>"
        b"</rsm:ExchangedDocumentContext>"
        b"<rsm:ExchangedDocument>"
    ),
)


def _pdf_with_attachments(
    *attachments: tuple[str, bytes],
    associated: bool = False,
    mime_type: str = "/text#2fxml",
) -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    associated_files = ArrayObject()
    for name, content in attachments:
        embedded_file = writer.add_attachment(name, content)
        if associated:
            embedded_file.associated_file_relationship = NameObject("/Alternative")
            embedded_file.subtype = NameObject(mime_type)
            associated_files.append(embedded_file.pdf_object.indirect_reference)
    if associated:
        writer.root_object[NameObject("/AF")] = associated_files
    stream = BytesIO()
    writer.write(stream)
    return stream.getvalue()


def test_ubl_conversion_and_pdf() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.xml", UBL_INVOICE, "application/xml")},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["detection"]["recognized_syntax"] is True
        assert body["detection"]["hybrid_pdf"] is False
        assert body["detection"]["embedded_xml_detected"] is False
        assert body["detection"]["syntax"] == "UBL"
        assert body["detection"]["profile_resolution"]["status"] == "GENERIC_SYNTAX"
        assert body["detection"]["profile_resolution"]["document_type"] == "Invoice"
        assert body["detection"]["capability_status"] == "PARSING_AND_PDF_TESTED"
        assert body["detection"]["validation_level"] == "NOT_VALIDATED"
        assert (
            body["detection"]["validation_capability"]
            == "SCHEMATRON_VALIDATION_AVAILABLE"
        )
        assert body["invoice"]["invoice_number"] == "INV-2026-001"
        assert body["invoice"]["document_type"] == "invoice"
        assert body["invoice"]["source_document_type_code"] is None
        assert body["invoice"]["lines"][0]["description"] == "Consulting service"
        currency_amount = body["invoice"]["source_currency_amounts"][0]
        assert {
            key: value for key, value in currency_amount.items() if key != "source_path"
        } == {
            "amount_type": "TaxAmount",
            "amount": "21.00",
            "currency": "EUR",
        }
        assert currency_amount["source_path"].endswith("TaxAmount")
        assert body["validation_status"] in {
            "valid_with_warnings",
            "validation_unsupported",
        }
        assert body["validation"]["en16931_status"] == "NOT_APPLICABLE"
        assert body["validation"]["overall_status"] == "UNSUPPORTED"
        assert body["validation"]["xsd_status"] == "UNSUPPORTED"
        assert (
            body["validation"]["artifact_states"]["ubl21-invoice-xsd"]
            == "BLOCKED_LICENSE_REVIEW"
        )
        assert "ubl21-invoice-xsd" not in body["validation"]["executed_artifacts"]
        assert body["findings"][0]["code"] == "VALIDATION_EXECUTED"
        session_response = client.get(f"/api/conversions/{body['session_id']}")
        assert session_response.status_code == 200
        assert (
            session_response.json()["detection"]["profile_resolution"]["status"]
            == "GENERIC_SYNTAX"
        )
        validation_response = client.get(
            f"/api/conversions/{body['session_id']}/validation"
        )
        assert validation_response.status_code == 200
        assert validation_response.json()["artifact_block_reasons"]["ubl21-invoice-xsd"]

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
        body = response.json()
        assert body["validation_status"] == "parsing_failed"
        assert (
            body["detection"]["profile_resolution"]["status"]
            == "UNRECOGNIZED"
        )
        validation_response = client.get(
            f"/api/conversions/{body['session_id']}/validation"
        )
        assert validation_response.status_code == 200
        validation = validation_response.json()
        assert validation["overall_status"] == "UNSUPPORTED"
        assert validation["syntax_status"] == "NOT_RUN"
        assert validation["hybrid_consistency_status"] == "NOT_RUN"
        assert (
            client.delete(f"/api/conversions/{body['session_id']}").status_code == 204
        )


def test_conversion_outcome_distinguishes_complete_and_partial_validation() -> None:
    cases = (
        (
            "cii-invoice.xml",
            read_fixture(
                "official/cii/en16931-cii-example1.xml",
                require_official=True,
            ),
            "valid",
            "PASSED",
        ),
        (
            "ksef-invoice.xml",
            read_fixture(
                "official/ksef/FA3-1-0E-positive.xml",
                require_official=True,
            ),
            "partially_validated",
            "PARTIALLY_VALIDATED",
        ),
    )
    with TestClient(app) as client:
        for filename, xml, expected_outcome, expected_overall in cases:
            response = client.post(
                "/api/conversions",
                files={"file": (filename, xml, "application/xml")},
            )
            assert response.status_code == 200
            body = response.json()
            assert body["validation_status"] == expected_outcome
            assert body["validation"]["overall_status"] == expected_overall
            assert client.delete(
                f"/api/conversions/{body['session_id']}"
            ).status_code == 204


def test_conversion_dispatches_registered_cii_and_national_adapters() -> None:
    with TestClient(app) as client:
        for data, filename, expected_number, adapter in (
            (CII_INVOICE, "cii.xml", "CII-API-1", "cii"),
            (FATTURAPA_INVOICE, "fatturapa.xml", "FPA-API-1", "fatturapa"),
            (EBINTERFACE_INVOICE, "ebinterface.xml", "EBI-API-1", "ebinterface"),
        ):
            response = client.post(
                "/api/conversions",
                files={"file": (filename, data, "application/xml")},
            )
            assert response.status_code == 200
            body = response.json()
            assert body["detection"]["parser_adapter"] == adapter
            assert body["detection"]["successfully_parsed"] is True
            assert body["detection"]["hybrid_pdf"] is False
            assert body["detection"]["embedded_xml_detected"] is False
            if adapter == "cii":
                assert body["detection"]["profile_resolution"]["status"] == (
                    "GENERIC_SYNTAX"
                )
                assert body["validation"]["en16931_status"] == "NOT_APPLICABLE"
                assert body["detection"]["validation_level"] == "NOT_VALIDATED"
            else:
                assert body["detection"]["validation_level"] == "NOT_VALIDATED"
            assert body["invoice"]["invoice_number"] == expected_number


def test_unsupported_ebinterface_version_is_not_parsed() -> None:
    source = b'<Invoice xmlns="http://www.ebinterface.at/schema/6p0/"/>'
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("old.xml", source, "application/xml")},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["validation_status"] == "unsupported_format"
    assert body["detection"]["version"] == "6.0"
    assert body["detection"]["successfully_parsed"] is False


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


def test_upload_rejects_unsupported_extension() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.txt", UBL_INVOICE, "text/plain")},
        )
        assert response.status_code == 415


def test_upload_rejects_pdf_extension_for_xml_content() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.pdf", UBL_INVOICE, "application/pdf")},
        )
        assert response.status_code == 415


def test_upload_rejects_xml_extension_for_pdf_content() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.xml", b"%PDF-1.7\n", "application/xml")},
        )
        assert response.status_code == 415


def test_pdf_conversion_distinguishes_supported_unsupported_and_malformed_files() -> (
    None
):
    supported_pdf = _pdf_with_attachments(("factur-x.xml", FACTURX_CII_INVOICE))
    ordinary_pdf = _pdf_with_attachments()
    malformed_xml_pdf = _pdf_with_attachments(
        ("factur-x.xml", b"<CrossIndustryInvoice")
    )
    unsupported_xml_pdf = _pdf_with_attachments(("invoice.xml", CII_INVOICE))
    ambiguous_pdf = _pdf_with_attachments(
        ("factur-x.xml", FACTURX_CII_INVOICE),
        ("ZUGFeRD-invoice.xml", FACTURX_CII_INVOICE),
    )
    documents = (
        (supported_pdf, None, True, True, True),
        (ordinary_pdf, "unsupported_format", False, False, False),
        (b"%PDF-1.7\nnot a valid PDF", "parsing_failed", False, False, False),
        (malformed_xml_pdf, "parsing_failed", True, True, False),
        (unsupported_xml_pdf, "unsupported_format", True, True, False),
        (ambiguous_pdf, "unsupported_format", True, True, False),
    )

    with TestClient(app) as client:
        for (
            data,
            expected_status,
            expected_hybrid,
            expected_xml,
            expected_parsed,
        ) in documents:
            response = client.post(
                "/api/conversions",
                files={"file": ("invoice.pdf", data, "application/pdf")},
            )
            assert response.status_code == 200
            body = response.json()
            detection = body["detection"]
            if expected_status is None:
                assert body["validation_status"] in {
                    "valid",
                    "valid_with_warnings",
                    "validation_unsupported",
                    "validation_failed",
                }
            else:
                assert body["validation_status"] == expected_status
            assert detection["hybrid_pdf"] is expected_hybrid
            assert detection["pdf_received"] is True
            assert detection["embedded_xml_detected"] is expected_xml
            assert detection["embedded_xml_extracted"] is expected_parsed
            assert detection["pdfa3_status"] == "UNSUPPORTED"
            assert detection["recognized_syntax"] is expected_parsed
            assert detection["successfully_parsed"] is expected_parsed
            if expected_parsed:
                assert detection["format"] == "Factur-X/ZUGFeRD CII"
                assert body["invoice"]["invoice_number"] == "CII-API-1"
            else:
                assert body["invoice"]["invoice_number"] is None
                assert detection["format"] is None
            assert (
                client.delete(f"/api/conversions/{body['session_id']}").status_code
                == 204
            )


def test_facturx_hybrid_consistency_checks_pdf_relationship_and_xml_mime() -> None:
    documents = (
        (
            _pdf_with_attachments(
                ("factur-x.xml", FACTURX_CII_INVOICE),
                associated=True,
            ),
            "PASSED",
            set(),
        ),
        (
            _pdf_with_attachments(("factur-x.xml", FACTURX_CII_INVOICE)),
            "FAILED",
            {"INVOXA-HYBRID-001", "INVOXA-HYBRID-002"},
        ),
        (
            _pdf_with_attachments(
                ("factur-x.xml", FACTURX_CII_INVOICE),
                associated=True,
                mime_type="/application#2fpdf",
            ),
            "FAILED",
            {"INVOXA-HYBRID-002"},
        ),
    )

    with TestClient(app) as client:
        for pdf, expected_status, expected_rule_ids in documents:
            response = client.post(
                "/api/conversions",
                files={"file": ("invoice.pdf", pdf, "application/pdf")},
            )
            assert response.status_code == 200
            body = response.json()
            validation = body["validation"]
            assert validation["hybrid_consistency_status"] == expected_status
            assert validation["facturx_validation_status"] == "UNSUPPORTED"
            assert validation["pdfa3_status"] == "UNSUPPORTED"
            assert {
                finding["rule_id"] for finding in validation["errors"]
            }.intersection(expected_rule_ids) == expected_rule_ids
            assert (
                client.delete(f"/api/conversions/{body['session_id']}").status_code
                == 204
            )


def test_noncanonical_facturx_attachment_parses_and_renders_pdf() -> None:
    hybrid_pdf = _pdf_with_attachments(
        ("invoice_01_RE-202601-7300.xml", FACTURX_CII_INVOICE)
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.pdf", hybrid_pdf, "application/pdf")},
        )
        assert response.status_code == 200
        body = response.json()
        detection = body["detection"]
        assert body["validation_status"] != "unsupported_format"
        assert detection["hybrid_pdf"] is True
        assert detection["embedded_xml_detected"] is True
        assert detection["syntax"] == "UN/CEFACT CII"
        assert detection["format"] == "Factur-X/ZUGFeRD CII"
        assert detection["profile"] == "urn:factur-x.eu:1p0:en16931"
        assert detection["version"] is None
        assert detection["identified_specification"] is True
        assert detection["identified_profile"] is True
        assert detection["successfully_parsed"] is True
        assert detection["profile_resolution"]["status"] == "IDENTIFIED_NOT_IMPLEMENTED"
        assert body["invoice"]["invoice_number"] == "CII-API-1"
        assert body["validation"]["facturx_status"] == "UNSUPPORTED"
        assert body["validation"]["pdfa3_status"] == "UNSUPPORTED"

        pdf_response = client.post(
            f"/api/conversions/{body['session_id']}/pdf",
            json={"language": "en"},
        )
        assert pdf_response.status_code == 200
        assert pdf_response.content.startswith(b"%PDF-")
        rendered_text = PdfReader(BytesIO(pdf_response.content)).pages[0].extract_text()
        assert "CII-API-1" in rendered_text

        assert (
            client.delete(f"/api/conversions/{body['session_id']}").status_code == 204
        )


def test_pdfa3_generation_and_ordinary_pdf_are_available() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.xml", UBL_INVOICE, "application/xml")},
        )
        assert response.status_code == 200
        session_id = response.json()["session_id"]

        ordinary = client.post(
            f"/api/conversions/{session_id}/pdf",
            json={"language": "en", "output_format": "ordinary"},
        )
        assert ordinary.status_code == 200
        assert ordinary.headers["X-Invoxa-PDF-Type"] == "ordinary-readable-pdf"

        pdfa3 = client.post(
            f"/api/conversions/{session_id}/pdf",
            json={"language": "en", "output_format": "pdfa3"},
        )
        assert pdfa3.status_code == 200
        assert pdfa3.headers["X-Invoxa-PDF-Type"] == "pdfa3-with-embedded-xml"
        assert pdfa3.headers["X-Invoxa-PDFA3-Verification"] == "UNSUPPORTED"
        reader = PdfReader(BytesIO(pdfa3.content))
        assert len(reader.attachments) == 1

        assert client.delete(f"/api/conversions/{session_id}").status_code == 204


def test_unknown_facturx_profile_returns_a_specific_unsupported_reason() -> None:
    unsupported_xml = FACTURX_CII_INVOICE.replace(
        b"urn:factur-x.eu:1p0:en16931",
        b"urn:factur-x.eu:9p9:future",
    )
    hybrid_pdf = _pdf_with_attachments(("invoice.xml", unsupported_xml))

    with TestClient(app) as client:
        response = client.post(
            "/api/conversions",
            files={"file": ("invoice.pdf", hybrid_pdf, "application/pdf")},
        )
        assert response.status_code == 200
        body = response.json()
        detection = body["detection"]
        assert body["validation_status"] == "unsupported_format"
        assert detection["hybrid_pdf"] is True
        assert detection["embedded_xml_detected"] is True
        assert detection["syntax"] == "UN/CEFACT CII"
        assert detection["profile"] == "urn:factur-x.eu:9p9:future"
        assert detection["recognized_syntax"] is True
        assert detection["identified_specification"] is True
        assert detection["identified_profile"] is False
        assert detection["successfully_parsed"] is False
        assert any(
            "Unsupported Factur-X/ZUGFeRD version or profile" in reason
            for reason in detection["reasons"]
        )
        assert body["invoice"]["invoice_number"] is None
        assert (
            client.delete(f"/api/conversions/{body['session_id']}").status_code == 204
        )
