"""What Portainer provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Run your Docker, Swarm and Kubernetes environments through Portainer: containers, "
        "stacks, images, registries, users and edge devices."
    ),
    asks=(
        "Which containers are stopped or unhealthy across all my environments?",
        "Redeploy the 'web' stack from its Git repository and show me the logs when it is up.",
        "Show the logs of the last 100 lines of the 'api' container on the production environment.",
    ),
    example=ProfileExample(
        tool="portainer_get_endpoints",
        arguments={},
        text="Returns the environments Portainer manages with their type and status; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose='Environments',
            can_do='List, add, update and remove the Docker, Swarm, Kubernetes and edge environments Portainer manages, group them and take snapshots.',
            tools=(
                'portainer_*_endpoint*',
            ),
        ),
        ProfilePurpose(
            purpose='Containers',
            can_do='List, inspect, start, stop, restart, create and remove containers, read their logs and stats and run commands in them.',
            tools=(
                'portainer_get_container_*',
                'portainer_*_exec',
                'portainer_create_container',
                'portainer_remove_container',
                'portainer_restart_container',
                'portainer_start_container',
                'portainer_stop_container',
                'portainer_inspect_container',
                'portainer_list_containers',
                'portainer_prune_containers',
            ),
        ),
        ProfilePurpose(
            purpose='Images, networks, volumes and services',
            can_do='Manage Docker images, networks, volumes and Swarm services, and clean up unused ones.',
            tools=(
                'portainer_list_images',
                'portainer_inspect_image',
                'portainer_remove_image',
                'portainer_prune_images',
                'portainer_get_image_history',
                'portainer_*_network',
                'portainer_*_networks',
                'portainer_create_volume',
                'portainer_inspect_volume',
                'portainer_list_volumes',
                'portainer_remove_volume',
                'portainer_prune_volumes',
                'portainer_list_services',
                'portainer_inspect_service',
                'portainer_remove_service',
                'portainer_get_service_logs',
            ),
        ),
        ProfilePurpose(
            purpose='Docker host',
            can_do='Read Docker version, system information, disk usage, events and the dashboard of an environment.',
            tools=(
                'portainer_get_docker_*',
                'portainer_docker_get_system_df',
            ),
        ),
        ProfilePurpose(
            purpose='Stacks',
            can_do='Deploy stacks from a file or a Git repository, start, stop, update, redeploy, migrate and delete them, and export all stacks.',
            tools=(
                'portainer_associate_stack',
                'portainer_delete_stack',
                'portainer_get_stack',
                'portainer_get_stacks',
                'portainer_get_stack_*',
                'portainer_migrate_stack',
                'portainer_redeploy_stack_git',
                'portainer_start_stack',
                'portainer_stop_stack',
                'portainer_update_stack',
                'portainer_update_stack_git',
                'portainer_create_standalone_stack_*',
                'portainer_create_swarm_stack_*',
                'portainer_export_all_stacks',
            ),
        ),
        ProfilePurpose(
            purpose='Edge computing',
            can_do='Manage edge groups, edge stacks and scheduled edge jobs for remote devices, and read their status and logs.',
            tools=(
                'portainer_*_edge_*',
            ),
        ),
        ProfilePurpose(
            purpose='Kubernetes',
            can_do='Read and manage namespaces, workloads, services, ingresses, volumes, nodes, access roles and metrics on Kubernetes environments.',
            tools=(
                'portainer_*kubernetes*',
            ),
        ),
        ProfilePurpose(
            purpose='Helm',
            can_do='Install, roll back and delete Helm releases, browse chart templates and manage your Helm repositories.',
            tools=(
                'portainer_*_helm_*',
            ),
        ),
        ProfilePurpose(
            purpose='App templates',
            can_do='Manage custom application templates, including ones kept in a Git repository, and read the built-in templates.',
            tools=(
                'portainer_*_custom_template*',
                'portainer_get_templates',
                'portainer_get_template_file',
            ),
        ),
        ProfilePurpose(
            purpose='Registries',
            can_do='Add, configure, test and remove container registries.',
            tools=(
                'portainer_*_registry',
                'portainer_get_registries',
            ),
        ),
        ProfilePurpose(
            purpose='Users, teams and access',
            can_do='Manage users, teams, memberships, roles, access control on resources, access tokens and Git credentials, and sign in or out.',
            tools=(
                'portainer_*_user',
                'portainer_get_users',
                'portainer_change_user_password',
                'portainer_get_user_memberships',
                'portainer_*_user_token*',
                'portainer_*_user_git_credential*',
                'portainer_*_team*',
                'portainer_*_resource_control*',
                'portainer_get_roles',
                'portainer_authenticate',
                'portainer_logout',
                'portainer_check_ldap',
                'portainer_validate_oauth',
            ),
        ),
        ProfilePurpose(
            purpose='Tags and webhooks',
            can_do='Manage tags and webhooks and preview a file from a Git repository.',
            tools=(
                'portainer_*_tag',
                'portainer_get_tags',
                'portainer_*_webhook*',
                'portainer_preview_git_file',
            ),
        ),
        ProfilePurpose(
            purpose='Portainer server',
            can_do='Read and change server settings, SSL and status, make backups and restores, set up the first admin and upgrade Portainer.',
            tools=(
                'portainer_get_settings',
                'portainer_update_settings',
                'portainer_get_public_settings',
                'portainer_*_ssl_settings',
                'portainer_get_motd',
                'portainer_get_status',
                'portainer_get_system_*',
                'portainer_system_raw_request',
                'portainer_upgrade_system',
                'portainer_backup',
                'portainer_backup_portainer',
                'portainer_restore',
                'portainer_check_admin_init',
                'portainer_init_admin',
            ),
        ),
        ProfilePurpose(
            purpose='Knowledge graph',
            can_do='Load environments and containers into the knowledge graph.',
            tools=(
                'portainer_ingest_*',
            ),
        ),
    ),
    settings=(
        ProfileSetting(
            name="PORTAINER_URL",
            required=True,
            meaning="Address of your Portainer server.",
            example="https://portainer.example.com",
        ),
        ProfileSetting(
            name="PORTAINER_TOKEN",
            required=True,
            meaning="A Portainer access token.",
            example="ptr_your-access-token",
        ),
        ProfileSetting(
            name="PORTAINER_GIT_USERNAME",
            required=False,
            meaning="Git account name used when stacks are deployed from a private repository.",
        ),
        ProfileSetting(
            name="PORTAINER_GIT_TOKEN",
            required=False,
            meaning="Git access token that goes with it.",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Portainer",
    profile=PROFILE,
    dashboard=DashboardCard(widget_type="portainer", name="Portainer", category="Infrastructure", icon="container", env_prefix="PORTAINER"),
)
