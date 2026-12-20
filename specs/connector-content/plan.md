# CONN-PORTAINER-AGENT-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

This plan states how `portainer-agent` delivers the rows of `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT`. The live caller is the `portainer-mcp` console script. The owner is the `portainer_agent` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

## Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, requests>=2.34.2)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 2 active row(s) in this spec

## Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

## Project Structure

- `pyproject.toml` (existing)
- `portainer_agent/__init__.py` (existing)
- `portainer_agent/mcp_server.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)
- `tests/test_access_contracts.py` (new, planned)

## Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

## Phase 1: Design

### Summary

This plan states how `portainer-agent` delivers the rows of `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT`. The live caller is the `portainer-mcp` console script. The owner is the `portainer_agent` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

### Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, requests>=2.34.2)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 2 active row(s) in this spec

### Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

### Project Structure

- `pyproject.toml` (existing)
- `portainer_agent/__init__.py` (existing)
- `portainer_agent/mcp_server.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)
- `tests/test_access_contracts.py` (new, planned)

### Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

### Phase 1: Design

### Summary

This plan states how `portainer-agent` delivers the rows of `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT`. The live caller is the `portainer-mcp` console script. The owner is the `portainer_agent` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

### Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, requests>=2.34.2)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 2 active row(s) in this spec

### Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

### Project Structure

- `pyproject.toml` (existing)
- `portainer_agent/__init__.py` (existing)
- `portainer_agent/mcp_server.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)
- `tests/test_access_contracts.py` (new, planned)

### Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

### Phase 1: Design

### Summary

This plan states how `portainer-agent` delivers the rows of `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT`. The live caller is the `portainer-mcp` console script. The owner is the `portainer_agent` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

### Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, requests>=2.34.2)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 2 active row(s) in this spec

### Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

### Project Structure

- `pyproject.toml` (existing)
- `portainer_agent/__init__.py` (existing)
- `portainer_agent/mcp_server.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)
- `tests/test_access_contracts.py` (new, planned)

### Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

### Phase 1: Design

### Architecture

`pyproject.toml` declares `portainer-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `portainer_agent` from it.

### Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

### Complexity Tracking

None. The constitution check passed.

### Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

### Production caller chain

- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`: `portainer-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `portainer_agent:connector` (`portainer_agent/__init__.py:94`); the SDK `Connector` then lists the packaged skills, ontology and prompts.
- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`: arbora `fleet.call` reaches the existing read tool of `portainer_agent/mcp_server.py`, whose result is validated against the `ac:AccessContract` rows declared in `portainer_agent/ontology/access_contracts.ttl`.

### Cross-repo seams

None. The rows depend only on the published `scion-sdk` package, which the connector imports.

### Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

### Complexity Tracking

None. The constitution check passed.

### Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

### Production caller chain

- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`: `portainer-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `portainer_agent:connector` (`portainer_agent/__init__.py:94`); the SDK `Connector` then lists the packaged skills, ontology and prompts.
- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`: arbora `fleet.call` reaches the existing read tool of `portainer_agent/mcp_server.py`, whose result is validated against the `ac:AccessContract` rows declared in `portainer_agent/ontology/access_contracts.ttl`.

### Cross-repo seams

None. The rows depend only on the published `scion-sdk` package, which the connector imports.

### Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

### Complexity Tracking

None. The constitution check passed.

### Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

### Production caller chain

- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`: `portainer-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `portainer_agent:connector` (`portainer_agent/__init__.py:94`); the SDK `Connector` then lists the packaged skills, ontology and prompts.
- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`: arbora `fleet.call` reaches the existing read tool of `portainer_agent/mcp_server.py`, whose result is validated against the `ac:AccessContract` rows declared in `portainer_agent/ontology/access_contracts.ttl`.

### Cross-repo seams

None. The rows depend only on the published `scion-sdk` package, which the connector imports.

### Adoption of scion-sdk 0.10.0 (CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R005)

- Owner. This repository, the import lines named in `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R005`. The paths belong to scion-sdk.
- Cohesion. The import edits, the pin and the lock change together and sit in one change.
- Dependency direction. The connector imports public modules of the SDK units; no import points to a private module.
- Interface depth. The connector uses the public surface only.
- Special cases. None. Every removed path takes the same replacement, with no alias.
- State. None.
- Environment. None. The pin is package metadata, not environment code.

### Design answers

- Owner: this repository; every row names its files inside `portainer_agent` and `tests`, and the served surface is built by the SDK connector flow.
- Cohesion: the served effect mechanism is one module (`portainer_agent/tool_effects.py`: the effect table, the import-time declaration pass and the post-registration annotation pass) and the closed output models are one module (`portainer_agent/api/api_models.py`); each projection sits with the Api method that returns it.
- Dependency direction: the connector imports only public `scion_sdk` modules (the destructive-declaration helper, the tool-surface registry and the connector build flow); no import points into an SDK private module.
- Interface depth: None. The mechanism reuses the SDK declaration helper and the SDK registration flow; it adds no new public interface beyond the served tools themselves.
- Special cases: a value-bearing read whose response can hold a secret is declared destructive instead of modeled; a secret-only response (the auth session token) is never modeled; the kubeconfig projection parses a JSON or YAML document and refuses any body it cannot close.
- State: None. The connector keeps no store; the effect table is module-level data and every model is a pure projection.
- Environment: None. The connector holds no environment code of its own; its configuration rides the SDK governed client.

## Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

## Complexity Tracking

None. The constitution check passed.

## Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

## Production caller chain

- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001`: `portainer-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `portainer_agent:connector` (`portainer_agent/__init__.py:94`); the SDK `Connector` then lists the packaged skills, ontology and prompts.
- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002`: arbora `fleet.call` reaches the existing read tool of `portainer_agent/mcp_server.py`, whose result is validated against the `ac:AccessContract` rows declared in `portainer_agent/ontology/access_contracts.ttl`.
- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R011`: the MCP caller invokes a configuration or credential read tool; the served tool runs its Api method in `portainer_agent/api/api_client_*.py`, the method projects the upstream REST body onto the allowlist of its named model in `portainer_agent/api/api_models.py`, and only those fields leave the connector; value-bearing reads arrive at the caller behind the runtime confirmation gate armed by their declaration.
- `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R012`: the import of `portainer_agent` runs the declaration pass of `portainer_agent/tool_effects.py`, which declares every table write, every value-bearing tool, and every read whose Api method sends a write verb or a local filesystem side effect destructive on its Api method; when `scion_sdk.connector.build_server` registers the surface, the annotation pass of the same module aligns every served tool's annotations with the effect table and assigns each modeled read's closed schema; a caller invoking a declared tool passes through the SDK runtime confirmation gate before the Api method runs.

## Cross-repo seams

- The surface aggregator read: pipelines `PIPE-GATES-R014.17` provides the declaration reader that follows the package aggregator, and portainer-agent `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R010` consumes it (`contracts/surface-aggregator-read.md`).
- The workload-inventory-link key: scion-sdk `SCION-SOURCE-INGEST-R926.7` provides the contract and its key normalizer, and portainer-agent `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R008` consumes it (`contracts/workload-inventory-link.md`).
- The workload-identity-link key: scion-sdk `SCION-SOURCE-INGEST-R926.18` provides the contract and its key normalizer, and portainer-agent `CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R009` consumes it (`contracts/workload-identity-link.md`).

The rows otherwise depend only on the published `scion-sdk` package, which the connector imports.
