from decimal import Decimal
from io import BytesIO

import pytest
from conftest import read_fixture
from lxml import etree
from pypdf import PdfWriter
from pypdf.generic import ArrayObject, NameObject

from app.detection.detector import detect_invoice, parse_xml_secure
from app.formats.cii import parse_cii
from app.formats.ebinterface import parse_ebinterface
from app.formats.eslog import parse_eslog
from app.formats.facturae import parse_facturae
from app.formats.fatturapa import parse_fatturapa
from app.formats.finvoice import parse_finvoice
from app.formats.isdoc import parse_isdoc
from app.formats.ksef import parse_ksef
from app.formats.ubl import parse_ubl

pytestmark = pytest.mark.parser

UBL_GENERIC = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:ID>INV-1</cbc:ID><cbc:Note>Germany Peppol XRechnung</cbc:Note>
 <cac:AccountingSupplierParty><cac:Party><cac:PartyName>
  <cbc:Name>Seller</cbc:Name></cac:PartyName></cac:Party></cac:AccountingSupplierParty>
 <cac:AccountingCustomerParty><cac:Party><cac:PartyName>
  <cbc:Name>Buyer</cbc:Name></cac:PartyName></cac:Party></cac:AccountingCustomerParty>
</Invoice>"""

UBL_PEPPOL = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0</cbc:CustomizationID>
 <cbc:ProfileID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</cbc:ProfileID>
</Invoice>"""

CII_INVOICE = """<rsm:CrossIndustryInvoice
 xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100"
 xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100"
 xmlns:udt="urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100">
 <rsm:ExchangedDocument><ram:ID>CII-001</ram:ID><ram:TypeCode>380</ram:TypeCode>
  <ram:IssueDateTime><udt:DateTimeString format="102">20261209</udt:DateTimeString></ram:IssueDateTime>
  <ram:IncludedNote><ram:Content>Source note</ram:Content></ram:IncludedNote>
 </rsm:ExchangedDocument>
 <rsm:SupplyChainTradeTransaction>
  <ram:IncludedSupplyChainTradeLineItem>
   <ram:AssociatedDocumentLineDocument><ram:LineID>1</ram:LineID></ram:AssociatedDocumentLineDocument>
   <ram:SpecifiedTradeProduct><ram:Name>Café</ram:Name><ram:SellerAssignedID>SKU-01</ram:SellerAssignedID></ram:SpecifiedTradeProduct>
   <ram:SpecifiedLineTradeAgreement><ram:NetPriceProductTradePrice><ram:ChargeAmount>12.3400</ram:ChargeAmount></ram:NetPriceProductTradePrice></ram:SpecifiedLineTradeAgreement>
   <ram:SpecifiedLineTradeDelivery><ram:BilledQuantity unitCode="C62">2</ram:BilledQuantity></ram:SpecifiedLineTradeDelivery>
   <ram:SpecifiedLineTradeSettlement>
    <ram:ApplicableTradeTax><ram:CategoryCode>S</ram:CategoryCode><ram:RateApplicablePercent>20</ram:RateApplicablePercent><ram:CalculatedAmount>4.936</ram:CalculatedAmount></ram:ApplicableTradeTax>
    <ram:SpecifiedTradeSettlementLineMonetarySummation><ram:LineTotalAmount>24.6800</ram:LineTotalAmount></ram:SpecifiedTradeSettlementLineMonetarySummation>
    <ram:SpecifiedTradeAllowanceCharge><ram:ChargeIndicator><udt:Indicator>false</udt:Indicator></ram:ChargeIndicator><ram:ActualAmount>1.00</ram:ActualAmount><ram:Reason>Discount</ram:Reason></ram:SpecifiedTradeAllowanceCharge>
   </ram:SpecifiedLineTradeSettlement>
  </ram:IncludedSupplyChainTradeLineItem>
  <ram:ApplicableHeaderTradeAgreement>
   <ram:SellerTradeParty><ram:Name>Seller</ram:Name><ram:PostalTradeAddress><ram:LineOne>First Street</ram:LineOne><ram:CountryID>AT</ram:CountryID></ram:PostalTradeAddress><ram:SpecifiedTaxRegistration><ram:ID schemeID="VA">ATU123</ram:ID></ram:SpecifiedTaxRegistration></ram:SellerTradeParty>
   <ram:BuyerTradeParty><ram:Name>Buyer</ram:Name><ram:PostalTradeAddress><ram:LineOne>Second Street</ram:LineOne></ram:PostalTradeAddress></ram:BuyerTradeParty>
   <ram:BuyerOrderReferencedDocument><ram:IssuerAssignedID>PO-1</ram:IssuerAssignedID></ram:BuyerOrderReferencedDocument>
  </ram:ApplicableHeaderTradeAgreement>
  <ram:ApplicableHeaderTradeDelivery><ram:ShipToTradeParty><ram:Name>Delivery destination</ram:Name></ram:ShipToTradeParty></ram:ApplicableHeaderTradeDelivery>
  <ram:ApplicableHeaderTradeSettlement>
   <ram:InvoiceCurrencyCode>EUR</ram:InvoiceCurrencyCode>
   <ram:SpecifiedTradeSettlementPaymentMeans><ram:PayeePartyCreditorFinancialAccount><ram:IBANID>AT123</ram:IBANID></ram:PayeePartyCreditorFinancialAccount><ram:PaymentReference>PAY-1</ram:PaymentReference></ram:SpecifiedTradeSettlementPaymentMeans>
   <ram:SpecifiedTradePaymentTerms><ram:Description>Net 30</ram:Description><ram:DueDateDateTime><udt:DateTimeString format="102">20270108</udt:DateTimeString></ram:DueDateDateTime></ram:SpecifiedTradePaymentTerms>
   <ram:ApplicableTradeTax><ram:CategoryCode>S</ram:CategoryCode><ram:RateApplicablePercent>20</ram:RateApplicablePercent><ram:BasisAmount>24.68</ram:BasisAmount><ram:CalculatedAmount>4.936</ram:CalculatedAmount></ram:ApplicableTradeTax>
   <ram:SpecifiedTradeSettlementHeaderMonetarySummation><ram:TaxBasisTotalAmount>24.6800</ram:TaxBasisTotalAmount><ram:TaxTotalAmount>4.936</ram:TaxTotalAmount><ram:GrandTotalAmount>29.6160</ram:GrandTotalAmount><ram:DuePayableAmount>29.6160</ram:DuePayableAmount></ram:SpecifiedTradeSettlementHeaderMonetarySummation>
  </ram:ApplicableHeaderTradeSettlement>
 </rsm:SupplyChainTradeTransaction>
</rsm:CrossIndustryInvoice>""".encode("utf-8")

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

