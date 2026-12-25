from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from receiptedit import ReceiptEditError

from receiptedit_common import KEY_URL, InputError, document_body, error_text, link_summary, make_client

TEXT_FIELDS = (
    "number",
    "date",
    "currency",
    "tax_label",
    "notes",
    "language",
    "format",
    "due_date",
    "valid_until",
    "terms",
    "payment_details",
    "document_type",
    "layout",
)
NUMBER_FIELDS = ("tax_rate", "discount", "shipping")


class CreateInvoiceTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = make_client(self.runtime.credentials)
        if not client.api_key:
            yield self.create_text_message(
                f"Making an invoice needs a free ReceiptEdit API key. Get one at {KEY_URL} "
                "and add it in the ReceiptEdit plugin settings."
            )
            return
        try:
            body = document_body(tool_parameters, TEXT_FIELDS, NUMBER_FIELDS)
            link = client.invoices.create_link(body)
        except InputError as error:
            yield self.create_text_message(str(error))
            return
        except ReceiptEditError as error:
            yield self.create_text_message(error_text(error))
            return
        result = link_summary(link)
        kind = str(body.get("document_type") or "invoice").replace("_", " ")
        yield self.create_text_message(
            f"The {kind} is ready ({result.get('total', '')}). "
            f"Download link (works for 24 hours): {link.download_url}"
        )
        yield self.create_link_message(link.download_url)
        yield self.create_json_message(result)
