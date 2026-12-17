# Portainer

[Pages](https://knuckles-team.github.io/portainer-agent/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=portainer-agent) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/portainer-agent)](https://pypi.org/project/portainer-agent/) [![License](https://img.shields.io/pypi/l/portainer-agent)](LICENSE) [![CI](https://github.com/Knuckles-Team/portainer-agent/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/portainer-agent/actions/workflows/connector.yml)

Run your Docker, Swarm and Kubernetes environments through Portainer: containers, stacks, images, registries, users and edge devices.

## What you can ask

- Which containers are stopped or unhealthy across all my environments?
- Redeploy the 'web' stack from its Git repository and show me the logs when it is up.
- Show the logs of the last 100 lines of the 'api' container on the production environment.

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Portainer tools")`. Arbora serves this connector as the fleet server `portainer-agent`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `portainer-agent`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install portainer-agent
PORTAINER_URL=https://portainer.example.com PORTAINER_TOKEN=ptr_your-access-token portainer-agent --transport stdio
```

## Example

Returns the environments Portainer manages with their type and status; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "portainer-agent",
        "tool": "portainer_get_endpoints",
        "arguments": {},
    },
)
```

## Tools by purpose

232 tools; 123 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Environments | List, add, update and remove the Docker, Swarm, Kubernetes and edge environments Portainer manages, group them and take snapshots. | `portainer_add_endpoint_to_group`, `portainer_create_endpoint`, `portainer_create_endpoint_group`, `portainer_delete_endpoint`, `portainer_delete_endpoint_group`, `portainer_delete_endpoints`, `portainer_remove_endpoint_association`, `portainer_remove_endpoint_from_group`, `portainer_snapshot_all_endpoints`, `portainer_snapshot_endpoint`, `portainer_update_endpoint`, `portainer_update_endpoint_group`, `portainer_update_endpoint_settings` |
| Containers | List, inspect, start, stop, restart, create and remove containers, read their logs and stats and run commands in them. | `portainer_create_container`, `portainer_create_exec`, `portainer_inspect_exec`, `portainer_prune_containers`, `portainer_remove_container`, `portainer_restart_container`, `portainer_start_container`, `portainer_start_exec`, `portainer_stop_container` |
| Images, networks, volumes and services | Manage Docker images, networks, volumes and Swarm services, and clean up unused ones. | `portainer_create_network`, `portainer_create_volume`, `portainer_prune_images`, `portainer_prune_networks`, `portainer_prune_volumes`, `portainer_remove_image`, `portainer_remove_network`, `portainer_remove_service`, `portainer_remove_volume` |
| Docker host | Read Docker version, system information, disk usage, events and the dashboard of an environment. | none |
| Stacks | Deploy stacks from a file or a Git repository, start, stop, update, redeploy, migrate and delete them, and export all stacks. | `portainer_associate_stack`, `portainer_create_standalone_stack_from_repository`, `portainer_create_standalone_stack_from_string`, `portainer_create_swarm_stack_from_repository`, `portainer_create_swarm_stack_from_string`, `portainer_delete_stack`, `portainer_migrate_stack`, `portainer_redeploy_stack_git`, `portainer_start_stack`, `portainer_stop_stack`, `portainer_update_stack`, `portainer_update_stack_git` |
| Edge computing | Manage edge groups, edge stacks and scheduled edge jobs for remote devices, and read their status and logs. | `portainer_create_edge_group`, `portainer_create_edge_job_from_string`, `portainer_create_edge_stack_from_repository`, `portainer_create_edge_stack_from_string`, `portainer_delete_edge_group`, `portainer_delete_edge_job`, `portainer_delete_edge_stack`, `portainer_update_edge_group`, `portainer_update_edge_job`, `portainer_update_edge_stack` |
| Kubernetes | Read and manage namespaces, workloads, services, ingresses, volumes, nodes, access roles and metrics on Kubernetes environments. | `portainer_create_kubernetes_namespace`, `portainer_create_kubernetes_stack_from_repository`, `portainer_create_kubernetes_stack_from_string`, `portainer_delete_kubernetes_ingresses`, `portainer_delete_kubernetes_namespace`, `portainer_delete_kubernetes_services`, `portainer_delete_kubernetes_volume`, `portainer_drain_kubernetes_node`, `portainer_update_kubernetes_namespace` |
| Helm | Install, roll back and delete Helm releases, browse chart templates and manage your Helm repositories. | `portainer_create_user_helm_repository`, `portainer_delete_helm_release`, `portainer_delete_user_helm_repository`, `portainer_install_helm_chart`, `portainer_rollback_helm_release` |
| App templates | Manage custom application templates, including ones kept in a Git repository, and read the built-in templates. | `portainer_create_custom_template_from_repository`, `portainer_create_custom_template_from_string`, `portainer_delete_custom_template`, `portainer_update_custom_template` |
| Registries | Add, configure, test and remove container registries. | `portainer_configure_registry`, `portainer_create_registry`, `portainer_delete_registry`, `portainer_update_registry` |
| Users, teams and access | Manage users, teams, memberships, roles, access control on resources, access tokens and Git credentials, and sign in or out. | `portainer_change_user_password`, `portainer_create_resource_control`, `portainer_create_team`, `portainer_create_team_membership`, `portainer_create_user`, `portainer_create_user_git_credential`, `portainer_create_user_token`, `portainer_delete_resource_control`, `portainer_delete_team`, `portainer_delete_team_membership`, `portainer_delete_user`, `portainer_delete_user_git_credential`, `portainer_delete_user_token`, `portainer_logout`, `portainer_update_resource_control`, `portainer_update_team`, `portainer_update_team_membership`, `portainer_update_user`, `portainer_update_user_git_credential` |
| Tags and webhooks | Manage tags and webhooks and preview a file from a Git repository. | `portainer_create_tag`, `portainer_create_webhook`, `portainer_delete_tag`, `portainer_delete_webhook`, `portainer_update_webhook` |
| Portainer server | Read and change server settings, SSL and status, make backups and restores, set up the first admin and upgrade Portainer. | `portainer_backup`, `portainer_backup_portainer`, `portainer_init_admin`, `portainer_restore`, `portainer_system_raw_request`, `portainer_update_settings`, `portainer_update_ssl_settings`, `portainer_upgrade_system` |
| Knowledge graph | Load environments and containers into the knowledge graph. | `portainer_ingest_containers`, `portainer_ingest_environments` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `PORTAINER_URL` | yes | Address of your Portainer server. |
| `PORTAINER_TOKEN` | yes | A Portainer access token. |
| `PORTAINER_GIT_USERNAME` | no | Git account name used when stacks are deployed from a private repository. |
| `PORTAINER_GIT_TOKEN` | no | Git access token that goes with it. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
