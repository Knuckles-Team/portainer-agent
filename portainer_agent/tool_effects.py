#!/usr/bin/env python
"""The served effect closure of portainer-agent: one mechanism, two spec rows.

Spec rows:

- ``CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011`` — every read tool returning
  configuration or credential-capable data serves a closed named output
  model (the models and allowlist projections live in
  ``portainer_agent/api/api_models.py``), and value-bearing tools are
  destructive.
- ``CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012`` — every write tool is
  explicitly declared destructive and every served tool carries the fleet
  effect annotation, through this one module plus an enumeration test over
  all served tools.

The mechanism has three parts, none of them a name-token guess:

1. ``EFFECTS`` — an explicit table from EVERY served tool name to its served
   effect (``read`` or ``write``): a clean read is served ``read_only_hint``
   true and ``destructive_hint`` false; a table write — every write by the
   fleet name/verb rule, every value-bearing tool (``VALUE_BEARING``), and
   every read whose Api method sends a write verb (``WRITE_VERB_READS``) or
   a local filesystem side effect (``LOCAL_SIDE_EFFECT_READS``) — is served
   ``read_only_hint`` false and ``destructive_hint`` true, because the
   declaration beats the name and destructive means nothing while read-only.
   Only provably clean reads stay ``read``.
2. The import-time declaration pass (``declare_effects``) — applies
   ``scion_sdk.mcp.destructive.destructive_operation`` to the Api method of
   every table write, so each declared tool is gated behind a live caller
   confirmation at call time.
3. The post-registration annotation pass (``enforce_served_effects``, run
   as a ``Connector`` extra registration on every serve path) — aligns
   every served tool's annotations with the table and assigns each modeled
   read's closed JSON schema (fixed ``properties``, ``additionalProperties``
   false) to the served ``output_schema``. A served tool missing from the
   table raises: the surface fails closed, never silently.
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil
from typing import Any, cast

from mcp.types import ToolAnnotations
from pydantic import TypeAdapter
from scion_sdk.mcp.destructive import destructive_operation
from scion_sdk.mcp.tool_surface import registered_tools

from portainer_agent.api import api_models

READ = "read"
WRITE = "write"

#: The explicit effect table over EVERY served tool: each tool's SERVED
#: effect, reviewed by hand against the fleet effect-check's name/verb
#: classification. The enumeration test
#: ``tests/test_tool_effects.py::test_every_served_tool_matches_the_effect_table``
#: asserts the served surface equals these keys and the served annotations
#: equal these values.
EFFECTS: dict[str, str] = {
    "portainer_add_endpoint_to_group": "write",
    "portainer_associate_stack": "write",
    "portainer_authenticate": "write",
    "portainer_backup": "write",
    "portainer_backup_portainer": "read",
    "portainer_change_user_password": "write",
    "portainer_check_admin_init": "write",
    "portainer_check_ldap": "write",
    "portainer_configure_registry": "write",
    "portainer_create_container": "write",
    "portainer_create_custom_template_from_repository": "write",
    "portainer_create_custom_template_from_string": "write",
    "portainer_create_edge_group": "write",
    "portainer_create_edge_job_from_string": "write",
    "portainer_create_edge_stack_from_repository": "write",
    "portainer_create_edge_stack_from_string": "write",
    "portainer_create_endpoint": "write",
    "portainer_create_endpoint_group": "write",
    "portainer_create_exec": "write",
    "portainer_create_kubernetes_namespace": "write",
    "portainer_create_kubernetes_stack_from_repository": "write",
    "portainer_create_kubernetes_stack_from_string": "write",
    "portainer_create_network": "write",
    "portainer_create_registry": "write",
    "portainer_create_resource_control": "write",
    "portainer_create_standalone_stack_from_repository": "write",
    "portainer_create_standalone_stack_from_string": "write",
    "portainer_create_swarm_stack_from_repository": "write",
    "portainer_create_swarm_stack_from_string": "write",
    "portainer_create_tag": "write",
    "portainer_create_team": "write",
    "portainer_create_team_membership": "write",
    "portainer_create_user": "write",
    "portainer_create_user_git_credential": "write",
    "portainer_create_user_helm_repository": "write",
    "portainer_create_user_token": "write",
    "portainer_create_volume": "write",
    "portainer_create_webhook": "write",
    "portainer_delete_custom_template": "write",
    "portainer_delete_edge_group": "write",
    "portainer_delete_edge_job": "write",
    "portainer_delete_edge_stack": "write",
    "portainer_delete_endpoint": "write",
    "portainer_delete_endpoint_group": "write",
    "portainer_delete_endpoints": "write",
    "portainer_delete_helm_release": "write",
    "portainer_delete_kubernetes_ingresses": "write",
    "portainer_delete_kubernetes_namespace": "write",
    "portainer_delete_kubernetes_services": "write",
    "portainer_delete_kubernetes_volume": "write",
    "portainer_delete_registry": "write",
    "portainer_delete_resource_control": "write",
    "portainer_delete_stack": "write",
    "portainer_delete_tag": "write",
    "portainer_delete_team": "write",
    "portainer_delete_team_membership": "write",
    "portainer_delete_user": "write",
    "portainer_delete_user_git_credential": "write",
    "portainer_delete_user_helm_repository": "write",
    "portainer_delete_user_token": "write",
    "portainer_delete_webhook": "write",
    "portainer_describe_kubernetes_resource": "write",
    "portainer_docker_get_system_df": "read",
    "portainer_drain_kubernetes_node": "write",
    "portainer_export_all_stacks": "write",
    "portainer_get_container_gpus": "read",
    "portainer_get_container_logs": "read",
    "portainer_get_container_stats": "read",
    "portainer_get_current_user": "read",
    "portainer_get_custom_template": "write",
    "portainer_get_custom_template_file": "write",
    "portainer_get_custom_templates": "write",
    "portainer_get_docker_dashboard": "read",
    "portainer_get_docker_df": "read",
    "portainer_get_docker_events": "read",
    "portainer_get_docker_images": "read",
    "portainer_get_docker_info": "read",
    "portainer_get_docker_version": "read",
    "portainer_get_edge_group": "read",
    "portainer_get_edge_groups": "read",
    "portainer_get_edge_job": "read",
    "portainer_get_edge_job_file": "write",
    "portainer_get_edge_job_task_logs": "read",
    "portainer_get_edge_job_tasks": "read",
    "portainer_get_edge_jobs": "read",
    "portainer_get_edge_stack": "read",
    "portainer_get_edge_stack_file": "write",
    "portainer_get_edge_stack_status": "read",
    "portainer_get_edge_stacks": "read",
    "portainer_get_endpoint": "read",
    "portainer_get_endpoint_group": "read",
    "portainer_get_endpoint_groups": "read",
    "portainer_get_endpoint_registries": "read",
    "portainer_get_endpoint_relations": "read",
    "portainer_get_endpoint_settings": "read",
    "portainer_get_endpoints": "read",
    "portainer_get_helm_release_history": "read",
    "portainer_get_helm_releases": "read",
    "portainer_get_helm_templates": "read",
    "portainer_get_image_history": "read",
    "portainer_get_kubernetes_application_count": "read",
    "portainer_get_kubernetes_applications": "read",
    "portainer_get_kubernetes_cluster_role_bindings": "read",
    "portainer_get_kubernetes_cluster_roles": "read",
    "portainer_get_kubernetes_config": "read",
    "portainer_get_kubernetes_configmap_count": "read",
    "portainer_get_kubernetes_configmaps": "read",
    "portainer_get_kubernetes_cron_jobs": "read",
    "portainer_get_kubernetes_dashboard": "read",
    "portainer_get_kubernetes_events": "read",
    "portainer_get_kubernetes_ingress_controllers": "read",
    "portainer_get_kubernetes_ingress_count": "read",
    "portainer_get_kubernetes_ingresses": "read",
    "portainer_get_kubernetes_jobs": "read",
    "portainer_get_kubernetes_max_resource_limits": "read",
    "portainer_get_kubernetes_metrics_applications": "read",
    "portainer_get_kubernetes_metrics_node": "read",
    "portainer_get_kubernetes_metrics_nodes": "read",
    "portainer_get_kubernetes_namespace": "read",
    "portainer_get_kubernetes_namespace_count": "read",
    "portainer_get_kubernetes_namespace_events": "read",
    "portainer_get_kubernetes_namespace_services": "read",
    "portainer_get_kubernetes_namespaces": "read",
    "portainer_get_kubernetes_nodes_limits": "read",
    "portainer_get_kubernetes_rbac_enabled": "read",
    "portainer_get_kubernetes_role_bindings": "read",
    "portainer_get_kubernetes_roles": "read",
    "portainer_get_kubernetes_secret_count": "read",
    "portainer_get_kubernetes_secrets": "read",
    "portainer_get_kubernetes_service_accounts": "write",
    "portainer_get_kubernetes_service_count": "read",
    "portainer_get_kubernetes_services": "read",
    "portainer_get_kubernetes_volume_count": "read",
    "portainer_get_kubernetes_volumes": "read",
    "portainer_get_motd": "read",
    "portainer_get_public_settings": "read",
    "portainer_get_registries": "read",
    "portainer_get_registry": "read",
    "portainer_get_resource_controls": "read",
    "portainer_get_roles": "read",
    "portainer_get_service_logs": "read",
    "portainer_get_settings": "read",
    "portainer_get_ssl_settings": "read",
    "portainer_get_stack": "write",
    "portainer_get_stack_by_name": "write",
    "portainer_get_stack_file": "write",
    "portainer_get_stack_logs": "read",
    "portainer_get_stacks": "read",
    "portainer_get_status": "read",
    "portainer_get_system_info": "read",
    "portainer_get_system_nodes": "read",
    "portainer_get_system_status": "read",
    "portainer_get_system_version": "read",
    "portainer_get_tags": "read",
    "portainer_get_team": "read",
    "portainer_get_team_memberships": "read",
    "portainer_get_team_memberships_by_team": "read",
    "portainer_get_teams": "read",
    "portainer_get_template_file": "read",
    "portainer_get_templates": "read",
    "portainer_get_user": "read",
    "portainer_get_user_git_credential": "read",
    "portainer_get_user_git_credentials": "read",
    "portainer_get_user_helm_repositories": "read",
    "portainer_get_user_memberships": "read",
    "portainer_get_user_tokens": "read",
    "portainer_get_users": "read",
    "portainer_get_webhooks": "read",
    "portainer_git_fetch_custom_template": "write",
    "portainer_ingest_containers": "write",
    "portainer_ingest_environments": "write",
    "portainer_init_admin": "write",
    "portainer_inspect_container": "write",
    "portainer_inspect_exec": "read",
    "portainer_inspect_image": "read",
    "portainer_inspect_network": "read",
    "portainer_inspect_service": "write",
    "portainer_inspect_volume": "read",
    "portainer_install_helm_chart": "write",
    "portainer_list_containers": "read",
    "portainer_list_images": "read",
    "portainer_list_networks": "read",
    "portainer_list_services": "write",
    "portainer_list_volumes": "read",
    "portainer_logout": "write",
    "portainer_migrate_stack": "write",
    "portainer_ping_registry": "read",
    "portainer_preview_git_file": "write",
    "portainer_prune_containers": "write",
    "portainer_prune_images": "write",
    "portainer_prune_networks": "write",
    "portainer_prune_volumes": "write",
    "portainer_redeploy_stack_git": "write",
    "portainer_remove_container": "write",
    "portainer_remove_endpoint_association": "write",
    "portainer_remove_endpoint_from_group": "write",
    "portainer_remove_image": "write",
    "portainer_remove_network": "write",
    "portainer_remove_service": "write",
    "portainer_remove_volume": "write",
    "portainer_restart_container": "write",
    "portainer_restore": "write",
    "portainer_rollback_helm_release": "write",
    "portainer_snapshot_all_endpoints": "write",
    "portainer_snapshot_endpoint": "write",
    "portainer_start_container": "write",
    "portainer_start_exec": "write",
    "portainer_start_stack": "write",
    "portainer_stop_container": "write",
    "portainer_stop_stack": "write",
    "portainer_system_raw_request": "write",
    "portainer_update_custom_template": "write",
    "portainer_update_edge_group": "write",
    "portainer_update_edge_job": "write",
    "portainer_update_edge_stack": "write",
    "portainer_update_endpoint": "write",
    "portainer_update_endpoint_group": "write",
    "portainer_update_endpoint_settings": "write",
    "portainer_update_kubernetes_namespace": "write",
    "portainer_update_registry": "write",
    "portainer_update_resource_control": "write",
    "portainer_update_settings": "write",
    "portainer_update_ssl_settings": "write",
    "portainer_update_stack": "write",
    "portainer_update_stack_git": "write",
    "portainer_update_team": "write",
    "portainer_update_team_membership": "write",
    "portainer_update_user": "write",
    "portainer_update_user_git_credential": "write",
    "portainer_update_webhook": "write",
    "portainer_upgrade_system": "write",
    "portainer_validate_oauth": "write",
}

#: Tools that return a value which can be a credential (row R011):
#: authenticate and validate_oauth answer a session token; a stack record
#: carries its Env values; a container, a service and a compose, job or
#: template file carry environment values; a custom template carries Git
#: credentials; describing a Kubernetes configmap prints its data; the shape
#: of a service account reply is not documented for this route. Each returns
#: its real content and is served destructive, so the caller is asked first.
#: A read whose projection drops every such value is not here: it is a read.
VALUE_BEARING: frozenset[str] = frozenset(
    {
        "portainer_associate_stack",
        "portainer_authenticate",
        "portainer_describe_kubernetes_resource",
        "portainer_get_custom_template",
        "portainer_get_custom_template_file",
        "portainer_get_custom_templates",
        "portainer_get_edge_job_file",
        "portainer_get_edge_stack_file",
        "portainer_get_kubernetes_service_accounts",
        "portainer_get_stack",
        "portainer_get_stack_by_name",
        "portainer_get_stack_file",
        "portainer_inspect_container",
        "portainer_inspect_service",
        "portainer_list_services",
        "portainer_validate_oauth",
    }
)

#: Hand-written tools with no Api method to declare (row R012): the raw
#: request sends any verb, and the ingest tools write to the knowledge graph.
#: The declaration is applied to the served function, which asks through
#: ``guard_destructive`` itself.
HAND_WRITTEN_WRITES: frozenset[str] = frozenset(
    {
        "portainer_ingest_containers",
        "portainer_ingest_environments",
        "portainer_system_raw_request",
    }
)

#: Reads the fleet name rule classed ``read`` whose Api method sends a write
#: verb (POST/PUT/PATCH/DELETE): not provably clean, so table writes (row
#: R012) served destructive.
WRITE_VERB_READS: frozenset[str] = frozenset(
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

#: Reads with a local filesystem side effect (export_all_stacks writes every
#: stack's compose file into the server filesystem): not provably clean, so
#: a table write (row R012) served destructive.
LOCAL_SIDE_EFFECT_READS: frozenset[str] = frozenset(
    {
        "portainer_export_all_stacks",
    }
)

#: Every tool carrying the explicit declaration on its Api method: exactly
#: the table writes with one. The sets above are the documented reason each
#: declared read is a table write; the table is the single source of truth.
DECLARED: frozenset[str] = frozenset(
    tool
    for tool, effect in EFFECTS.items()
    if effect == WRITE and tool not in HAND_WRITTEN_WRITES
)

#: The closed named output model of every modeled read (row R011): the served
#: output_schema is the model rendered closed. Field sets are the documented
#: upstream allowlists in ``portainer_agent/api/api_models.py``.
CLOSED_OUTPUT_MODELS: dict[str, type] = {
    "portainer_get_kubernetes_config": api_models.KubernetesConfigView,
    "portainer_get_kubernetes_configmaps": api_models.KubernetesConfigMapView,
    "portainer_get_kubernetes_configmap_count": api_models.KubernetesConfigMapCountView,
    "portainer_get_kubernetes_secrets": api_models.KubernetesSecretMapView,
    "portainer_get_kubernetes_applications": api_models.KubernetesApplicationView,
    "portainer_get_settings": api_models.SettingsView,
    "portainer_get_user_git_credential": api_models.GitCredentialView,
    "portainer_get_user_git_credentials": api_models.GitCredentialView,
    "portainer_configure_registry": api_models.RegistryConfigureView,
    "portainer_get_registries": api_models.RegistryView,
    "portainer_get_registry": api_models.RegistryView,
    "portainer_get_endpoint_registries": api_models.RegistryView,
    "portainer_get_user_tokens": api_models.ApiTokenView,
    "portainer_get_webhooks": api_models.WebhookView,
}

#: The modeled reads whose upstream body is an array: served as an object with
#: the picked records in ``items`` and their number in ``count``.
LIST_MODELS: frozenset[str] = frozenset(
    {
        "portainer_get_kubernetes_configmaps",
        "portainer_get_kubernetes_secrets",
        "portainer_get_kubernetes_applications",
        "portainer_get_user_git_credentials",
        "portainer_get_registries",
        "portainer_get_endpoint_registries",
        "portainer_get_user_tokens",
        "portainer_get_webhooks",
    }
)


def _api_method_functions() -> dict[str, list[Any]]:
    """Every public Api method by name, over the classes defined in the
    ``portainer_agent.api`` package — the fleet effect-check's own scan."""
    api_pkg = importlib.import_module("portainer_agent.api")
    found: dict[str, list[Any]] = {}
    for module_info in pkgutil.iter_modules(api_pkg.__path__):
        try:
            mod = importlib.import_module(f"portainer_agent.api.{module_info.name}")
        except ImportError:
            continue
        for _, cls in inspect.getmembers(mod, inspect.isclass):
            if cls.__module__ != mod.__name__:
                continue
            for name, fn in vars(cls).items():
                if callable(fn) and not name.startswith("_"):
                    found.setdefault(name, []).append(fn)
    return found