FATTURAPA_INVOICE = b"""<FatturaElettronica xmlns="http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2" versione="FPR12">
 <FatturaElettronicaHeader>
  <CedentePrestatore><DatiAnagrafici><IdFiscaleIVA><IdCodice>IT123</IdCodice></IdFiscaleIVA><Anagrafica><Denominazione>Seller Italia</Denominazione></Anagrafica></DatiAnagrafici><Sede><Indirizzo>Via Uno</Indirizzo><CAP>00100</CAP><Comune>Roma</Comune><Nazione>IT</Nazione></Sede></CedentePrestatore>
  <CessionarioCommittente><DatiAnagrafici><Anagrafica><Denominazione>Buyer Italia</Denominazione></Anagrafica></DatiAnagrafici><Sede><Indirizzo>Via Due</Indirizzo><Nazione>IT</Nazione></Sede></CessionarioCommittente>
 </FatturaElettronicaHeader>
 <FatturaElettronicaBody>
  <DatiGenerali><DatiGeneraliDocumento><TipoDocumento> TD01 </TipoDocumento><Divisa>EUR</Divisa><Data>2026-12-09</Data><Numero>IT-001</Numero><ImportoTotaleDocumento>29.6160</ImportoTotaleDocumento><Causale>Source note</Causale></DatiGeneraliDocumento><DatiOrdineAcquisto><IdDocumento>PO-IT-1</IdDocumento></DatiOrdineAcquisto></DatiGenerali>
  <DatiBeniServizi>
   <DettaglioLinee><NumeroLinea>1</NumeroLinea><Descrizione>Servizio</Descrizione><Quantita>2.0000</Quantita><UnitaMisura>EA</UnitaMisura><PrezzoUnitario>12.3400</PrezzoUnitario><PrezzoTotale>24.6800</PrezzoTotale><AliquotaIVA>20.00</AliquotaIVA><CodiceArticolo><CodiceTipo>SKU</CodiceTipo><CodiceValore>AB-1</CodiceValore></CodiceArticolo><ScontoMaggiorazione><Tipo>SC</Tipo><Importo>1.00</Importo></ScontoMaggiorazione><AltriDatiGestionali><TipoDato>REF</TipoDato><RiferimentoTesto>Original custom value</RiferimentoTesto></AltriDatiGestionali></DettaglioLinee>
   <DatiRiepilogo><AliquotaIVA>20.00</AliquotaIVA><ImponibileImporto>24.6800</ImponibileImporto><Imposta>4.9360</Imposta></DatiRiepilogo>
  </DatiBeniServizi>
  <DatiPagamento><CondizioniPagamento>TP02</CondizioniPagamento><DettaglioPagamento><ModalitaPagamento>MP05</ModalitaPagamento><DataScadenzaPagamento>2027-01-08</DataScadenzaPagamento><IBAN>IT123</IBAN><BIC>BANKIT</BIC><RiferimentoPagamento>REF-IT</RiferimentoPagamento></DettaglioPagamento></DatiPagamento>
  <Allegati><Allegato><NomeAttachment>terms.pdf</NomeAttachment><DescrizioneAttachment>Contract terms</DescrizioneAttachment></Allegato></Allegati>
 </FatturaElettronicaBody>
</FatturaElettronica>"""

EBINTERFACE_INVOICE = """<Invoice xmlns="http://www.ebinterface.at/schema/6p1/" InvoiceCurrency="EUR" DocumentType="Invoice" DocumentTitle="Test invoice" GeneratingSystem="Test system" Language="de">
 <InvoiceNumber>AT-001</InvoiceNumber><InvoiceDate>2026-12-09</InvoiceDate>
 <Biller><VATIdentificationNumber>ATU123</VATIdentificationNumber><Address><Name>Seller Austria</Name><Street>Main Street</Street><Town>Wien</Town><ZIP>1010</ZIP><Country CountryCode="AT"/></Address></Biller>
 <InvoiceRecipient><VATIdentificationNumber>ATU456</VATIdentificationNumber><Address><Name>Buyer Austria</Name></Address></InvoiceRecipient>
 <Details><ItemList><ListLineItem><PositionNumber>1</PositionNumber><Description>International café</Description><Quantity Unit="C62">2</Quantity><UnitPrice BaseQuantity="1">12.3400</UnitPrice><LineItemAmount>24.6800</LineItemAmount><TaxItem><TaxableAmount>24.6800</TaxableAmount><TaxPercent TaxCategoryCode="S">20</TaxPercent><TaxAmount>4.936</TaxAmount><Comment>Source tax comment</Comment></TaxItem><ArticleNumber ArticleNumberType="EAN">900123</ArticleNumber><AdditionalInformation>Unmodeled line data</AdditionalInformation></ListLineItem></ItemList></Details>
 <Tax><TaxItem><TaxPercent TaxCategoryCode="S">20</TaxPercent><TaxableAmount>24.6800</TaxableAmount><TaxAmount>4.936</TaxAmount></TaxItem></Tax>
 <PaymentMethod><UniversalBankTransaction><PaymentReference>AT-REF</PaymentReference><BeneficiaryAccount><IBAN>AT123</IBAN><BIC>BKAUATWW</BIC></BeneficiaryAccount></UniversalBankTransaction></PaymentMethod>
 <TotalGrossAmount>29.6160</TotalGrossAmount><PrepaidAmount>0.00</PrepaidAmount><PayableAmount>29.6160</PayableAmount>
 <AdditionalInformation><Information>Original extra content</Information></AdditionalInformation>
</Invoice>""".encode("utf-8")


@pytest.mark.detection
@pytest.mark.parametrize(
    ("customization_id", "country", "format_name", "specification"),
    [
        ("urn:www.nesubl.eu:profiles:profile5:ver2.0", "Denmark", "OIOUBL", "OIOUBL"),
        ("urn:fdc:difi.no:2017:ehf:billing:3.0", "Norway", "EHF", "EHF / Peppol BIS"),
        ("urn:cen.eu:en16931:2017#compliant#urn:cius-pt", "Portugal", "CIUS-PT", "CIUS-PT"),
        ("urn:cen.eu:en16931:2017#compliant#urn:hr:cius", "Croatia", "HR CIUS / eRačun", "Croatian CIUS"),
        ("urn:sfti:documents:BasicInvoice:1:0", "Sweden", "Svefaktura", "Svefaktura"),
    ],
)
def test_exact_ubl_national_profiles_are_detected_with_partial_support(
    customization_id: str,
    country: str,
    format_name: str,
    specification: str,
) -> None:
    source = (
        '<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2" '
        'xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">'
        f"<cbc:CustomizationID>{customization_id}</cbc:CustomizationID>"
        "<cbc:ID>NAT-001</cbc:ID>"
        "</Invoice>"
    ).encode("utf-8")
    detection, _ = detect_invoice(source)
    assert detection.country == country
    assert detection.format == format_name
    assert detection.specification == specification
    assert detection.parser_adapter == "ubl"
    assert detection.capability_status == "partially_supported"


@pytest.mark.detection
def test_teappsxml_root_is_detected_separately() -> None:
    source = b"<TEAPPSXML><InvoiceDetails><InvoiceNumber>T-1</InvoiceNumber></InvoiceDetails></TEAPPSXML>"
    detection, _ = detect_invoice(source)
    assert detection.format == "TEAPPSXML"
    assert detection.country == "Finland"
    assert detection.parser_adapter == "finvoice"
    assert detection.capability_status == "partially_supported"


