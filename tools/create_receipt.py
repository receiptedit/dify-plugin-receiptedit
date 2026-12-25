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
    "time",
    "payment_method",
    "document_type",
    "layout",
)
NUMBER_FIELDS = ("tax_rate", "tip", "amount_paid")


class CreateReceiptTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = make_client(self.runtime.credentials)
        if not client.api_key:
            yield self.create_text_message(
                f"Making a receipt needs a free ReceiptEdit API key. Get one at {KEY_URL} "
                "and add it in the ReceiptEdit plugin settings."
            )
            return
        try:
            body = document_body(tool_parameters, TEXT_FIELDS, NUMBER_FIELDS)
            link = client.receipts.create_link(body)
        except InputError as error:
            yield self.create_text_message(str(error))
            return
        except ReceiptEditError as error:
            yield self.create_text_message(error_text(error))
            return
        result = link_summary(link)
        yield self.create_text_message(
            f"Receipt ready ({result.get('total', '')}). "
            f"Download link (works for 24 hours): {link.download_url}"
        )
        yield self.create_link_message(link.download_url)
        yield self.create_json_message(result)
