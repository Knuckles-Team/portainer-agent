#!/usr/bin/env python
"""Closed named output models for the configuration and credential reads.

Spec row: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011.

Every model here is a named TypedDict with a FIXED field set documented
from the upstream API: the pinned Portainer CE swagger 2.45 definitions and
the repo's vendored PortainerEE API 2.39.0 references (the git-credential
routes are EE-only, absent from the CE swagger). Each projection picks the
documented ALLOWLIST of fields from the upstream body — never a denylist
strip — so a new upstream field, including a secret-like field minted at
run time, cannot leave the connector. A field whose upstream definition is
credential material (a Git credential password, a registry access token, a
kubeconfig user, a Kubernetes secret's Data, the settings AgentSecret, an
oauth session token) is not in any allowlist.

The served output schema is these models rendered closed by the mechanism
module ``portainer_agent.tool_effects`` (row R012): the post-registration
pass assigns each model's closed JSON schema to the served tool, because
``scion_sdk.mcp._method_params._json_return`` does not accept a TypedDict
return hint on Python 3.14.
"""

from __future__ import annotations

import json
from typing import Any, TypedDict, cast

try:  # the locked environment ships pyyaml (via fastmcp-slim); never required
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


class KubernetesClusterView(TypedDict):
    """One kubeconfig cluster entry, without its certificate material."""

    name: str
    server: str


class KubernetesContextView(TypedDict):
    """One kubeconfig context entry; the kubeconfig users hold the credentials."""

    name: str
    cluster: str
    user: str
    namespace: str


class KubernetesConfigView(TypedDict):
    """The projected kubeconfig: structure only, never the users' credentials."""

    kind: str
    api_version: str
    current_context: str
    clusters: list[KubernetesClusterView]
    contexts: list[KubernetesContextView]


class KubernetesConfigMapView(TypedDict):
    """One configmap record; its Data/Labels/Annotations content is not picked."""

    Name: str
    Namespace: str
    UID: str
    CreationDate: str
    IsUsed: bool


class KubernetesSecretMapView(TypedDict):
    """One secret record; its Data (the secret values) is not picked."""

    Name: str
    Namespace: str
    UID: str
    CreationDate: str
    IsUsed: bool


class KubernetesConfigMapCountView(TypedDict):
    """The configmap count endpoint answers a bare integer; the model names it."""

    count: int


class KubernetesApplicationView(TypedDict):
    """One application record; the free-form Configurations Data is not picked."""

    Id: str
    Name: str
    Namespace: str
    Kind: str
    ApplicationType: str
    DeploymentType: str
    Image: str
    Status: str
    CreationDate: str
    Uid: str
    RunningPodsCount: int
    TotalPodsCount: int


class GitCredentialView(TypedDict):
    """One saved Git credential record; the upstream password is not picked."""

    id: int
    name: str
    username: str
    authorizationType: int
    creationDate: int
    userId: int


class AuthenticateView(TypedDict):
    """The documented auth response (auth.authenticateResponse): the session
    token itself. Both /auth and /auth/oauth/validate answer this shape."""

    jwt: str


class RegistryConfigureView(TypedDict):
    """The registry-configure endpoint answers 204 No Content."""

    configured: bool


class SettingsView(TypedDict):
    """The documented scalar settings; AgentSecret and the nested secret-capable
    blocks (LDAP, OAuth, internal auth, edge, deployment options, feature
    flags, blacklisted labels) are not picked."""

    AllowBindMountsForRegularUsers: bool
    AllowContainerCapabilitiesForRegularUsers: bool
    AllowDeviceMappingForRegularUsers: bool
    AllowHostNamespaceForRegularUsers: bool
    AllowPrivilegedModeForRegularUsers: bool
    AllowStackManagementForRegularUsers: bool
    AllowVolumeBrowserForRegularUsers: bool
    DisplayDonationHeader: bool
    DisplayExternalContributors: bool
    EnableEdgeComputeFeatures: bool
    EnableHostManagementFeatures: bool
    EnforceEdgeID: bool
    ForceSecureCookies: bool
    IsDockerDesktopExtension: bool
    TrustOnFirstConnect: bool
    EdgeAgentCheckinInterval: int
    EdgePortainerUrl: str
    HelmRepositoryURL: str
    KubeconfigExpiry: str
    KubectlShellImage: str
    LogoURL: str
    SnapshotInterval: str
    TemplatesURL: str
    UserSessionTimeout: str


class RegistryView(TypedDict):
    """One registry record; AccessToken/AccessTokenExpiry/Password are not picked."""

    Id: int
    Name: str
    Type: int
    URL: str
    BaseURL: str


class WebhookView(TypedDict):
    """One webhook record; its Token is not picked."""

    Id: int
    EndpointId: int
    RegistryId: int
    ResourceId: str
    Type: int


def _keys(model: type) -> tuple[str, ...]:
    """The model's fixed field set, in declaration order."""
    return tuple(model.__annotations__)


def _pick(body: Any, model: type) -> dict[str, Any]:
    """Pick the model's allowlist out of one upstream body — never a strip."""
    if not isinstance(body, dict):
        raise ValueError(
            f"upstream body is not an object ({type(body).__name__}); "
            "the response cannot be closed"
        )
    return {k: body[k] for k in _keys(model) if k in body}