@pytest.mark.normalized_model
def test_finvoice_parser_normalizes_and_preserves_source() -> None:
    source = """<Finvoice xmlns="urn:finvoice">
      <MessageDetails><MessageIdentifier>INV-FIN-1</MessageIdentifier></MessageDetails>
      <SellerPartyDetails><SellerOrganisationName>Seller Finland</SellerOrganisationName>
        <SellerPostalAddressDetails><SellerStreetName>Helsinki Street</SellerStreetName><SellerTownName>Helsinki</SellerTownName><CountryCode>FI</CountryCode></SellerPostalAddressDetails>
      </SellerPartyDetails>
      <BuyerPartyDetails><BuyerOrganisationName>Buyer Finland</BuyerOrganisationName></BuyerPartyDetails>
      <InvoiceDetails><InvoiceNumber>INV-FIN-1</InvoiceNumber><InvoiceDate>2026-12-10</InvoiceDate><InvoiceDueDate>2027-01-10</InvoiceDueDate><InvoiceCurrencyCode>EUR</InvoiceCurrencyCode></InvoiceDetails>
      <InvoiceRow><RowIdentifier>1</RowIdentifier><ArticleName>Café service</ArticleName><InvoicedQuantity>2</InvoicedQuantity><UnitCode>kpl</UnitCode><UnitPriceAmount>12.3400</UnitPriceAmount><RowVatExcludedAmount>24.6800</RowVatExcludedAmount><RowVatRatePercent>24</RowVatRatePercent></InvoiceRow>
      <InvoiceTotals><InvoiceTotalVatExcludedAmount>24.6800</InvoiceTotalVatExcludedAmount><InvoiceTotalVatAmount>5.9232</InvoiceTotalVatAmount><InvoiceTotalVatIncludedAmount>30.6032</InvoiceTotalVatIncludedAmount></InvoiceTotals>
      <PaymentDetails><PaymentAccountIdentifier>FI123</PaymentAccountIdentifier><PaymentReferenceIdentifier>PAY-FIN</PaymentReferenceIdentifier></PaymentDetails>
    </Finvoice>""".encode("utf-8")
    detection, xml = detect_invoice(source)
    invoice = parse_finvoice(parse_xml_secure(xml))
    assert detection.format == "Finvoice"
    assert detection.capability_status == "partially_supported"
    assert invoice.invoice_number == "INV-FIN-1"
    assert invoice.seller.name == "Seller Finland"
    assert invoice.lines[0].description == "Café service"
    assert invoice.lines[0].unit_price == Decimal("12.3400")
    assert invoice.totals.gross_amount == Decimal("30.6032")
    assert invoice.payment.iban == "FI123"


@pytest.mark.detection
def test_ubl_detection_uses_profile_identifiers_not_invoice_text() -> None:
    generic, _ = detect_invoice(UBL_GENERIC)
    peppol, _ = detect_invoice(UBL_PEPPOL)

    assert generic.format == "UBL XML"
    assert generic.country is None
    assert generic.profile is None
    assert generic.version is None
    assert generic.parser_adapter == "ubl"
    assert peppol.specification == "Peppol BIS Billing"
    assert peppol.version == "3.0"
    assert peppol.identified_profile is True
    assert peppol.capability_status == "PARTIALLY_SUPPORTED"


@pytest.mark.detection
def test_peppol_profile02_invoice_is_detected_but_creditnote_profile02_is_not() -> None:
    invoice_source = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0</cbc:CustomizationID>
 <cbc:ProfileID>urn:peppol:bis:billing_with_response</cbc:ProfileID>
</Invoice>"""
    creditnote_source = b"""<CreditNote xmlns="urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0</cbc:CustomizationID>
 <cbc:ProfileID>urn:peppol:bis:billing_with_response</cbc:ProfileID>