def resolve_api_method(tool_name: str) -> str:
    """The Api method name the fleet effect-check resolves a served tool to
    (``tool.endswith("_" + method)`` over the package scan, first match)."""
    functions = _api_method_functions()
    for method_name in functions:
        if tool_name.endswith("_" + method_name) or tool_name == method_name:
            return method_name
    raise KeyError(f"served tool {tool_name!r} resolves to no Api method")


def declare_effects() -> None:
    """Import-time pass: declare every declared tool's Api method explicitly
    destructive (row R012; value-bearing tools under row R011). Marking every
    definition of the resolved method name covers both the fleet check's
    scan and the SDK registration's MRO lookup of the facade class."""
    functions = _api_method_functions()
    for tool_name in sorted(DECLARED):
        method_name = resolve_api_method(tool_name)
        for fn in functions[method_name]:
            destructive_operation(fn)


def _close(node: Any) -> Any:
    """Close every object node of a rendered schema and drop ``required``
    (the allowlist pick serves only the fields the upstream body carried)."""
    if isinstance(node, dict):
        if node.get("type") == "object":
            node["additionalProperties"] = False
            node.pop("required", None)
        for value in node.values():
            _close(value)
    elif isinstance(node, list):
        for item in node:
            _close(item)
    return node


def closed_object_schema(model: type) -> dict[str, Any]:
    """The closed served output schema of one object model: the model's fixed
    properties, nothing else, the model named by its title."""
    schema = TypeAdapter(model).json_schema()
    return cast(dict[str, Any], _close(schema))


