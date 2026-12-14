"""Environment records are peers of the workload-inventory link (CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R008)."""

from __future__ import annotations

import pytest
from link_support import sync_source
from scion_sdk.ingest import load_declaration
from scion_sdk.links import get_contract, normalize_key

PACKAGE = "portainer_agent"
SOURCE = "portainer-environments"
CONTRACT = "workload-inventory-link"


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R008")
def test_the_environment_source_declares_a_peer_edge_of_the_contract() -> None:
    spec = load_declaration(PACKAGE).source(SOURCE)
    assert spec is not None and spec.record_type == "Environment"
    (edge,) = spec.edges
    assert (edge.contract, edge.role) == (CONTRACT, "peer")
    assert (edge.relationship, edge.target_field) == ("hasLinkKey", "URL")


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R008")
async def test_an_environment_mints_the_shared_host_key_through_the_contract() -> None:
    contract = get_contract(CONTRACT)
    records = [
        {"Id": 1, "Name": "node-a", "URL": "tcp://Node-A.Example.Invalid:9001"},
        {"Id": 2, "Name": "node-b", "URL": "https://node-b.example.invalid./"},
    ]
    report, batches = await sync_source(PACKAGE, SOURCE, records)
    assert report.state == "completed" and report.link_refusals == 0
    (changes,) = batches
    expected = {str(r["Id"]): normalize_key(contract, r["URL"]) for r in records}
    assert expected == {
        "1": "host:node-a.example.invalid",
        "2": "host:node-b.example.invalid",
    }
    keys = {e.id: e.properties for e in changes.entities if e.node_type == "LinkKey"}
    assert keys == {
        f"linkkey:{CONTRACT}:{key}": {"contract": CONTRACT, "key": key}
        for key in expected.values()
    }
    links = {
        (r.source.id, r.target)
        for r in changes.relationships
        if r.relationship == "hasLinkKey"
    }
    assert links == {
        (rid, f"linkkey:{CONTRACT}:{key}") for rid, key in expected.items()
    }


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R008")
async def test_an_address_that_is_no_host_name_is_refused_for_that_edge_not_the_run() -> (
    None
):
    records = [
        {"Id": 3, "Name": "local", "URL": "tcp://not a host!:9001"},
        {"Id": 4, "Name": "node-c", "URL": "tcp://node-c.example.invalid:9001"},
    ]
    report, batches = await sync_source(PACKAGE, SOURCE, records)
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code, sample.contract) == (
        "3",
        "LINK_KEY_INVALID",
        CONTRACT,
    )
    (changes,) = batches
    assert {e.id for e in changes.entities if e.node_type == "LinkKey"} == {
        f"linkkey:{CONTRACT}:host:node-c.example.invalid"
    }


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R008")
async def test_a_local_socket_environment_refuses_a_host_key() -> None:
    records = [{"Id": 5, "Name": "local", "URL": "unix:///var/run/docker.sock"}]
    report, batches = await sync_source(PACKAGE, SOURCE, records)
    assert report.state == "completed" and report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code) == ("5", "LINK_KEY_INVALID")
    (changes,) = batches
    assert not [e for e in changes.entities if e.node_type == "LinkKey"]


STACKS = "portainer-stacks"


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R009")
def test_the_stack_source_declares_a_reference_edge_of_the_contract() -> None:
    spec = load_declaration(PACKAGE).source(STACKS)
    assert spec is not None and spec.record_type == "Stack"
    (edge,) = spec.edges
    assert (edge.contract, edge.role) == ("workload-identity-link", "reference")
    assert (edge.relationship, edge.target_field) == (
        "protectedByApp",
        "Env[name=APP_ID].value",
    )


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R009")
async def test_a_stack_references_the_shared_app_key_through_its_app_id_entry() -> None:
    contract = get_contract("workload-identity-link")
    stacks = [
        {
            "Id": 1,
            "Name": "billing",
            "Env": [
                {"name": "TZ", "value": "UTC"},
                {"name": "APP_ID", "value": "Billing-App"},
            ],
        },
        {"Id": 2, "Name": "plain", "Env": [{"name": "TZ", "value": "UTC"}]},
        {"Id": 3, "Name": "noenv"},
    ]
    report, batches = await sync_source(PACKAGE, STACKS, stacks)
    assert report.state == "completed" and report.link_refusals == 0
    (changes,) = batches
    key = normalize_key(contract, "Billing-App")
    assert key == "app:billing-app"
    node = f"linkkey:workload-identity-link:{key}"
    assert {e.id for e in changes.entities if e.node_type == "LinkKey"} == {node}
    assert {
        (r.source.id, r.target, r.relationship)
        for r in changes.relationships
        if r.target == node
    } == {("1", node, "protectedByApp")}


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R009")
async def test_an_unusable_app_id_is_refused_for_that_edge_not_the_run() -> None:
    stacks = [
        {"Id": 4, "Name": "bad", "Env": [{"name": "APP_ID", "value": "bad id!"}]},
        {"Id": 5, "Name": "ok", "Env": [{"name": "APP_ID", "value": "ok-app"}]},
    ]
    report, batches = await sync_source(PACKAGE, STACKS, stacks)
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code) == ("4", "LINK_KEY_INVALID")


@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R008")
@pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R009")
async def test_the_served_resources_declaration_carries_the_edges_end_to_end() -> None:
    import json

    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.manifest.sources import IngestSourceDeclaration

    server = build_server(
        PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
    )[1]
    async with Client(server) as client:
        served = await client.read_resource("connector://resources")
    declaration = IngestSourceDeclaration.model_validate(json.loads(served[0].text))
    edges = {
        s.source_id: [(e.contract, e.role, e.target_field) for e in s.edges]
        for s in declaration.sources
    }
    assert edges[SOURCE] == [(CONTRACT, "peer", "URL")]
    assert edges[STACKS] == [
        ("workload-identity-link", "reference", "Env[name=APP_ID].value")
    ]
