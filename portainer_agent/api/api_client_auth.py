#!/usr/bin/env python
from portainer_agent.api.api_client_base import BaseApiClient
from portainer_agent.api.api_models import AuthenticateView, project_authenticate


class Api(BaseApiClient):
    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def authenticate(self, username: str, password: str) -> AuthenticateView:
        """Authenticate and get a JWT token."""
        body = self._post("auth", data={"Username": username, "Password": password})
        return project_authenticate(body)

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def logout(self) -> bool:
        """Logout and invalidate the current token."""
        return self._post("auth/logout")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def validate_oauth(self, code: str) -> AuthenticateView:
        """Validate an OAuth code."""
        body = self._post("auth/oauth/validate", data={"Code": code})
        return project_authenticate(body)
