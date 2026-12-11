"""CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R003: served dispatch targets exist.

Every served tool derived from the client must resolve to a client method, so
a missing method cannot make every action of a tool raise (the eager-lookup
break the fix of 2026-11-06 repaired). The hand-written tools of
``portainer_agent.mcp_server`` are checked against their own definitions.
"""

from __future__ import annotations

import asyncio
import inspect
import re

import pytest
from fastmcp import Client
from scion_sdk.connector import build_server

import portainer_agent.mcp_server as mcp_server_module
from portainer_agent.api_client import PortainerApi

pytestmark = pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R003")

PREFIX = "portainer_"


def _served_tools() -> set[str]:
    _args, mcp = build_server(
        "portainer_agent", command_args=["--transport", "stdio", "--auth-type", "none"]
    )

    async def listed() -> set[str]:
        async with Client(mcp) as client:
            return {t.name for t in await client.list_tools()}

    return asyncio.run(listed())


def test_served_dispatch_targets_exist():
    hand_written = set(
        re.findall(r"(?:async )?def (\w+)\(", inspect.getsource(mcp_server_module))
    )
    tools = _served_tools()
    assert tools
    for name in sorted(tools):
        if name in hand_written:
            continue
        assert name.startswith(PREFIX), f"{name} is neither hand-written nor prefixed"
        method = name[len(PREFIX) :]
        target = getattr(PortainerApi, method, None)
        assert callable(target), f"{name} dispatches to missing client method {method}"


def test_the_repaired_lookups_resolve_to_client_methods():
    for method in (
        "docker_get_system_df",
        "create_edge_stack_from_string",
        "create_edge_job_from_string",
        "create_custom_template_from_string",
        "backup_portainer",
    ):
        assert callable(getattr(PortainerApi, method, None)), method
