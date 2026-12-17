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

## Requirements

- **FR-001**: Default content. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of portainer-agent. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`.
- **FR-003**: Portainer access administrator agent. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011`.
- **FR-004**: Portainer container operator agent. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012`.
- **FR-005**: Portainer operator agent. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R013`.
- **FR-006**: Portainer release deployer agent. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R014`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`.
- **SC-002**: Test: `tests/test_access_contracts.py::test_competency_contracts_certified` (L2) runs the connector ontology certification and validates each recording against its contract. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`.
- **SC-003**: The prompt `portainer-mcp-access-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011`.
- **SC-004**: The prompt `portainer-mcp-container-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012`.
- **SC-005**: The prompt `portainer-mcp-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R013`.
- **SC-006**: The prompt `portainer-mcp-release-deployer` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R014`.

## Assumptions

- The `portainer-agent` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002` | plan.md Production caller chain | T-002 | tests/test_access_contracts.py::test_competency_contracts_certified |
| FR-003 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R013` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R014` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |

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