def closed_list_schema(model: type) -> dict[str, Any]:
    """The closed served output schema of one array model: records and count."""
    items = _close(TypeAdapter(model).json_schema())
    return {
        "title": f"{model.__name__}List",
        "type": "object",
        "properties": {
            "items": {"type": "array", "items": items},
            "count": {"type": "integer"},
        },
        "required": ["items", "count"],
        "additionalProperties": False,
    }


#: Field names from which the SDK recognises a record.
_RECORD_KEYS = frozenset({"id", "key", "name", "number", "slug", "uuid"})


def tool_only_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """The same schema, not offered to the graph as a data resource.

    The SDK turns every read whose schema describes keyed records into a data
    resource, and refuses the connector pack when no ontology class matches.
    A closed reply is for the caller; publishing its records to the graph is a
    separate decision. ``allOf`` with one member means the same to a client and
    keeps the read out of that derivation.
    """
    properties = {
        name: {"allOf": [value]}
        if value.get("type") == "array" or name in _RECORD_KEYS or name.endswith("_id")
        else value
        for name, value in schema["properties"].items()
    }
    return {**schema, "properties": properties}


def enforce_served_effects(mcp: Any) -> None:
    """Post-registration pass: align every served tool with the effect table
    and serve each modeled read's closed schema, in place. A served tool
    missing from the table raises — the surface fails closed."""
    for tool_name, component in registered_tools(mcp).items():
        if tool_name not in EFFECTS:
            raise KeyError(
                f"served tool {tool_name!r} is missing from the effect table; "
                "classify it in portainer_agent/tool_effects.py"
            )
        effect = EFFECTS[tool_name]
        current = component.annotations
        component.annotations = ToolAnnotations(
            title=(current.title if current is not None else None)
            or tool_name.replace("_", " ").capitalize(),
            read_only_hint=effect == READ,
            destructive_hint=effect == WRITE,
            idempotent_hint=current.idempotent_hint if current is not None else None,
            open_world_hint=current.open_world_hint if current is not None else True,
        )
        if tool_name in HAND_WRITTEN_WRITES:
            destructive_operation(component.fn)
        model = CLOSED_OUTPUT_MODELS.get(tool_name)
        if model is not None:
            component.output_schema = tool_only_schema(
                closed_list_schema(model)
                if tool_name in LIST_MODELS
                else closed_object_schema(model)
            )


def register_tool_effects(context: Any) -> None:
    """The connector extra-registration: align the served surface after
    registration, on every serve path that runs the connector's hooks."""
    enforce_served_effects(context.server)


declare_effects()