</CreditNote>"""

    invoice, _ = detect_invoice(invoice_source)
    creditnote, _ = detect_invoice(creditnote_source)

    assert invoice.specification == "Peppol BIS Billing"
    assert (
        invoice.profile
        == "urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0"
    )
    assert creditnote.specification != "Peppol BIS Billing"


@pytest.mark.normalized_model
def test_cii_parser_scopes_values_and_preserves_source_precision() -> None:
    invoice = parse_cii(parse_xml_secure(CII_INVOICE))

    assert invoice.invoice_number == "CII-001"
    assert invoice.issue_date == "20261209"
    assert invoice.due_date == "20270108"
    assert invoice.seller.name == "Seller"
    assert invoice.seller.address_lines == ["First Street"]
    assert invoice.seller.country_code == "AT"
    assert invoice.seller.vat_id == "ATU123"
    assert invoice.buyer.name == "Buyer"
    assert invoice.lines[0].description == "Café"
    assert invoice.lines[0].unit_price == Decimal("12.3400")
    assert invoice.lines[0].net_amount == Decimal("24.6800")
    assert invoice.payment.iban == "AT123"
    assert invoice.payment.reference == "PAY-1"
    assert invoice.payments[0].iban == "AT123"
    assert invoice.adjustments[0].kind == "discount"
    assert invoice.totals.gross_amount == Decimal("29.6160")
    assert invoice.delivery is not None
    assert invoice.delivery.name == "Delivery destination"


@pytest.mark.normalized_model
def test_fatturapa_parser_preserves_party_line_and_extra_values() -> None:
    detection, _ = detect_invoice(FATTURAPA_INVOICE)
    invoice = parse_fatturapa(parse_xml_secure(FATTURAPA_INVOICE))

    assert detection.profile == "FPR12"
    assert detection.version == "1.2"
    assert invoice.invoice_number == "IT-001"
    assert invoice.invoice_type == " TD01 "
    assert invoice.seller.name == "Seller Italia"
    assert invoice.seller.vat_id == "IT123"
    assert invoice.buyer.name == "Buyer Italia"
    assert invoice.purchase_order == "PO-IT-1"
    assert invoice.lines[0].unit_price == Decimal("12.3400")
    assert invoice.lines[0].product_identifiers == ["SKU:AB-1"]
    assert invoice.adjustments[0].amount == Decimal("1.00")
    assert invoice.taxes[0].tax_amount == Decimal("4.9360")
    assert invoice.payment.iban == "IT123"
    assert invoice.due_date == "2027-01-08"
    assert invoice.supporting_documents[0].identifier == "terms.pdf"
    assert any(
        "Original custom value" in field.value for field in invoice.unmapped_fields
    )


@pytest.mark.normalized_model
def test_fatturapa_maps_tax_payments_withholding_and_preserves_unknown_fields() -> None:
    source = FATTURAPA_INVOICE.replace(
        b"<Numero>IT-001</Numero>",
        b"<Numero>IT-001</Numero>"
        b"<DatiRitenuta><TipoRitenuta>RT01</TipoRitenuta>"
        b"<ImportoRitenuta>2.00</ImportoRitenuta>"
        b"<AliquotaRitenuta>20.00</AliquotaRitenuta>"
        b"<CausalePagamento>A</CausalePagamento></DatiRitenuta>"
        b"<CampoSconosciuto>Valore originale</CampoSconosciuto>",
    ).replace(
        b"</DatiBeniServizi>",
        b"<DettaglioLinee><NumeroLinea>2</NumeroLinea><Descrizione>Second line</Descrizione>"
        b"<Quantita>1.000</Quantita><PrezzoUnitario>5.00</PrezzoUnitario>"
        b"<PrezzoTotale>5.00</PrezzoTotale><AliquotaIVA>10.00</AliquotaIVA>"
        b"<ScontoMaggiorazione><Tipo>MG</Tipo><Percentuale>5.00</Percentuale>"
        b"<Importo>0.25</Importo></ScontoMaggiorazione></DettaglioLinee>"
        b"<DatiRiepilogo><AliquotaIVA>10.00</AliquotaIVA>"
        b"<ImponibileImporto>5.00</ImponibileImporto><Imposta>0.50</Imposta>"
        b"</DatiRiepilogo><DatiRiepilogo><Natura>N2.2</Natura><AliquotaIVA>0.00</AliquotaIVA>"
        b"<ImponibileImporto>3.00</ImponibileImporto><Imposta>0.00</Imposta>"
        b"</DatiRiepilogo></DatiBeniServizi>",
    ).replace(
        b"<DataScadenzaPagamento>2027-01-08</DataScadenzaPagamento>",
        b"<DataScadenzaPagamento>2027-01-08</DataScadenzaPagamento>"
        b"<ImportoPagamento>29.6160</ImportoPagamento>",
    ).replace(
        b"</DatiGenerali>",
        b"<DatiFattureCollegate><IdDocumento>INV-ORIGINAL</IdDocumento>"
        b"<Data>2026-01-01</Data></DatiFattureCollegate></DatiGenerali>",
    )
    invoice = parse_fatturapa(parse_xml_secure(source))

    assert len(invoice.taxes) == 3
    assert [tax.tax_rate for tax in invoice.taxes] == [
        Decimal("20.00"),
        Decimal("10.00"),
        Decimal("0.00"),
    ]
    assert invoice.taxes[2].category == "N2.2"
    assert invoice.totals.net_amount == Decimal("32.6800")
    assert invoice.totals.tax_amount == Decimal("5.4360")
    assert invoice.payments[0].method_code == "MP05"
    assert invoice.payments[0].condition_code == "TP02"
    assert invoice.payments[0].amount == Decimal("29.6160")
    assert invoice.withholdings[0].type_code == "RT01"
    assert invoice.withholdings[0].rate == Decimal("20.00")
    assert invoice.withholdings[0].payment_reason_code == "A"
    assert invoice.preceding_invoice_references[0].identifier == "INV-ORIGINAL"
    assert any("Valore originale" in field.value for field in invoice.unmapped_fields)
    assert invoice.adjustments[-1].kind == "charge"
    assert invoice.adjustments[-1].percentage == Decimal("5.00")


@pytest.mark.detection
def test_fatturapa_fpa12_and_fpr12_are_distinct_values_in_one_namespace() -> None:
    namespace = "http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2"
    for filename, expected_profile in (
        ("IT01234567890_FPA01.xml", "FPA12"),
        ("IT01234567890_FPR01.xml", "FPR12"),
    ):
        detection, xml = detect_invoice(
            read_fixture(f"official/fatturapa/{filename}", require_official=True)
        )
        root = parse_xml_secure(xml)

        assert detection.profile == expected_profile
        assert etree.QName(root).namespace == namespace


@pytest.mark.normalized_model
def test_ebinterface_61_parser_and_detection_retain_unmapped_content() -> None:
    detection, _ = detect_invoice(EBINTERFACE_INVOICE)
    invoice = parse_ebinterface(parse_xml_secure(EBINTERFACE_INVOICE))

    assert detection.format == "ebInterface"
    assert detection.version == "6.1"
    assert detection.parser_adapter == "ebinterface"
    assert invoice.invoice_number == "AT-001"
    assert invoice.document_title == "Test invoice"
    assert invoice.seller.name == "Seller Austria"
    assert invoice.seller.country_code == "AT"
    assert invoice.lines[0].description == "International café"
    assert invoice.lines[0].unit_price == Decimal("12.3400")
    assert invoice.lines[0].tax_rate == Decimal("20")
    assert invoice.taxes[0].taxable_amount == Decimal("24.6800")
    assert invoice.payment.iban == "AT123"
    assert invoice.totals.amount_due == Decimal("29.6160")
    assert any(
        field.label == "AdditionalInformation" for field in invoice.unmapped_fields
    )
    additional_information = next(
        field
        for field in invoice.unmapped_fields
        if field.label == "AdditionalInformation"
    )
    assert additional_information.context["parent"] == "Invoice"
    assert additional_information.context["namespace"] == (
        "http://www.ebinterface.at/schema/6p1/"
    )
    assert any(
        field.label == "UnitPrice.BaseQuantity" for field in invoice.unmapped_fields
    )
    assert any(field.label == "PrepaidAmount" for field in invoice.unmapped_fields)


@pytest.mark.detection
def test_ebinterface_older_version_is_recognized_but_not_dispatched() -> None:
    source = b'<Invoice xmlns="http://www.ebinterface.at/schema/6p0/"/>'
    detection, _ = detect_invoice(source)

    assert detection.recognized_syntax is True
    assert detection.version == "6.0"
    assert detection.parser_adapter is None
    assert detection.capability_status == "NOT_SUPPORTED"


def test_xml_parser_does_not_resolve_external_entities() -> None:
    source = b"""<!DOCTYPE Invoice [<!ENTITY external SYSTEM "http://127.0.0.1:9/private">]>
    <Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
      xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
      <cbc:Note>&external;</cbc:Note>
    </Invoice>"""
    root = parse_xml_secure(source)

    assert root[0].text is None


@pytest.mark.parametrize(
    ("relative_path", "expected_adapter", "expected_format"),
    [
        (
            "ubl/en16931-ubl-example1.xml",
            "ubl",
            "EN 16931 UBL",
        ),
        (
            "cii/en16931-cii-example1.xml",
            "cii",
            "EN 16931 CII",
        ),
        (
            "fatturapa/IT01234567890_FPA01.xml",
            "fatturapa",
            "FatturaPA",
        ),
        (
            "fatturapa/IT01234567890_FPA02.xml",
            "fatturapa",
            "FatturaPA",
        ),
        (
            "fatturapa/IT01234567890_FPR01.xml",
            "fatturapa",
            "FatturaPA",
        ),
        (
            "fatturapa/IT01234567890_FPR02.xml",
            "fatturapa",
            "FatturaPA",
        ),
    ],
)
@pytest.mark.detection
def test_official_european_fixture_detection_and_parsing(
    relative_path: str,
    expected_adapter: str,
    expected_format: str,
) -> None:
    data = read_fixture(
        f"official/{relative_path}",
        require_official=True,
    )
    detection, xml = detect_invoice(data)

    assert detection.format == expected_format
    assert detection.parser_adapter == expected_adapter
    assert detection.recognized_syntax is True
    assert detection.successfully_parsed is False

    if expected_adapter == "ubl":
        invoice = parse_ubl(parse_xml_secure(xml))
        assert invoice.invoice_number
        assert len(invoice.lines) == 20
        assert len(invoice.taxes) == 2
    elif expected_adapter == "cii":
        invoice = parse_cii(parse_xml_secure(xml))
        assert invoice.invoice_number == "TOSL108"
        assert len(invoice.lines) == 5
        assert len(invoice.taxes) == 3
    else:
        invoice = parse_fatturapa(parse_xml_secure(xml))
        assert invoice.invoice_number
        assert invoice.lines


def _cii_with_guideline(guideline_id: str) -> bytes:
    return CII_INVOICE.replace(
        b"<rsm:ExchangedDocument>",
        (
            b"<rsm:ExchangedDocumentContext>"
            + b"<ram:GuidelineSpecifiedDocumentContextParameter>"
            + f"<ram:ID>{guideline_id}</ram:ID>".encode()
            + b"</ram:GuidelineSpecifiedDocumentContextParameter>"
            + b"</rsm:ExchangedDocumentContext>"
            + b"<rsm:ExchangedDocument>"
        ),
    )


@pytest.mark.parametrize(
    ("guideline_id", "profile"),
    [
        ("urn:factur-x.eu:1p0:minimum", "MINIMUM"),
        ("urn:factur-x.eu:1p0:basicwl", "BASIC WL"),
        (
            "urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:1p0:basic",
            "BASIC",
        ),
        ("urn:factur-x.eu:1p0:en16931", "EN 16931"),
        (
            "urn:cen.eu:en16931:2017#conformant#urn:factur-x.eu:1p0:extended",
            "EXTENDED",
        ),
    ],
)
@pytest.mark.detection
def test_facturx_110_profile_identifiers_are_exact(
    guideline_id: str,
    profile: str,
) -> None:
    detection, _ = detect_invoice(_cii_with_guideline(guideline_id))

    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.profile == guideline_id
    assert detection.version is None
    assert detection.profile_resolution.identifiers["profile_family"] == profile
    assert detection.profile_resolution.status == "IDENTIFIED_NOT_IMPLEMENTED"
    assert detection.identified_profile is True


@pytest.mark.detection
def test_facturx_en16931_identifier_requires_hybrid_context() -> None:
    detection, _ = detect_invoice(
        _pdf_with_attachments(
            ("invoice-data.xml", _cii_with_guideline("urn:cen.eu:en16931:2017")),
            associated=True,
        )
    )

    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.profile == "urn:cen.eu:en16931:2017"
    assert detection.version is None
    assert detection.profile_resolution.identifiers["profile_family"] == "EN 16931"
    assert detection.profile_resolution.status == "IDENTIFIED_NOT_IMPLEMENTED"


@pytest.mark.parametrize("type_code", ["380", "381"])
@pytest.mark.detection
def test_facturx_generic_cii_parsing_preserves_invoice_and_credit_note_types(
    type_code: str,
) -> None:
    source = _cii_with_guideline("urn:factur-x.eu:1p0:basic").replace(
        b"<ram:TypeCode>380</ram:TypeCode>",
        f"<ram:TypeCode>{type_code}</ram:TypeCode>".encode(),
    )
    detection, extracted = detect_invoice(source)
    invoice = parse_cii(parse_xml_secure(extracted))

    assert detection.profile_resolution.document_type == (
        "CreditNote" if type_code == "381" else "Invoice"
    )
    assert invoice.source_document_type_code == type_code
    assert invoice.document_type == ("credit_note" if type_code == "381" else "invoice")


@pytest.mark.detection
def test_facturx_identifier_on_ubl_is_not_classified_as_facturx() -> None:
    data = UBL_GENERIC.replace(
        b"<cbc:ID>",
        (
            b"<cbc:CustomizationID>"
            b"urn:cen.eu:en16931:2017#compliant#urn:factur-x.eu:1p0:basic"
            b"</cbc:CustomizationID><cbc:ID>"
        ),
        1,
    )
    detection, _ = detect_invoice(data)

    assert detection.syntax == "UBL"
    assert detection.specification is None
    assert detection.profile_resolution.status == "UNKNOWN_PROFILE"


@pytest.mark.parametrize(
    ("guideline_id", "profile"),
    [
        ("urn:zugferd.de:2p0:minimum", "MINIMUM"),
        ("urn:zugferd.de:2p0:basicwl", "BASIC WL"),
        (
            "urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:basic",
            "BASIC",
        ),
        (
            "urn:cen.eu:en16931:2017#compliant#urn:zugferd.de:2p0:en16931",
            "EN 16931",
        ),
        (
            "urn:cen.eu:en16931:2017#conformant#urn:zugferd.de:2p0:extended",
            "EXTENDED",
        ),
    ],
)
@pytest.mark.detection
def test_zugferd_26_profile_identifiers_are_exact(
    guideline_id: str,
    profile: str,
) -> None:
    detection, _ = detect_invoice(_cii_with_guideline(guideline_id))

    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.profile == guideline_id
    assert detection.version is None
    assert detection.profile_resolution.identifiers["profile_family"] == profile
    assert detection.profile_resolution.status == "IDENTIFIED_NOT_IMPLEMENTED"
    assert detection.identified_profile is True


def _pdf_with_attachments(
    *attachments: tuple[str, bytes],
    associated: bool = False,
    names_tree: bool = True,
) -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    associated_files = ArrayObject()
    for name, content in attachments:
        embedded_file = writer.add_attachment(name, content)
        if associated:
            embedded_file.associated_file_relationship = NameObject("/Alternative")
            embedded_file.subtype = NameObject("/text#2fxml")
            associated_files.append(embedded_file.pdf_object.indirect_reference)
    if associated:
        writer.root_object[NameObject("/AF")] = associated_files
    if not names_tree:
        del writer.root_object[NameObject("/Names")]
    stream = BytesIO()
    writer.write(stream)
    return stream.getvalue()


@pytest.mark.parametrize("filename", ["factur-x.xml", "ZUGFeRD-invoice.xml"])
def test_hybrid_pdf_extracts_single_facturx_attachment(filename: str) -> None:
    pdf = _pdf_with_attachments((filename, FACTURX_CII_INVOICE))

    detection, extracted = detect_invoice(pdf)

    assert detection.hybrid_pdf is True
    assert detection.pdf_received is True
    assert detection.embedded_xml_detected is True
    assert detection.embedded_xml_extracted is True
    assert detection.pdfa3_status == "UNSUPPORTED"
    assert detection.recognized_syntax is True
    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.parser_adapter == "cii"
    assert detection.embedded_attachment_count == 1
    assert detection.embedded_attachment_names == [filename]
    assert len(detection.embedded_xml_checksum or "") == 64
    assert extracted == FACTURX_CII_INVOICE


def test_ordinary_pdf_without_invoice_xml_is_not_detected_as_hybrid() -> None:
    pdf = _pdf_with_attachments()

    detection, extracted = detect_invoice(pdf)

    assert detection.hybrid_pdf is False
    assert detection.pdf_received is True
    assert detection.embedded_xml_detected is False
    assert detection.embedded_xml_extracted is False
    assert detection.pdfa3_status == "UNSUPPORTED"
    assert detection.recognized_syntax is False
    assert detection.successfully_parsed is False
    assert detection.capability_status == "NOT_SUPPORTED"
    assert detection.reasons == ["No embedded XML attachment detected"]
    assert extracted == pdf


def test_noncanonical_name_with_supported_facturx_profile_is_extracted() -> None:
    pdf = _pdf_with_attachments(("invoice.xml", FACTURX_CII_INVOICE))

    detection, extracted = detect_invoice(pdf)

    assert detection.hybrid_pdf is True
    assert detection.embedded_xml_detected is True
    assert detection.embedded_xml_extracted is True
    assert detection.recognized_syntax is True
    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.profile == "urn:factur-x.eu:1p0:en16931"
    assert detection.successfully_parsed is False
    assert detection.parser_adapter == "cii"
    assert extracted == FACTURX_CII_INVOICE


def test_noncanonical_xml_without_facturx_profile_is_not_extracted() -> None:
    pdf = _pdf_with_attachments(("invoice.xml", CII_INVOICE))

    detection, extracted = detect_invoice(pdf)

    assert detection.hybrid_pdf is True
    assert detection.embedded_xml_detected is True
    assert detection.embedded_xml_extracted is False
    assert detection.recognized_syntax is False
    assert detection.successfully_parsed is False
    assert detection.reasons == [
        "Embedded XML attachment has no canonical Factur-X/ZUGFeRD filename "
        "or recognized supported profile."
    ]
    assert extracted == pdf


@pytest.mark.parametrize("names_tree", [True, False])
def test_catalog_associated_xml_is_extracted_once(names_tree: bool) -> None:
    pdf = _pdf_with_attachments(
        ("invoice.data", FACTURX_CII_INVOICE),
        associated=True,
        names_tree=names_tree,
    )

    detection, extracted = detect_invoice(pdf)

    assert detection.hybrid_pdf is True
    assert detection.embedded_xml_detected is True
    assert detection.embedded_xml_extracted is True
    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.recognized_syntax is True
    assert extracted == FACTURX_CII_INVOICE


def test_unsupported_facturx_profile_is_reported_without_parser_support() -> None:
    unsupported_xml = FACTURX_CII_INVOICE.replace(
        b"urn:factur-x.eu:1p0:en16931",
        b"urn:factur-x.eu:9p9:future",
    )
    detection, _ = detect_invoice(
        _pdf_with_attachments(("invoice.xml", unsupported_xml))
    )

    assert detection.syntax == "UN/CEFACT CII"
    assert detection.specification == "Factur-X/ZUGFeRD"
    assert detection.profile == "urn:factur-x.eu:9p9:future"
    assert detection.recognized_syntax is True
    assert detection.identified_specification is True
    assert detection.identified_profile is False
    assert detection.embedded_xml_extracted is True
    assert detection.parser_adapter is None
    assert detection.capability_status == "NOT_SUPPORTED"
    assert any(
        "Unsupported Factur-X/ZUGFeRD version or profile" in reason
        for reason in detection.reasons
    )


def test_malformed_embedded_xml_is_found_but_not_extracted() -> None:
    detection, _ = detect_invoice(
        _pdf_with_attachments(("factur-x.xml", b"<CrossIndustryInvoice"))
    )

    assert detection.hybrid_pdf is True
    assert detection.pdf_received is True
    assert detection.embedded_xml_detected is True
    assert detection.embedded_xml_extracted is False
    assert detection.recognized_syntax is False
    assert detection.successfully_parsed is False
    assert detection.reasons == ["Malformed embedded XML attachment."]


def test_malformed_pdf_has_an_explicit_detection_reason() -> None:
    detection, extracted = detect_invoice(b"%PDF-1.7\nnot a valid PDF")

    assert detection.hybrid_pdf is False
    assert detection.pdf_received is True
    assert detection.pdfa3_status == "UNSUPPORTED"
    assert detection.embedded_xml_detected is False
    assert detection.recognized_syntax is False
    assert detection.successfully_parsed is False
    assert detection.reasons == ["Malformed PDF document."]
    assert extracted == b"%PDF-1.7\nnot a valid PDF"


def test_hybrid_pdf_rejects_ambiguous_xml_attachments() -> None:
    detection, _ = detect_invoice(
        _pdf_with_attachments(
            ("factur-x.xml", FACTURX_CII_INVOICE),
            ("ZUGFeRD-invoice.xml", FACTURX_CII_INVOICE),
        )
    )

    assert detection.hybrid_pdf is True
    assert detection.embedded_xml_detected is True
    assert detection.embedded_xml_extracted is False
    assert detection.recognized_syntax is False
    assert detection.successfully_parsed is False
    assert any("Multiple ambiguous" in reason for reason in detection.reasons)


def test_oversized_xml_attachment_is_rejected() -> None:
    oversized_xml = b"x" * (25 * 1024 * 1024 + 1)

    detection, _ = detect_invoice(
        _pdf_with_attachments(("factur-x.xml", oversized_xml))
    )

    assert detection.embedded_xml_detected is True
    assert detection.embedded_xml_extracted is False
    assert detection.recognized_syntax is False
    assert detection.successfully_parsed is False
    assert detection.reasons == ["Embedded XML attachment exceeds the 25 MB limit"]


@pytest.mark.detection
def test_facturae_322_is_identified_and_parsed() -> None:
    source = b"""<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.2/Facturae">
    <FileHeader><SchemaVersion>3.2.2</SchemaVersion></FileHeader>
    <Parties>
      <SellerParty><TaxIdentification><PersonTypeCode>J</PersonTypeCode><ResidenceTypeCode>R</ResidenceTypeCode><TaxIdentificationNumber>A12345678</TaxIdentificationNumber></TaxIdentification><LegalEntity><CorporateName>Seller SA</CorporateName><TradeName>Seller Trade</TradeName></LegalEntity><AddressInSpain><Address>Gran Via 1</Address><PostCode>28001</PostCode><Town>Madrid</Town><Province>Madrid</Province><CountryCode>ESP</CountryCode></AddressInSpain><ContactDetails><ElectronicMail>billing@example.es</ElectronicMail></ContactDetails></SellerParty>
      <BuyerParty><TaxIdentification><PersonTypeCode>F</PersonTypeCode><ResidenceTypeCode>U</ResidenceTypeCode><TaxIdentificationNumber>12345678Z</TaxIdentificationNumber></TaxIdentification><Individual><Name>Maria</Name><FirstSurname>Lopez</FirstSurname></Individual><AddressInSpain><Address>Calle 2</Address><PostCode>08001</PostCode><Town>Barcelona</Town><Province>Barcelona</Province><CountryCode>ESP</CountryCode></AddressInSpain></BuyerParty>
    </Parties>
    <Invoices><Invoice>
      <InvoiceHeader><InvoiceNumber>2026-001</InvoiceNumber><InvoiceSeriesCode>A</InvoiceSeriesCode><InvoiceDocumentType>FC</InvoiceDocumentType><InvoiceClass>OO</InvoiceClass></InvoiceHeader>
      <InvoiceIssueData><IssueDate>2026-12-12</IssueDate><InvoiceCurrencyCode>EUR</InvoiceCurrencyCode><InvoicingPeriod><StartDate>2026-12-01</StartDate><EndDate>2026-12-12</EndDate></InvoicingPeriod></InvoiceIssueData>
      <TaxesOutputs><Tax><TaxTypeCode>01</TaxTypeCode><TaxRate>21.00</TaxRate><TaxableBase><TotalAmount>100.00</TotalAmount></TaxableBase><TaxAmount>21.00</TaxAmount></Tax></TaxesOutputs>
      <InvoiceTotals><TotalGrossAmount>121.00</TotalGrossAmount><TotalGrossAmountBeforeTaxes>100.00</TotalGrossAmountBeforeTaxes><TotalTaxOutputs>21.00</TotalTaxOutputs><TotalOutstandingAmount>121.00</TotalOutstandingAmount></InvoiceTotals>
      <Items><InvoiceLine><ItemDescription>Consulting</ItemDescription><Quantity>1</Quantity><UnitOfMeasure>01</UnitOfMeasure><UnitPriceWithoutTax>100.00</UnitPriceWithoutTax><TotalCost>100.00</TotalCost><GrossAmount>121.00</GrossAmount><TaxesOutputs><Tax><TaxTypeCode>01</TaxTypeCode><TaxRate>21.00</TaxRate><TaxAmount>21.00</TaxAmount></Tax></TaxesOutputs></InvoiceLine></Items>
      <PaymentDetails><Installment><InstallmentDueDate>2027-01-12</InstallmentDueDate><InstallmentAmount>121.00</InstallmentAmount><PaymentMeans>04</PaymentMeans><AccountToBeCredited><IBAN>ES0000000000000000000000</IBAN><BIC>TESTESMM</BIC></AccountToBeCredited></Installment></PaymentDetails>
      <UnknownFacturaeExtension><Value>preserve-me</Value></UnknownFacturaeExtension>
    </Invoice></Invoices>
