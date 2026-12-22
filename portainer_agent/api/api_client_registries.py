#!/usr/bin/env python
from typing import Any

from portainer_agent.api.api_client_base import BaseApiClient
from portainer_agent.api.api_models import (
    RegistryConfigureView,
    RegistryView,
    project_registries,
    project_registry,
    project_registry_configure,
)


class Api(BaseApiClient):
    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def get_registries(self) -> dict[str, Any]:
        """List all Docker registries."""
        return project_registries(self._get("registries"))

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def get_registry(self, registry_id: int) -> RegistryView:
        """Get a specific registry."""
        return project_registry(self._get(f"registries/{registry_id}"))

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def create_registry(
        self, name: str, registry_type: int, url: str, **kwargs
    ) -> dict:
        """Create a registry. Types: 1=Quay, 2=Azure, 3=Custom, 4=GitLab, 5=ProGet, 6=DockerHub, 7=ECR, 8=GitHub."""
        data = {"Name": name, "Type": registry_type, "URL": url, **kwargs}
        return self._post("registries", data=data)

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def update_registry(self, registry_id: int, **kwargs) -> dict:
        """Update a registry."""
        return self._put(f"registries/{registry_id}", data=kwargs)

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def delete_registry(self, registry_id: int) -> bool:
        """Delete a registry."""
        return self._delete(f"registries/{registry_id}")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011, CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def configure_registry(self, registry_id: int, **kwargs) -> RegistryConfigureView:
        """Configure registry access for an environment."""
        self._post(f"registries/{registry_id}/configure", data=kwargs)
        return project_registry_configure()

    def ping_registry(self) -> dict:
        """Test registry connectivity."""
        return self._get("registries/ping")