def _pick_list(body: Any, model: type) -> list[dict[str, Any]]:
    """Pick the model's allowlist out of every record of an upstream array."""
    if not isinstance(body, list):
        raise ValueError(
            f"upstream body is not an array ({type(body).__name__}); "
            "the response cannot be closed"
        )
    return [_pick(item, model) for item in body]


def project_configmaps(body: Any) -> list[KubernetesConfigMapView]:
    """Project configmap records onto the documented allowlist."""
    return cast(
        list[KubernetesConfigMapView], _pick_list(body, KubernetesConfigMapView)
    )


def project_secrets(body: Any) -> list[KubernetesSecretMapView]:
    """Project secret records onto the documented allowlist (Data dropped)."""
    return cast(
        list[KubernetesSecretMapView], _pick_list(body, KubernetesSecretMapView)
    )


def project_applications(body: Any) -> list[KubernetesApplicationView]:
    """Project application records onto the documented allowlist."""
    return cast(
        list[KubernetesApplicationView], _pick_list(body, KubernetesApplicationView)
    )


def project_configmap_count(body: Any) -> KubernetesConfigMapCountView:
    """Name the bare integer the configmap count endpoint answers."""
    return cast(KubernetesConfigMapCountView, {"count": int(body)})


def project_git_credential(body: Any) -> GitCredentialView:
    """Project one Git credential record onto the allowlist (password dropped)."""
    return cast(GitCredentialView, _pick(body, GitCredentialView))


def project_git_credentials(body: Any) -> list[GitCredentialView]:
    """Project Git credential records onto the allowlist (passwords dropped)."""
    return cast(list[GitCredentialView], _pick_list(body, GitCredentialView))


def project_authenticate(body: Any) -> AuthenticateView:
    """Project the auth response onto its documented field."""
    return cast(AuthenticateView, _pick(body, AuthenticateView))


def project_registry_configure() -> RegistryConfigureView:
    """The truthful status of the accepted 204 registry-configure call."""
    return cast(RegistryConfigureView, {"configured": True})


def project_settings(body: Any) -> SettingsView:
    """Project the settings onto the documented scalar allowlist."""
    return cast(SettingsView, _pick(body, SettingsView))


def project_registry(body: Any) -> RegistryView:
    """Project one registry record onto the allowlist (credentials dropped)."""
    return cast(RegistryView, _pick(body, RegistryView))


def project_registries(body: Any) -> list[RegistryView]:
    """Project registry records onto the allowlist (credentials dropped)."""
    return cast(list[RegistryView], _pick_list(body, RegistryView))


def project_webhooks(body: Any) -> list[WebhookView]:
    """Project webhook records onto the allowlist (tokens dropped)."""
    return cast(list[WebhookView], _pick_list(body, WebhookView))


def _parse_kubeconfig(body: Any) -> dict[str, Any]:
    """Parse the kubeconfig body (JSON or YAML); refuse what cannot be closed."""
    if isinstance(body, dict):
        return body
    if isinstance(body, str):
        try:
            parsed = json.loads(body)
        except ValueError:
            if yaml is None:
                raise ValueError(
                    "kubeconfig body is not JSON and no YAML parser is available; "
                    "the response cannot be closed"
                ) from None
            parsed = yaml.safe_load(body)
        if isinstance(parsed, dict):
            return cast(dict[str, Any], parsed)
    raise ValueError(
        f"kubeconfig body is not a document ({type(body).__name__}); "
        "the response cannot be closed"
    )


def _entries(value: Any) -> list[dict[str, Any]]:
    """The document entries of a kubeconfig array field, when they are objects."""
    if not isinstance(value, list):
        return []
    return [entry for entry in value if isinstance(entry, dict)]


def _cluster(entry: dict[str, Any]) -> KubernetesClusterView:
    cluster = entry.get("cluster")
    server = cluster.get("server", "") if isinstance(cluster, dict) else ""
    return cast(
        KubernetesClusterView,
        {"name": str(entry.get("name", "")), "server": str(server)},
    )


def _context(entry: dict[str, Any]) -> KubernetesContextView:
    return cast(
        KubernetesContextView,
        {
            "name": str(entry.get("name", "")),
            "cluster": str(entry.get("cluster", "")),
            "user": str(entry.get("user", "")),
            "namespace": str(entry.get("namespace", "")),
        },
    )


def project_kubernetes_config(body: Any) -> KubernetesConfigView:
    """Project the kubeconfig onto structure only — the users' credentials
    (tokens, client keys, client certificates) are never picked."""
    doc = _parse_kubeconfig(body)
    return cast(
        KubernetesConfigView,
        {
            "kind": str(doc.get("kind", "")),
            "api_version": str(doc.get("apiVersion", "")),
            "current_context": str(doc.get("current-context", "")),
            "clusters": [_cluster(c) for c in _entries(doc.get("clusters"))],
            "contexts": [_context(c) for c in _entries(doc.get("contexts"))],
        },
    )
