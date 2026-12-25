from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
from receiptedit import ReceiptEditError

from receiptedit_common import KEY_URL, make_client


class ReceiptEditProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        key = str(credentials.get("api_key") or "").strip()
        if not key:
            # The key is optional: the sales tax and VAT tools work without one.
            return
        # The API checks the key before it reads the body, so an empty request
        # answers 400 INVALID_INPUT for a good key and 401 or 403 for a bad one.
        # No document is made and nothing is counted.
        client = make_client({"api_key": key}, max_retries=0)
        try:
            client.invoices.create_link({})
        except ReceiptEditError as error:
            if error.status == 400:
                return
            if error.status in (401, 403):
                raise ToolProviderCredentialValidationError(
                    f"This ReceiptEdit API key was not accepted. Create a free key at {KEY_URL}."
                ) from error
            raise ToolProviderCredentialValidationError(
                f"Could not check the key ({error.code}): {error.message}"
            ) from error
        raise ToolProviderCredentialValidationError("Unexpected answer while checking the key.")
