"""CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011 + R012: the served effect closure.

R011 (``test_config_reads_serve_closed_named_models``): every modeled read
serves a closed named output model whose field set is the documented
upstream allowlist; no field is named secret, token, password, key or
credential; a run-time-minted secret-like field of a fake upstream body is
dropped before the reply leaves the connector (the Api method returns the
allowlist pick, never the raw upstream body). The optional-YAML guard of
the kubeconfig projection is covered too
(``test_the_kubeconfig_projection_refuses_a_yaml_body_without_a_parser``):
with the yaml import halted the module fails closed on a YAML body, so the
guard's import fallback carries no uncovered line.

R012 (``test_every_served_tool_matches_the_effect_table``): the explicit
tool-to-effect table covers every served tool and the served annotations
equal it; every table write and every value-bearing tool carries the
explicit ``@destructive_operation`` declaration on its Api method and a
``# Row:`` comment above it. The expected sets are hardcoded here, so
removing a declaration or editing the mechanism table fails this test.
"""

from __future__ import annotations

import asyncio
import importlib.util
import re
import secrets
import sys
from pathlib import Path
from typing import Any

import pytest
from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import is_declared_destructive

import portainer_agent.tool_effects as tool_effects
from portainer_agent.api import api_models
from portainer_agent.api.api_client_kubernetes import Api as KubernetesApi
from portainer_agent.api.api_client_system import Api as SystemApi
from portainer_agent.api.api_client_users import Api as UsersApi

ROOT = Path(__file__).resolve().parents[1]
API_DIR = ROOT / "portainer_agent" / "api"

# The documented upstream allowlist of every closed model, hardcoded so a
# field added to or removed from a model fails this test (the models live in
# portainer_agent/api/api_models.py, fields documented from the pinned
# Portainer CE swagger 2.45 and the vendored PortainerEE API 2.39.0 refs).
EXPECTED_MODEL_FIELDS: dict[str, tuple[str, ...]] = {
    "KubernetesClusterView": ("name", "server"),
    "KubernetesContextView": ("name", "cluster", "user", "namespace"),
    "KubernetesConfigView": (
        "kind",
        "api_version",
        "current_context",
        "clusters",
        "contexts",
    ),
    "KubernetesConfigMapView": ("Name", "Namespace", "UID", "CreationDate", "IsUsed"),
    "KubernetesSecretMapView": ("Name", "Namespace", "UID", "CreationDate", "IsUsed"),
    "KubernetesConfigMapCountView": ("count",),
    "KubernetesApplicationView": (
        "Id",
        "Name",
        "Namespace",
        "Kind",
        "ApplicationType",
        "DeploymentType",
        "Image",
        "Status",
        "CreationDate",
        "Uid",
        "RunningPodsCount",
        "TotalPodsCount",
    ),
    "GitCredentialView": (
        "id",
        "name",
        "username",
        "authorizationType",
        "creationDate",
        "userId",
    ),
    "RegistryConfigureView": ("configured",),
    "SettingsView": (
        "AllowBindMountsForRegularUsers",
        "AllowContainerCapabilitiesForRegularUsers",
        "AllowDeviceMappingForRegularUsers",
        "AllowHostNamespaceForRegularUsers",
        "AllowPrivilegedModeForRegularUsers",
        "AllowStackManagementForRegularUsers",
        "AllowVolumeBrowserForRegularUsers",
        "DisplayDonationHeader",
        "DisplayExternalContributors",
        "EnableEdgeComputeFeatures",
        "EnableHostManagementFeatures",
        "EnforceEdgeID",
        "ForceSecureCookies",
        "IsDockerDesktopExtension",
        "TrustOnFirstConnect",
        "EdgeAgentCheckinInterval",
        "EdgePortainerUrl",
        "HelmRepositoryURL",
        "KubeconfigExpiry",
        "KubectlShellImage",
        "LogoURL",
        "SnapshotInterval",
        "TemplatesURL",
        "UserSessionTimeout",
    ),
    "RegistryView": ("Id", "Name", "Type", "URL", "BaseURL"),
    "WebhookView": ("Id", "EndpointId", "RegistryId", "ResourceId", "Type"),
}