</Facturae>"""
    detection, xml = detect_invoice(source)
    invoice = parse_facturae(parse_xml_secure(xml))

    assert detection.country == "Spain"
    assert detection.syntax == "Facturae XML"
    assert detection.profile.endswith("/v3.2.2/Facturae")
    assert detection.version == "3.2.2"
    assert detection.identified_specification is True
    assert detection.identified_profile is True
    assert detection.parser_adapter == "facturae"
    assert detection.profile_resolution.status == "IDENTIFIED_SUPPORTED"
    assert detection.profile_resolution.document_type == "Invoice"
    assert invoice.invoice_number == "A 2026-001"
    assert invoice.seller.name == "Seller SA"
    assert invoice.buyer.name == "Maria Lopez"
    assert invoice.lines[0].description == "Consulting"
    assert invoice.totals.gross_amount == 121
    assert invoice.payment.iban == "ES0000000000000000000000"
    assert any(field.label == "UnknownFacturaeExtension" for field in invoice.unmapped_fields)


def test_facturae_correction_and_unknown_version_are_distinct() -> None:
    correction = b"""<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.2/Facturae"><FileHeader><SchemaVersion>3.2.2</SchemaVersion></FileHeader><Invoices><Invoice><InvoiceHeader><InvoiceNumber>CR-1</InvoiceNumber><InvoiceClass>CR</InvoiceClass><Corrective><InvoiceNumber>INV-1</InvoiceNumber><InvoiceSeriesCode>A</InvoiceSeriesCode><ReasonCode>01</ReasonCode><ReasonDescription>Invoice correction</ReasonDescription><CorrectionMethod>01</CorrectionMethod></Corrective></InvoiceHeader></Invoice></Invoices></Facturae>"""
    detection, xml = detect_invoice(correction)
    invoice = parse_facturae(parse_xml_secure(xml))
    assert detection.profile_resolution.document_type == "Correction"
    assert invoice.document_type == "correction"
    assert invoice.corrected_invoice_number == "INV-1"
    assert invoice.correction_reason == "01"
    assert invoice.document_references[0].identifier == "A INV-1"

    unknown = b'<Facturae xmlns="http://www.facturae.es/Facturae/2014/v3.2.1/Facturae"><FileHeader><SchemaVersion>3.2.1</SchemaVersion></FileHeader></Facturae>'
    detection, _ = detect_invoice(unknown)
    assert detection.profile_resolution.status == "UNSUPPORTED_VERSION"
    assert detection.parser_adapter is None


