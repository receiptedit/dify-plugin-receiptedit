from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from receiptedit import ReceiptEditError

from receiptedit_common import error_text, make_client, text_or_none


class SalesTaxTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        zip_code = text_or_none(tool_parameters.get("zip_code"))
        state = text_or_none(tool_parameters.get("state"))
        if not zip_code and not state:
            yield self.create_text_message(
                "Give a ZIP code (for example 98101) or a state (for example Texas)."
            )
            return
        client = make_client(self.runtime.credentials)
        try:
            data = dict(client.sales_tax.zip(zip_code) if zip_code else client.sales_tax.get(state or ""))
        except ReceiptEditError as error:
            yield self.create_text_message(error_text(error))
            return
        if zip_code:
            summary = (
                f"Sales tax for ZIP {data.get('zip')} ({data.get('state')}): {data.get('rate_pct')}%"
                f" (accuracy: {data.get('accuracy')})."
            )
        else:
            summary = (
                f"{data.get('state')} state sales tax: {data.get('state_sales_tax_pct')}%,"
                f" average combined rate with local taxes: {data.get('avg_combined_sales_tax_pct')}%."
            )
        yield self.create_text_message(summary)
        yield self.create_json_message(data)