# The value-bearing tools, hardcoded: removing one from the mechanism fails
# this test (row R011: a read whose response can hold a secret-capable value
# is declared destructive, never assumed clean).
EXPECTED_VALUE_BEARING = frozenset(
    {
        "portainer_authenticate",
        "portainer_validate_oauth",
        "portainer_get_kubernetes_config",
        "portainer_get_kubernetes_configmaps",
        "portainer_get_kubernetes_secrets",
        "portainer_get_kubernetes_applications",
        "portainer_get_kubernetes_service_accounts",
        "portainer_get_settings",
        "portainer_get_user_git_credential",
        "portainer_get_user_git_credentials",
        "portainer_associate_stack",
        "portainer_get_stacks",
        "portainer_get_stack",
        "portainer_get_stack_by_name",
        "portainer_get_registries",
        "portainer_get_registry",
        "portainer_get_endpoint_registries",
        "portainer_get_webhooks",
    }
)

# The reads whose Api method sends a write verb, hardcoded (row R012: only
# provably clean reads stay read).
EXPECTED_WRITE_VERB_READS = frozenset(
    {
        "portainer_change_user_password",
        "portainer_check_ldap",
        "portainer_configure_registry",
        "portainer_drain_kubernetes_node",
        "portainer_git_fetch_custom_template",
        "portainer_install_helm_chart",
        "portainer_migrate_stack",
        "portainer_preview_git_file",
        "portainer_prune_containers",
        "portainer_prune_images",
        "portainer_prune_networks",
        "portainer_prune_volumes",
        "portainer_redeploy_stack_git",
        "portainer_rollback_helm_release",
        "portainer_snapshot_all_endpoints",
        "portainer_snapshot_endpoint",
        "portainer_upgrade_system",
    }
)

# The reads with a local filesystem side effect, hardcoded (row R012).
EXPECTED_LOCAL_SIDE_EFFECT_READS = frozenset(
    {
        "portainer_export_all_stacks",
    }
)

BANNED_FIELD_WORDS = ("secret", "token", "password", "key", "credential")


def _served_tools() -> dict[str, Any]:
    _args, mcp = build_server(
        "portainer_agent", command_args=["--transport", "stdio", "--auth-type", "none"]
    )

    async def listed() -> dict[str, Any]:
        return {t.name: t for t in await mcp.list_tools()}

    return asyncio.run(listed())


def _walk_nodes(node: Any):
    """Every JSON-Schema node of a rendered schema."""
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk_nodes(value)
    elif isinstance(node, list):
        for item in node:
            yield from _walk_nodes(item)


def _contains_value(node: Any, needle: str) -> bool:
    """True when the run-time-minted value appears anywhere in the reply."""
    if isinstance(node, str):
        return needle in node
    if isinstance(node, dict):
        return any(_contains_value(value, needle) for value in node.values())
    if isinstance(node, (list, tuple)):
        return any(_contains_value(item, needle) for item in node)
    return False


def _stubbed(api_cls: type, **calls: Any) -> Any:
    """An Api instance whose HTTP layer answers one canned body per call."""
    api = api_cls.__new__(api_cls)
    for name, body in calls.items():
        setattr(api, name, lambda _path, _body=body: _body)
    return api


