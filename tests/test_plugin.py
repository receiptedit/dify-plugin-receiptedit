"""Offline tests for the ReceiptEdit Dify plugin: tool code against a stand-in API."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest
import receiptedit._client as rc
import yaml
from dify_plugin.entities.tool import ToolInvokeMessage
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from provider.receiptedit import ReceiptEditProvider
from tests.fakes import FakeTransport
from tools.create_invoice import CreateInvoiceTool
from tools.create_receipt import CreateReceiptTool
from tools.sales_tax import SalesTaxTool
from tools.vat_rate import VatRateTool

ROOT = Path(__file__).resolve().parent.parent
KEY = {"api_key": "re_test_key"}


@pytest.fixture
def transport(monkeypatch: pytest.MonkeyPatch) -> FakeTransport:
    fake = FakeTransport()
    monkeypatch.setattr(rc, "_urllib_transport", fake)
    return fake


def run(
    tool_cls: Any, params: dict[str, Any], credentials: dict[str, Any] | None = None
) -> list[ToolInvokeMessage]:
    tool = tool_cls.from_credentials(credentials or {})
    return list(tool._invoke(params))


def texts(messages: list[ToolInvokeMessage]) -> list[str]:
    return [m.message.text for m in messages if m.type == ToolInvokeMessage.MessageType.TEXT]


def jsons(messages: list[ToolInvokeMessage]) -> list[dict[str, Any]]:
    return [m.message.json_object for m in messages if m.type == ToolInvokeMessage.MessageType.JSON]


def links(messages: list[ToolInvokeMessage]) -> list[str]:
    return [m.message.text for m in messages if m.type == ToolInvokeMessage.MessageType.LINK]


def test_sales_tax_zip(transport: FakeTransport) -> None:
    out = run(SalesTaxTool, {"zip_code": "98101", "state": ""})
    assert jsons(out)[0]["rate_pct"] == 10.55
    assert "10.55%" in texts(out)[0]
    assert transport.calls[0]["url"] == "https://receiptedit.com/api/v1/sales-tax/zip/98101"
    assert "Authorization" not in transport.calls[0]["headers"]


def test_sales_tax_state(transport: FakeTransport) -> None:
    out = run(SalesTaxTool, {"state": "TX"})
    assert "6.25%" in texts(out)[0]
    assert transport.calls[0]["url"].endswith("/sales-tax/tx")


def test_sales_tax_errors(transport: FakeTransport) -> None:
    assert "ZIP_NOT_FOUND" in texts(run(SalesTaxTool, {"zip_code": "00000"}))[0]
    assert "INVALID_INPUT" in texts(run(SalesTaxTool, {"zip_code": "12"}))[0]
    assert "Give a ZIP code" in texts(run(SalesTaxTool, {}))[0]
    assert len(transport.calls) == 1


def test_vat_rate(transport: FakeTransport) -> None:
    de = run(VatRateTool, {"country": "de"})
    assert jsons(de)[0]["standard_rate"] == 19
    assert "standard rate 19%" in texts(de)[0]
    qc = run(VatRateTool, {"country": "CA", "region": "QC"})
    assert jsons(qc)[0]["combined_rate"] == 14.975
    assert "NOT_FOUND" in texts(run(VatRateTool, {"country": "ZZ"}))[0]
    assert "two-letter" in texts(run(VatRateTool, {"country": "Germany"}))[0]
    assert [c["url"].rsplit("/api/v1/", 1)[1] for c in transport.calls] == [
        "tax-rates/DE",
        "tax-rates/CA/QC",
        "tax-rates/ZZ",
    ]


RECEIPT = {
    "seller_name": "Elm Street Bakehouse",
    "seller_address": "5 Elm Street\\nAustin, TX 78701",
    "items": "Sourdough loaf; 2; 6.50\nLatte; 4.75",
    "tax_rate": 8.25,
    "payment_method": "Card",
    "currency": "usd",
    "language": "",
    "extra_fields": '{"barcode": "R-1", "output": "file"}',
}


def test_create_receipt(transport: FakeTransport) -> None:
    out = run(CreateReceiptTool, RECEIPT, KEY)
    result = jsons(out)[0]
    assert result["link_valid_for"] == "24 hours"
    assert links(out) == [result["download_url"]]
    assert "works for 24 hours" in texts(out)[0]
    call = transport.calls[0]
    assert call["url"].endswith("/api/v1/receipts")
    assert call["headers"]["Authorization"] == "Bearer re_test_key"
    assert call["headers"]["Idempotency-Key"]
    body = call["body"]
    assert body["output"] == "link"
    assert body["barcode"] == "R-1"
    assert body["currency"] == "USD"
    assert body["seller"] == {"name": "Elm Street Bakehouse", "address": "5 Elm Street\nAustin, TX 78701"}
    assert body["items"] == [
        {"description": "Sourdough loaf", "quantity": 2.0, "unit_price": 6.5},
        {"description": "Latte", "quantity": 1.0, "unit_price": 4.75},
    ]
    assert "language" not in body and "buyer" not in body


def test_create_receipt_json_items(transport: FakeTransport) -> None:
    items = json.dumps([{"description": "Coffee beans", "quantity": "2", "unit_price": "14", "unit": "bag"}])
    run(CreateReceiptTool, {"seller_name": "Roastery", "items": items}, KEY)
    assert transport.calls[0]["body"]["items"] == [
        {"description": "Coffee beans", "quantity": 2.0, "unit_price": 14.0, "unit": "bag"}
    ]


@pytest.mark.parametrize(
    ("params", "message"),
    [
        ({"items": "A; 1"}, "seller_name is required"),
        ({"seller_name": "S"}, "items is required"),
        ({"seller_name": "S", "items": "[{"}, "not valid JSON"),
        ({"seller_name": "S", "items": "just words"}, "Cannot read item line"),
        ({"seller_name": "S", "items": '[{"description": "x"}]'}, "needs a unit_price"),
        ({"seller_name": "S", "items": "A; 1", "tax_rate": "abc"}, "must be a number"),
        ({"seller_name": "S", "items": "A; 1", "extra_fields": "[1]"}, "JSON object"),
        ({"seller_name": "S", "items": "A; 1", "buyer_email": "a@b.example"}, "buyer_name is required"),
    ],
)
def test_create_input_errors(transport: FakeTransport, params: dict[str, Any], message: str) -> None:
    out = run(CreateInvoiceTool, params, KEY)
    assert message in texts(out)[0]
    assert transport.calls == []


def test_create_invoice(transport: FakeTransport) -> None:
    params = {
        "seller_name": "Northwind Studio",
        "buyer_name": "Contoso Ltd",
        "buyer_email": "ap@contoso.example",
        "items": "Website design; 1; 1200",
        "number": "INV-1001",
        "due_date": "2027-01-18",
        "document_type": "quote",
        "tax_rate": "8.25",
    }
    out = run(CreateInvoiceTool, params, KEY)
    assert "The quote is ready" in texts(out)[0]
    body = transport.calls[0]["body"]
    assert transport.calls[0]["url"].endswith("/api/v1/invoices")
    assert body["buyer"] == {"name": "Contoso Ltd", "email": "ap@contoso.example"}
    assert body["tax_rate"] == 8.25 and body["document_type"] == "quote"


def test_create_without_key(transport: FakeTransport) -> None:
    out = run(CreateReceiptTool, RECEIPT, {})
    assert "https://receiptedit.com/account/developer" in texts(out)[0]
    assert transport.calls == []


def test_create_with_bad_key(transport: FakeTransport) -> None:
    out = run(CreateInvoiceTool, {"seller_name": "S", "items": "A; 1"}, {"api_key": "re_wrong"})
    assert "INVALID_KEY" in texts(out)[0]


def test_provider_validation(transport: FakeTransport) -> None:
    provider = ReceiptEditProvider()
    provider._validate_credentials({"api_key": ""})
    assert transport.calls == []
    provider._validate_credentials(KEY)  # stand-in answers 400 INVALID_INPUT for a good key
    assert transport.calls[-1]["body"] == {"output": "link"}
    with pytest.raises(ToolProviderCredentialValidationError, match="not accepted"):
        provider._validate_credentials({"api_key": "re_wrong"})


def test_yaml_files_match_code() -> None:
    manifest = yaml.safe_load((ROOT / "manifest.yaml").read_text())
    assert manifest["author"] == "receiptedit" and manifest["name"] == "receiptedit"
    assert (ROOT / "_assets" / manifest["icon"]).is_file()
    assert (ROOT / manifest["privacy"]).is_file()
    provider = yaml.safe_load((ROOT / manifest["plugins"]["tools"][0]).read_text())
    assert provider["credentials_for_provider"]["api_key"]["required"] is False
    for tool_file in provider["tools"]:
        tool = yaml.safe_load((ROOT / tool_file).read_text())
        source = ROOT / tool["extra"]["python"]["source"]
        assert source.is_file()
        names = [p["name"] for p in tool["parameters"]]
        assert len(names) == len(set(names))
        code = source.read_text() + (ROOT / "receiptedit_common.py").read_text()
        for name in names:
            assert f'"{name}' in code or f"{{prefix}}_{name.split('_', 1)[1]}" in code, name


@pytest.mark.skipif(os.environ.get("RECEIPTEDIT_LIVE") != "1", reason="set RECEIPTEDIT_LIVE=1")
def test_live_free_lookups() -> None:
    zip_out = run(SalesTaxTool, {"zip_code": "98101"})
    assert jsons(zip_out)[0]["state_code"] == "WA"
    vat_out = run(VatRateTool, {"country": "CA", "region": "QC"})
    assert jsons(vat_out)[0]["combined_rate"] == pytest.approx(14.975)
    assert "ZIP_NOT_FOUND" in texts(run(SalesTaxTool, {"zip_code": "00000"}))[0]
    ReceiptEditProvider()._validate_credentials({"api_key": ""})