@pytest.mark.detection
def test_isdoc_602_synthetic_invoice_is_detected_and_parsed() -> None:
    fixture = read_fixture("synthetic/isdoc/ISDOC-6.0.2-synthetic-invoice.xml")
    detection, xml = detect_invoice(fixture)
    invoice = parse_isdoc(parse_xml_secure(xml))

    assert detection.country == "Czech Republic"
    assert detection.syntax == "ISDOC"
    assert detection.version == "6.0.2"
    assert detection.profile == "http://isdoc.cz/namespace/2013"
    assert detection.identified_profile is True
    assert invoice.invoice_number == "ISDOC-SYNTH-1"
    assert invoice.seller.name == "Dodavatel s.r.o."
    assert invoice.buyer.name == "Odběratel s.r.o."
    assert len(invoice.lines) == 1
    assert invoice.lines[0].description == "Testovací položka"
    assert invoice.totals.amount_due == Decimal("121.00")


def test_eslog_20_synthetic_invoice_is_detected_and_parsed() -> None:
    fixture = read_fixture("synthetic/eslog/e-SLOG-2.0-synthetic-invoice.xml")
    detection, xml = detect_invoice(fixture)
    invoice = parse_eslog(parse_xml_secure(xml))

    assert detection.country == "Slovenia"
    assert detection.syntax == "e-SLOG"
    assert detection.version == "2.0"
    assert detection.profile == "urn:eslog:2.00"
    assert invoice.invoice_number == "ESLOG-SYNTH-1"
    assert invoice.seller.name == "Testni dobavitelj d.o.o."
    assert invoice.buyer.name == "Testni kupec d.o.o."
    assert invoice.source_document_type_code == "380"
    assert invoice.document_type == "invoice"


