# CONN-PORTAINER-AGENT-CONNECTOR-CONTENT — The connector serves its packaged content

Owner: portainer-agent. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `portainer-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Delivery mapping

Component: portainer-agent connector
Part: conn.infra.portainer-agent — portainer-agent

Code: ../../portainer_agent/__init__.py

## Why a new spec

Searched `specs/` of `portainer-agent` with `git grep` for the terms of this spec. No other spec of this repository owns the capability, so this spec owns it.

## User Scenarios & Testing

### User Story 1 - Default content (Priority: P1)

The fleet operator and the engine rely on this behaviour of `portainer-agent`: `pyproject.toml` declares `portainer-mcp` as the single `scion_sdk.connector` entry point. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `portainer-agent` connector built from the default branch, **When** `tests/test_default_content_surfaces.py::test_default_content_surfaces` runs, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### User Story 2 - Declare access contracts for the competency reads of portainer-agent (Priority: P1)

The fleet operator and the engine rely on this behaviour of `portainer-agent`: Subsystem: connector `portainer-agent`. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `portainer-agent` connector built from the default branch, **When** `tests/test_access_contracts.py::test_competency_contracts_certified` runs, **Then** test: `tests/test_access_contracts.py::test_competency_contracts_certified` (L2) runs the connector ontology certification and validates each recording against its contract.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.
- If `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011` is not met, its proving test fails: a configuration or credential read serves an open or unnamed output model, or leaks a key outside its allowlist.
- If `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012` is not met, its proving test fails: a served annotation deviates from the effect table, or a write tool or a value-bearing tool lacks its explicit declaration.

## Requirements

- **FR-001**: Default content. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of portainer-agent. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`.
- **FR-003**: Every read tool returning configuration or credential-capable data has a closed named output model, and value-bearing tools are destructive. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011`.
- **FR-004**: Every write tool is explicitly declared destructive and every served tool carries the fleet effect annotation. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`.
- **SC-002**: Test: `tests/test_access_contracts.py::test_competency_contracts_certified` (L2) runs the connector ontology certification and validates each recording against its contract. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`.
- **SC-003**: Every served configuration or credential read serves a closed named output model and drops every key outside its allowlist; every value-bearing read is declared destructive. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011`.
- **SC-004**: The whole-repo effect check reports 0 violations: every write declared, every value-bearing tool declared and served destructive, every served annotation matched, every required schema closed. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011`, `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012`.

## Assumptions

- The `portainer-agent` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002` | plan.md Production caller chain | T-002 | tests/test_access_contracts.py::test_competency_contracts_certified |
| FR-003 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-040 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012` | [plan.md](plan.md) | T-041 | [test-spec.md](test-spec.md) |

## Overlap check

- `container-manager-mcp` drives a Docker, Podman or Kubernetes engine directly. It has no Portainer users, registries, edge groups, stacks or access rules.
- `systems-manager` manages the hosts below the containers.
- Neither can carry these operations: they belong to the Portainer server and its own access model, so this connector stays separate.

## Cross-connector use cases

The Portainer environment record joins the host inventories other fleet connectors serve through the shared host key of the workload-inventory link. Each competency question joins it with the classes of at least two other fleet connectors.

### CQ-1 Which Portainer environments run on a host that container-manager-mcp also reports as a swarm or Kubernetes node?

- Join keys: host:{fqdn} from the environment address, lower-case, trailing dot removed (contract workload-inventory-link); the container-manager-mcp SwarmNode and K8sNode and the systems-manager HardwareNode carry the same key from the node host name
- OWL: Environment hasLinkKey LinkKey; SwarmNode hasLinkKey LinkKey; K8sNode hasLinkKey LinkKey; the symmetric derived property sameHost joins every record that shares the key node
- SHACL: every environment record carries at most one hasLinkKey whose key starts with host: and is lower-case
- UQL: SELECT ?e ?n WHERE { ?e a :Environment ; core:sameHost ?n . ?n a :SwarmNode }

### CQ-2 Which hosts run a Portainer environment and an Ansible-managed inventory host, and which jobs target them?

- Join keys: host:{fqdn} from the environment address and from the ansible-tower-mcp inventory host name
- OWL: Environment hasLinkKey LinkKey; Host hasLinkKey LinkKey; Job targets Host; sameHost is derived over the shared key node
- SHACL: two records with the same key node name the same lower-case fully qualified host
- UQL: SELECT ?e ?h ?j WHERE { ?e a :Environment ; core:sameHost ?h . ?h a :Host . ?j targets ?h }

### CQ-3 Which hosts carry a Portainer environment, a systems-manager node and a home-assistant-agent device?

- Join keys: host:{fqdn} from the environment address, the systems-manager node host name and the device hardware address (key kind device when the device has no host name)
- OWL: Environment hasLinkKey LinkKey; HardwareNode hasLinkKey LinkKey; Device hasLinkKey LinkKey; sameHost is derived over the shared key node
- SHACL: an address that is no host name carries no hasLinkKey and is counted as a refusal in the sync report
- UQL: SELECT ?e ?n ?d WHERE { ?e a :Environment ; core:sameHost ?n, ?d . ?n a :HardwareNode . ?d a :Device }
