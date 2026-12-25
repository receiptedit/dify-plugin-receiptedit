from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from receiptedit import ReceiptEditError

from receiptedit_common import InputError, error_text, make_client, tax_rates, text_or_none


class VatRateTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        country = text_or_none(tool_parameters.get("country")) or ""
        region = text_or_none(tool_parameters.get("region"))
        try:
            data = dict(tax_rates(make_client(self.runtime.credentials), country, region))
        except InputError as error:
            yield self.create_text_message(str(error))
            return
        except ReceiptEditError as error:
            yield self.create_text_message(error_text(error))
            return
        name, tax = data.get("name"), data.get("tax_name")
        if region:
            summary = f"{name}, {data.get('country_name')}: {data.get('combined_rate')}% {tax}."
        elif data.get("standard_rate") is not None:
            summary = f"{name}: {tax} standard rate {data.get('standard_rate')}%."
        else:
            summary = f"{name}: no single national {tax} rate; give a region."
        yield self.create_text_message(summary)
        yield self.create_json_message(data)
