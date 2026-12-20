#!/usr/bin/env python
from portainer_agent.api.api_client_base import BaseApiClient


class Api(BaseApiClient):
    # The response IS the session token: no allowlist model exists for a
    # secret-only payload (the allowlist is for non-secret fields only), so
    # the tool is declared destructive and returns the real content.
    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def authenticate(self, username: str, password: str) -> dict:
        """Authenticate and get a JWT token."""
        return self._post("auth", data={"Username": username, "Password": password})

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def logout(self) -> bool:
        """Logout and invalidate the current token."""
        return self._post("auth/logout")

    # The response IS the session token: no allowlist model exists for a
    # secret-only payload (the allowlist is for non-secret fields only), so
    # the tool is declared destructive and returns the real content.
    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def validate_oauth(self, code: str) -> dict:
        """Validate an OAuth code."""
        return self._post("auth/oauth/validate", data={"Code": code})