@pytest.mark.normalized_model
def test_official_eslog_credit_note_is_detected_and_preserves_unknown_fields() -> None:
    fixture = read_fixture(
        "official/eslog/e-SLOG-2.0-August-2020-invoice.xml",
        require_official=True,
    ).replace(b"<D_1001>380</D_1001>", b"<D_1001>381</D_1001>", 1)
    detection, xml = detect_invoice(fixture)
    invoice = parse_eslog(parse_xml_secure(xml))

    assert detection.profile_resolution.document_type == "CreditNote"
    assert invoice.document_type == "credit_note"
    assert invoice.invoice_type == "credit_note"
    assert invoice.invoice_number == "TOSL110"
    assert invoice.unmapped_fields
    assert any(field.label == "S_FTX" for field in invoice.unmapped_fields)
    assert len(invoice.lines) == 3
    assert invoice.lines[0].description == "Printing paper"
    assert invoice.totals.amount_due == Decimal("2337.50")
    assert invoice.source_document_type_code == "381"


@pytest.mark.normalized_model
def test_ubl_credit_note_preserves_document_reference_delivery_and_currency() -> None:
    source = b"""<CreditNote xmlns="urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:ID>CN-1</cbc:ID><cbc:CreditNoteTypeCode>381</cbc:CreditNoteTypeCode>
 <cac:BillingReference><cac:InvoiceDocumentReference>
  <cbc:ID>INV-ORIGINAL</cbc:ID><cbc:IssueDate>2026-01-02</cbc:IssueDate>
 </cac:InvoiceDocumentReference></cac:BillingReference>
 <cac:Delivery><cbc:ActualDeliveryDate>2026-01-03</cbc:ActualDeliveryDate>
  <cac:DeliveryLocation><cac:Address><cbc:CityName>Wien</cbc:CityName>
   <cac:Country><cbc:IdentificationCode>AT</cbc:IdentificationCode></cac:Country>
  </cac:Address></cac:DeliveryLocation></cac:Delivery>
 <cac:TaxTotal><cbc:TaxAmount currencyID="EUR">-2.1000</cbc:TaxAmount></cac:TaxTotal>
 <cac:TaxTotal><cbc:TaxAmount currencyID="USD">-2.3000</cbc:TaxAmount></cac:TaxTotal>
 <cac:LegalMonetaryTotal><cbc:TaxExclusiveAmount currencyID="EUR">-10.0000</cbc:TaxExclusiveAmount>
  <cbc:TaxInclusiveAmount currencyID="EUR">-12.1000</cbc:TaxInclusiveAmount>
  <cbc:PayableAmount currencyID="EUR">-12.1000</cbc:PayableAmount>
 </cac:LegalMonetaryTotal></CreditNote>"""
    invoice = parse_ubl(parse_xml_secure(source))

    assert invoice.document_type == "credit_note"
    assert invoice.source_document_type_code == "381"
    assert invoice.preceding_invoice_references[0].identifier == "INV-ORIGINAL"
    assert invoice.preceding_invoice_references[0].issue_date == "2026-01-02"
    assert invoice.delivery is not None
    assert invoice.delivery.address_lines == ["Wien"]
    assert invoice.delivery.country_code == "AT"
    assert invoice.delivery.delivery_date == "2026-01-03"
    assert [(item.amount, item.currency) for item in invoice.source_currency_amounts] == [
        (Decimal("-2.1000"), "EUR"),
        (Decimal("-2.3000"), "USD"),
        (Decimal("-10.0000"), "EUR"),
        (Decimal("-12.1000"), "EUR"),
        (Decimal("-12.1000"), "EUR"),
    ]


