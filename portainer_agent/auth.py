#!/usr/bin/python

import re

from scion_sdk.config import setting
from scion_sdk.exceptions import AuthError, UnauthorizedError
from scion_sdk.tls.resolve import resolve_tls_profile

from portainer_agent.api_client import PortainerApi

# Patterns to mask sensitive values in log output
_SECRET_PATTERNS = [
    re.compile(r"(token[=:\s])\S+", re.IGNORECASE),
    re.compile(r"(url[=:\s])\S+", re.IGNORECASE),
]


def _sanitize_secrets(text: str) -> str:
    """Replace sensitive values with '<REDACTED>' in log/output."""
    if not isinstance(text, str):
        return text
    for pattern in _SECRET_PATTERNS:
        text = pattern.sub(r"\1<REDACTED>", text)
    return text


_client = None


def get_client() -> PortainerApi:
    """Get or create a singleton PortainerApi client instance."""
    global _client
    if _client is None:
        base_url = setting("PORTAINER_URL", "http://localhost:9000")
        token = setting("PORTAINER_TOKEN", "")
        try:
            _client = PortainerApi(
                base_url=base_url,
                token=token,
                tls_profile=resolve_tls_profile("portainer"),
            )
        except (AuthError, UnauthorizedError) as e:
            raise RuntimeError(
                _sanitize_secrets(
                    "AUTHENTICATION ERROR: The configured credentials were rejected. "
                    f"Please check your PORTAINER_TOKEN and PORTAINER_URL environment variables. "
                    f"Error details: {type(e).__name__}"
                )
            ) from e

    return _client
