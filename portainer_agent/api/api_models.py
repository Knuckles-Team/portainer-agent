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
except ImportError:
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
    ConfigurationOwner: str


class KubernetesSecretMapView(TypedDict):
    """One secret record; its Data (the secret values) is not picked."""

    Name: str
    Namespace: str
    UID: str
    CreationDate: str
    IsUsed: bool
    ConfigurationOwner: str
    SecretType: str


class KubernetesConfigMapCountView(TypedDict):
    """The bare integer of the count endpoint, with the environment it counts."""

    environment_id: int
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
    AuthenticationMethod: int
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
    """One registry record; AccessToken, Password and provider data are not picked."""

    Id: int
    Name: str
    Type: int
    URL: str
    BaseURL: str
    Authentication: bool
    Username: str


class WebhookView(TypedDict):
    """One webhook record; its Token is not picked."""

    Id: int
    EndpointId: int
    RegistryId: int
    ResourceId: str
    Type: int


class ApiTokenView(TypedDict):
    """One API token record; the digest of the token is not picked."""

    id: int
    userId: int
    description: str
    prefix: str
    dateCreated: int
    lastUsed: int


class SnapshotView(TypedDict):
    """The counters of one environment snapshot, without its raw engine dump."""

    Time: int
    DockerVersion: str
    Swarm: bool
    IsPodman: bool
    NodeCount: int
    TotalCPU: int
    TotalMemory: int
    ContainerCount: int
    RunningContainerCount: int
    StoppedContainerCount: int
    HealthyContainerCount: int
    UnhealthyContainerCount: int
    ImageCount: int
    VolumeCount: int
    ServiceCount: int
    StackCount: int


class EndpointView(TypedDict):
    """One environment; EdgeKey, AzureCredentials and TLSConfig are not picked."""

    Id: int
    Name: str
    Type: int
    URL: str
    PublicURL: str
    Status: int
    GroupId: int
    TagIds: list[int] | None
    ContainerEngine: str
    ComposeSyntaxMaxVersion: str
    EdgeID: str
    EdgeCheckinInterval: int
    LastCheckInDate: int
    Heartbeat: bool
    UserTrusted: bool
    Snapshots: list[SnapshotView] | None


class GitSourceView(TypedDict):
    """Where a stack comes from; the Git credentials are not picked."""

    URL: str
    ReferenceName: str
    ConfigFilePath: str
    ConfigHash: str


class StackView(TypedDict):
    """One stack of the list; only the APP_ID link value of Env is served."""

    Id: int
    Name: str
    Type: int
    Status: int
    EndpointId: int
    SwarmId: str
    Namespace: str
    EntryPoint: str
    CreatedBy: str
    CreationDate: int
    UpdatedBy: str
    UpdateDate: int
    GitConfig: GitSourceView | None
    Env: list[dict[str, str]]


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
    """Pick the model's allowlist out of every record of an upstream array.

    The upstream server answers ``null`` for an empty array.
    """
    if body is None:
        return []
    if not isinstance(body, list):
        raise ValueError(
            f"upstream body is not an array ({type(body).__name__}); "
            "the response cannot be closed"
        )
    return [_pick(item, model) for item in body]


def _page(body: Any, model: type) -> dict[str, Any]:
    """The picked records of an upstream array with their number."""
    items = _pick_list(body, model)
    return {"items": items, "count": len(items)}


def project_configmaps(body: Any) -> dict[str, Any]:
    """Project configmap records onto the documented allowlist."""
    return _page(body, KubernetesConfigMapView)


def project_secrets(body: Any) -> dict[str, Any]:
    """Project secret records onto the documented allowlist (Data dropped)."""
    return _page(body, KubernetesSecretMapView)


def project_applications(body: Any) -> dict[str, Any]:
    """Project application records onto the documented allowlist."""
    return _page(body, KubernetesApplicationView)


def project_configmap_count(
    environment_id: int, body: Any
) -> KubernetesConfigMapCountView:
    """Name the bare integer the configmap count endpoint answers."""
    return {"environment_id": environment_id, "count": int(body)}


def project_api_tokens(body: Any) -> dict[str, Any]:
    """Project API token records onto the allowlist (digests dropped)."""
    return _page(body, ApiTokenView)


def project_endpoint(body: Any) -> dict[str, Any]:
    """Project one environment onto the allowlist (EdgeKey dropped)."""
    view = _pick(body, EndpointView)
    if "Snapshots" in view:
        view["Snapshots"] = _pick_list(view["Snapshots"], SnapshotView)
    return view


def _without_userinfo(url: Any) -> str:
    """A Git remote without a user name or token embedded in it."""
    text = str(url or "")
    scheme, separator, rest = text.partition("://")
    if not separator:
        return text
    host, slash, path = rest.partition("/")
    return f"{scheme}://{host.rpartition('@')[2]}{slash}{path}"


def project_stacks(body: Any) -> list[dict[str, Any]]:
    """Project stack records: Git credentials and Env values are dropped.

    ``APP_ID`` is the public identifier that links a stack to its identity
    client, so it is the one Env value that is served.
    """
    stacks = _pick_list(body, StackView)
    for stack in stacks:
        if stack.get("GitConfig"):
            source = _pick(stack["GitConfig"], GitSourceView)
            stack["GitConfig"] = {**source, "URL": _without_userinfo(source.get("URL"))}
        if "Env" in stack:
            stack["Env"] = [
                {"name": pair["name"], "value": pair["value"]}
                for pair in _entries(stack["Env"])
                if pair.get("name") == "APP_ID" and "value" in pair
            ]
    return stacks


def project_git_credential(body: Any) -> GitCredentialView:
    """Project one Git credential record onto the allowlist (password dropped)."""
    return cast(GitCredentialView, _pick(body, GitCredentialView))


def project_git_credentials(body: Any) -> dict[str, Any]:
    """Project Git credential records onto the allowlist (passwords dropped)."""
    return _page(body, GitCredentialView)


def project_registry_configure() -> RegistryConfigureView:
    """The truthful status of the accepted 204 registry-configure call."""
    return cast(RegistryConfigureView, {"configured": True})


def project_settings(body: Any) -> SettingsView:
    """Project the settings onto the documented scalar allowlist."""
    return cast(SettingsView, _pick(body, SettingsView))


def project_registry(body: Any) -> RegistryView:
    """Project one registry record onto the allowlist (credentials dropped)."""
    return cast(RegistryView, _pick(body, RegistryView))


def project_registries(body: Any) -> dict[str, Any]:
    """Project registry records onto the allowlist (credentials dropped)."""
    return _page(body, RegistryView)


def project_webhooks(body: Any) -> dict[str, Any]:
    """Project webhook records onto the allowlist (tokens dropped)."""
    return _page(body, WebhookView)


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
    context = entry.get("context")
    if not isinstance(context, dict):
        context = {}
    return cast(
        KubernetesContextView,
        {
            "name": str(entry.get("name", "")),
            "cluster": str(context.get("cluster", "")),
            "user": str(context.get("user", "")),
            "namespace": str(context.get("namespace", "")),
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