@pytest.mark.normalized_model
def test_negative_ubl_invoice_is_not_classified_as_credit_note() -> None:
    source = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:ID>INV-NEGATIVE</cbc:ID><cbc:InvoiceTypeCode>380</cbc:InvoiceTypeCode>
 <cbc:PayableAmount>-10.00</cbc:PayableAmount></Invoice>"""
    invoice = parse_ubl(parse_xml_secure(source))

    assert invoice.document_type == "invoice"
    assert invoice.source_document_type_code == "380"


@pytest.mark.normalized_model
def test_unknown_source_document_code_remains_unknown() -> None:
    source = b"""<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:InvoiceTypeCode>999</cbc:InvoiceTypeCode></Invoice>"""
    invoice = parse_ubl(parse_xml_secure(source))

    assert invoice.document_type == "unknown"
    assert invoice.source_document_type_code == "999"


@pytest.mark.normalized_model
def test_cii_correction_document_keeps_original_reference_and_delivery() -> None:
    source = CII_INVOICE.replace(
        b"<ram:TypeCode>380</ram:TypeCode>",
        b"<ram:TypeCode>384</ram:TypeCode>",
    ).replace(
        b"<ram:BuyerOrderReferencedDocument>",
        b"<ram:InvoiceReferencedDocument><ram:IssuerAssignedID>INV-CII-ORIGINAL</ram:IssuerAssignedID>"
        b"<ram:FormattedIssueDateTime><udt:DateTimeString format=\"102\">20260101</udt:DateTimeString>"
        b"</ram:FormattedIssueDateTime></ram:InvoiceReferencedDocument>"
        b"<ram:BuyerOrderReferencedDocument>",
    )
    invoice = parse_cii(parse_xml_secure(source))

    assert invoice.document_type == "correction"
    assert invoice.source_document_type_code == "384"
    assert invoice.preceding_invoice_references[0].identifier == "INV-CII-ORIGINAL"
    assert invoice.preceding_invoice_references[0].issue_date == "20260101"
    assert invoice.delivery is not None
    assert invoice.delivery.name == "Delivery destination"


@pytest.mark.normalized_model
def test_fatturapa_credit_note_preserves_code_and_linked_invoice() -> None:
    source = FATTURAPA_INVOICE.replace(b" TD01 ", b"TD04").replace(
        b"</DatiGenerali>",
        b"<DatiFattureCollegate><IdDocumento>INV-IT-ORIGINAL</IdDocumento>"
        b"<Data>2026-01-01</Data></DatiFattureCollegate></DatiGenerali>",
    )
    invoice = parse_fatturapa(parse_xml_secure(source))

    assert invoice.document_type == "credit_note"
    assert invoice.document_title == "Credit note"
    assert invoice.source_document_type_code == "TD04"
    assert invoice.preceding_invoice_references[0].identifier == "INV-IT-ORIGINAL"
    assert invoice.preceding_invoice_references[0].issue_date == "2026-01-01"


@pytest.mark.parametrize(
    ("source_code", "document_type"),
    [
        ("TD02", "advance"),
        ("TD05", "debit_note"),
        ("TD16", "invoice"),
        ("TD17", "self_billed"),
        ("TD19", "self_billed"),
        ("TD20", "self_billed"),
        ("TD22", "other"),
        ("TD23", "other"),
        ("TD24", "invoice"),
        ("TD27", "invoice"),
        ("TD28", "invoice"),
        ("TD29", "other"),
        ("TD07", "unknown"),
        ("TD99", "unknown"),
    ],
)
@pytest.mark.normalized_model
def test_fatturapa_source_codes_are_classified_without_guessing(
    source_code: str,
    document_type: str,
) -> None:
    source = FATTURAPA_INVOICE.replace(
        b" TD01 ", f" {source_code} ".encode("ascii")
    )
    invoice = parse_fatturapa(parse_xml_secure(source))

    assert invoice.document_type == document_type
    assert invoice.source_document_type_code == f" {source_code} "


@pytest.mark.normalized_model
def test_ksef_correction_preserves_reason_and_preceding_invoice() -> None:
    source = b"""<Faktura><Fa><RodzajFaktury>KOR</RodzajFaktury>
 <PrzyczynaKorekty>Correction of amount</PrzyczynaKorekty>
 <TypKorekty>1</TypKorekty><OkresFaKorygowanej>2026-01</OkresFaKorygowanej>
 <NrFaKorygowany>KSEF-CORRECTED-NUMBER</NrFaKorygowany>
 <DaneFaKorygowanej><NrFaKorygowanej>KSEF-ORIGINAL</NrFaKorygowanej>
  <DataWystFaKorygowanej>2026-01-01</DataWystFaKorygowanej>
  <NrKSeF>1</NrKSeF><NrKSeFFaKorygowanej>KSEF-ID-1</NrKSeFFaKorygowanej>
 </DaneFaKorygowanej>
 </Fa></Faktura>"""
    invoice = parse_ksef(parse_xml_secure(source))

    assert invoice.document_type == "correction"
    assert invoice.source_document_type_code == "KOR"
    assert invoice.correction_reason == "Correction of amount"
    assert invoice.correction_type_code == "1"
    assert invoice.correction_period == "2026-01"
    assert invoice.corrected_invoice_number == "KSEF-CORRECTED-NUMBER"
    assert invoice.preceding_invoice_references[0].identifier == "KSEF-ORIGINAL"
    assert invoice.preceding_invoice_references[0].issue_date == "2026-01-01"
    assert invoice.preceding_invoice_references[0].source_identifiers == {
        "NrFaKorygowanej": "KSEF-ORIGINAL",
        "DataWystFaKorygowanej": "2026-01-01",
        "NrKSeF": "1",
        "NrKSeFFaKorygowanej": "KSEF-ID-1",
    }


@pytest.mark.normalized_model
def test_isdoc_credit_note_preserves_original_document_and_line_reference() -> None:
    fixture = read_fixture(
        "synthetic/isdoc/ISDOC-6.0.2-synthetic-credit-note.xml"
    )
    invoice = parse_isdoc(parse_xml_secure(fixture))

    assert invoice.document_type == "credit_note"
    assert invoice.source_document_type_code == "2"
    assert invoice.preceding_invoice_references[0].identifier == "ISDOC-SYNTH-1"
    assert invoice.preceding_invoice_references[0].issue_date == "2026-12-10"
    assert invoice.lines[0].preceding_document_id == "ISDOC-SYNTH-1"
    assert invoice.lines[0].preceding_document_line_id == "1"


@pytest.mark.normalized_model
def test_ebinterface_cancellation_is_not_confused_with_invoice() -> None:
    source = EBINTERFACE_INVOICE.replace(
        b"<Details>",
        b"<CancelledOriginalDocument><InvoiceNumber>AT-ORIGINAL</InvoiceNumber>"
        b"<InvoiceDate>2026-01-01</InvoiceDate></CancelledOriginalDocument><Details>",
    )
    invoice = parse_ebinterface(parse_xml_secure(source))

    assert invoice.document_type == "cancellation"
    assert invoice.preceding_invoice_references[0].identifier == "AT-ORIGINAL"
    assert invoice.preceding_invoice_references[0].issue_date == "2026-01-01"


def test_ksef_fa3_official_positive_fixture_is_detected_and_parsed() -> None:
    fixture = read_fixture(
        "official/ksef/FA3-1-0E-positive.xml",
        require_official=True,
    )
    detection, xml = detect_invoice(fixture)
    invoice = parse_ksef(parse_xml_secure(xml))

    assert detection.country == "Poland"
    assert detection.syntax == "KSeF FA(3)"
    assert detection.profile == "FA (3)"
    assert detection.version == "1-0E"
    assert detection.identified_profile is True
    assert invoice.invoice_number == "FV2026/02/150"
    assert invoice.seller.name == "ABC AGD sp. z o. o."
    assert invoice.buyer.name == "F.H.U. Jan Kowalski"
    assert len(invoice.lines) == 3