# spec: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011
def test_config_reads_serve_closed_named_models():
    served = _served_tools()
    models = tool_effects.CLOSED_OUTPUT_MODELS
    assert models, "no closed output models are registered"

    # Every model's fixed field set is the documented upstream allowlist.
    for model_name, fields in EXPECTED_MODEL_FIELDS.items():
        model = getattr(api_models, model_name, None)
        assert model is not None, f"model {model_name} is missing"
        assert tuple(model.__annotations__) == fields, model_name

    # No model field is named secret, token, password, key or credential.
    for model_name in EXPECTED_MODEL_FIELDS:
        model = getattr(api_models, model_name)
        for field in model.__annotations__:
            lowered = field.casefold()
            for banned in BANNED_FIELD_WORDS:
                assert banned not in lowered, f"{model_name}.{field} is secret-named"

    # Every modeled read serves its model closed: fixed properties, nothing
    # more, the model named by its title, no open node anywhere.
    for tool_name, model in sorted(models.items()):
        tool = served.get(tool_name)
        assert tool is not None, f"{tool_name} is not served"
        schema = tool.output_schema
        assert schema, f"{tool_name} serves no output schema"
        for node in _walk_nodes(schema):
            assert node.get("additionalProperties") is not True, (
                f"{tool_name} serves an open schema node: {node}"
            )
        if tool_name in tool_effects.LIST_MODELS:
            assert schema.get("type") == "object"
            assert schema.get("additionalProperties") is False
            assert schema.get("x-fastmcp-wrap-result") is True
            assert schema.get("required") == ["result"]
            items = schema["properties"]["result"]["items"]
            assert items.get("type") == "object"
            assert items.get("additionalProperties") is False
            assert set(items.get("properties") or {}) == set(model.__annotations__)
            assert schema.get("title") == f"{model.__name__}List"
        else:
            assert schema.get("type") == "object"
            assert schema.get("additionalProperties") is False
            assert schema.get("title") == model.__name__
            assert set(schema.get("properties") or {}) == set(model.__annotations__)
            assert "required" not in schema

    # A run-time-minted secret-like field of a fake upstream body never
    # leaves the connector: the Api method returns the allowlist pick.
    minted = secrets.token_hex(16)

    # The settings projection drops AgentSecret and every nested block.
    settings_body = {
        "AgentSecret": minted,
        "LDAPSettings": {"Password": minted},
        "OAuthSettings": {},
        "InternalAuthSettings": {},
        "Edge": {},
        "GlobalDeploymentOptions": {},
        "FeatureFlagSettings": {},
        "BlackListedLabels": [],
        "AllowPrivilegedModeForRegularUsers": True,
        "UserSessionTimeout": "8m",
        "FutureSecretField": minted,
    }
    reply = _stubbed(SystemApi, _get=settings_body).get_settings()
    assert set(reply) <= set(EXPECTED_MODEL_FIELDS["SettingsView"])
    assert "AgentSecret" not in reply
    assert not _contains_value(reply, minted), "a minted secret left the connector"

    # The kubeconfig projection keeps structure, never the users' credentials.
    kubeconfig = (
        "apiVersion: v1\n"
        "kind: Config\n"
        "current-context: prod\n"
        "clusters:\n"
        "- name: prod\n"
        "  cluster:\n"
        "    server: https://portainer.example\n"
        "    certificate-authority-data: " + minted + "\n"
        "contexts:\n"
        "- name: prod\n"
        "  context:\n"
        "    cluster: prod\n"
        "    user: prod\n"
        "    namespace: default\n"
        "users:\n"
        "- name: prod\n"
        "  user:\n"
        "    token: " + minted + "\n"
        "    client-key-data: " + minted + "\n"
    )
    reply = _stubbed(KubernetesApi, _get=kubeconfig).get_kubernetes_config()
    assert tuple(reply) == EXPECTED_MODEL_FIELDS["KubernetesConfigView"]
    assert not _contains_value(reply, minted), "a minted credential left the connector"

    # A Git credential projection drops the upstream password.
    git_credential_body = {
        "id": 3,
        "name": "origin",
        "username": "deploy",
        "authorizationType": 0,
        "creationDate": 1700000000,
        "userId": 1,
        "password": minted,
    }
    reply = _stubbed(UsersApi, _get=git_credential_body).get_user_git_credential(1, 3)
    assert tuple(reply) == EXPECTED_MODEL_FIELDS["GitCredentialView"]
    assert not _contains_value(reply, minted), "a minted secret left the connector"


