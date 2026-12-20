#!/usr/bin/env python
from typing import Any

from portainer_agent.api.api_client_base import BaseApiClient
from portainer_agent.api.api_models import (
    SettingsView,
    WebhookView,
    project_settings,
    project_webhooks,
)


class Api(BaseApiClient):
    def get_status(self) -> dict:
        """Get Portainer instance status."""
        return self._get("status")

    def get_system_info(self) -> dict:
        """Get system information."""
        return self._get("system/info")

    def get_system_status(self) -> dict:
        """Get detailed system status."""
        return self._get("system/status")

    def get_system_version(self) -> dict:
        """Get Portainer version information."""
        return self._get("system/version")

    def get_system_nodes(self) -> Any:
        """Get system nodes."""
        return self._get("system/nodes")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def upgrade_system(self) -> dict:
        """Trigger a system upgrade."""
        return self._post("system/upgrade")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def get_settings(self) -> SettingsView:
        """Get Portainer settings."""
        return project_settings(self._get("settings"))

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def update_settings(self, settings: dict[str, Any]) -> dict:
        """Update Portainer settings with the given settings object."""
        return self._put("settings", data=settings)

    def get_public_settings(self) -> dict:
        """Get public (unauthenticated) settings."""
        return self._get("settings/public")

    def get_ssl_settings(self) -> dict:
        """Get SSL settings."""
        return self._get("ssl")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def update_ssl_settings(
        self,
        cert: str | None = None,
        key: str | None = None,
        http_enabled: bool | None = None,
    ) -> dict:
        """Update SSL settings: certificate, private key and whether HTTP stays enabled."""
        body = {
            "cert": cert,
            "key": key,
            "httpEnabled": http_enabled,
        }
        return self._put("ssl", data={k: v for k, v in body.items() if v is not None})

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def backup(self, password: str = "") -> Any:
        """Create a backup of Portainer data."""
        resp = self.session.post(self._url("backup"), json={"Password": password})
        resp.raise_for_status()
        return resp.content

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def restore(self, file_content: bytes, password: str = "") -> bool:
        """Restore Portainer data from a backup."""
        resp = self.session.post(
            self._url("restore"),
            json={"Password": password, "FileContent": list(file_content)},
        )
        resp.raise_for_status()
        return True

    def get_tags(self) -> Any:
        """List all tags."""
        return self._get("tags")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def create_tag(self, name: str) -> dict:
        """Create a tag."""
        return self._post("tags", data={"Name": name})

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def delete_tag(self, tag_id: int) -> bool:
        """Delete a tag."""
        return self._delete(f"tags/{tag_id}")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def check_ldap(self, settings: dict[str, Any]) -> dict:
        """Check LDAP connectivity with the given LDAP settings object."""
        return self._post("ldap/check", data=settings)

    def get_motd(self) -> dict:
        """Get the message of the day."""
        return self._get("motd")

    def backup_portainer(self, **_unused) -> dict:
        """Portainer's backup is a binary archive that cannot be returned as a tool result."""
        raise NotImplementedError(
            "Portainer backup returns a binary archive; take it from the Portainer "
            "API (POST /api/backup) or the Portainer settings page, not a tool result"
        )

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
    def get_webhooks(self) -> list[WebhookView]:
        """List all webhooks."""
        return project_webhooks(self._get("webhooks"))

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def create_webhook(
        self, resource_id: str, endpoint_id: int, webhook_type: int = 1, **kwargs
    ) -> dict:
        """Create a webhook."""
        data = {
            "ResourceID": resource_id,
            "EndpointID": endpoint_id,
            "WebhookType": webhook_type,
            **kwargs,
        }
        return self._post("webhooks", data=data)

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def update_webhook(self, webhook_id: int, **kwargs) -> dict:
        """Update a webhook."""
        return self._put(f"webhooks/{webhook_id}", data=kwargs)

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def delete_webhook(self, webhook_id: int) -> bool:
        """Delete a webhook."""
        return self._delete(f"webhooks/{webhook_id}")

    # Row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
    def preview_git_file(
        self, repo_url: str, file_path: str = "docker-compose.yml", **kwargs
    ) -> dict:
        """Preview a file from a Git repository."""
        data = {
            "RepositoryURL": repo_url,
            "ComposeFilePathInRepository": file_path,
            **kwargs,
        }
        return self._post("gitops/repo/file/preview", data=data)