def test_the_kubeconfig_projection_refuses_a_yaml_body_without_a_parser():
    """The optional-YAML guard of the kubeconfig projection fails closed.

    The module imports yaml only when the locked environment ships one (a
    transitive dependency, never required). With the import halted the module
    still loads, ``yaml`` stays None, the JSON document form still projects,
    and a YAML body is refused with a ValueError: the guard's ImportError
    handler runs and the projection never reaches an attribute error on the
    None parser, never serving a body it cannot close.
    """
    spec = importlib.util.spec_from_file_location(
        "api_models_without_yaml", API_DIR / "api_models.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    had_yaml = "yaml" in sys.modules
    previous = sys.modules.get("yaml")
    sys.modules["yaml"] = None
    try:
        spec.loader.exec_module(module)
        assert module.yaml is None
        projected = module.project_kubernetes_config('{"kind": "Config"}')
        assert projected["kind"] == "Config"
        with pytest.raises(ValueError, match="no YAML parser is available"):
            module.project_kubernetes_config("kind: Config\n")
    finally:
        if had_yaml:
            sys.modules["yaml"] = previous
        else:
            sys.modules.pop("yaml", None)


# spec: CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012
def test_every_served_tool_matches_the_effect_table():
    served = _served_tools()
    effects = tool_effects.EFFECTS

    # The table covers every served tool, exactly.
    assert set(effects) == set(served), (
        f"table/surface drift: missing {sorted(set(served) - set(effects))}, "
        f"stale {sorted(set(effects) - set(served))}"
    )

    # The served annotations equal the table: a table read is served
    # read_only and not destructive; a table write is served destructive
    # and not read-only (the declaration beats the name).
    for tool_name, tool in sorted(served.items()):
        effect = effects[tool_name]
        annotations = tool.annotations
        assert annotations is not None, f"{tool_name} serves no annotations"
        assert annotations.read_only_hint is (effect == tool_effects.READ), tool_name
        assert annotations.destructive_hint is (effect == tool_effects.WRITE), tool_name

    # The declared reads are exactly the hardcoded sets: value-bearing,
    # write-verb and local-side-effect reads are table writes, and only
    # provably clean reads stay table reads.
    assert tool_effects.VALUE_BEARING == EXPECTED_VALUE_BEARING
    assert tool_effects.WRITE_VERB_READS == EXPECTED_WRITE_VERB_READS
    assert tool_effects.LOCAL_SIDE_EFFECT_READS == EXPECTED_LOCAL_SIDE_EFFECT_READS
    declared_reads = (
        EXPECTED_VALUE_BEARING
        | EXPECTED_WRITE_VERB_READS
        | EXPECTED_LOCAL_SIDE_EFFECT_READS
    )
    for tool_name in sorted(declared_reads):
        assert effects[tool_name] == tool_effects.WRITE, (
            f"{tool_name} is a declared read but not a table write"
        )

    # Every table write carries the explicit declaration on its Api method
    # (the gate's own resolution), at every definition of the method.
    functions = tool_effects._api_method_functions()
    for tool_name, effect in sorted(effects.items()):
        if effect != tool_effects.WRITE:
            continue
        method = tool_effects.resolve_api_method(tool_name)
        owners = functions[method]
        assert owners, f"{tool_name} resolves to no Api method"
        for owner in owners:
            assert is_declared_destructive(owner), f"{tool_name}: {method} undeclared"

    # Every declared Api method carries its `# Row:` comment.
    for tool_name in sorted(tool_effects.DECLARED):
        method = tool_effects.resolve_api_method(tool_name)
        pattern = re.compile(rf"# Row: [^\n]*\n\s*def {method}\(")
        assert any(
            pattern.search(path.read_text())
            for path in sorted(API_DIR.glob("api_client_*.py"))
        ), f"{tool_name}: Api method {method} has no # Row: comment above it"
