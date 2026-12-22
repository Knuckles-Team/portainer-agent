"""Each request goes to a verb, path and body that Portainer serves.

The expected requests come from the vendor's published API descriptions
(Community and Business Edition) and the Community Edition router, all of
version 2.45.6. No running server was used.
"""

import json
from unittest.mock import MagicMock, patch

import pytest

from portainer_agent.api_client import PortainerApi

pytestmark = [
    pytest.mark.spec("CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R004"),
]

VERBS = ("get", "post", "put", "patch", "delete")


def _reply(body) -> MagicMock:
    reply = MagicMock()
    reply.status_code = 200
    reply.headers = {"content-type": "application/json"}
    reply.content = json.dumps(body).encode()
    return reply


def _call(method, *args, reply=None, **kwargs):
    """Run one client method; return its result and the one request it sent."""
    with patch("requests.Session") as session_cls:
        session = session_cls.return_value
        session.headers = {}
        for verb in VERBS:
            getattr(session, verb).return_value = _reply(reply or {})
        client = PortainerApi(base_url="https://portainer.example.org", token="t")
        send = getattr(PortainerApi, method)
        result = getattr(send, "__wrapped__", send)(client, *args, **kwargs)
        sent = [(v, c) for v in VERBS for c in getattr(session, v).call_args_list]
    ((verb, call),) = sent
    path = call.args[0].removeprefix("https://portainer.example.org/api/")
    body = call.kwargs.get("data")
    return result, (verb.upper(), path, json.loads(body) if body else None)


@pytest.mark.parametrize(
    "method,args,kwargs,request_sent",
    [
        (
            "create_kubernetes_namespace",
            (7, "shop"),
            {"Owner": "ops"},
            ("POST", "kubernetes/7/namespaces", {"Name": "shop", "Owner": "ops"}),
        ),
        (
            "delete_kubernetes_namespace",
            (7, "shop"),
            {},
            ("DELETE", "kubernetes/7/namespaces", ["shop"]),
        ),
        (
            "delete_kubernetes_volume",
            (7, "shop", "data"),
            {},
            (
                "DELETE",
                "endpoints/7/kubernetes/api/v1/namespaces/shop"
                "/persistentvolumeclaims/data",
                None,
            ),
        ),
        ("get_template_file", (4,), {}, ("POST", "templates/4/file", None)),
        (
            "update_stack_git",
            (9, 7),
            {"prune": True, "RepositoryAuthentication": False},
            (
                "POST",
                "stacks/9/git?endpointId=7",
                {"Prune": True, "RepositoryAuthentication": False},
            ),
        ),
    ],
)
def test_request_matches_the_served_route(method, args, kwargs, request_sent):
    _result, sent = _call(method, *args, **kwargs)
    assert sent == request_sent


def test_edge_stack_status_is_read_from_the_edge_stack():
    status = {"7": {"EndpointID": 7, "Status": []}}
    result, sent = _call("get_edge_stack_status", 3, reply={"Id": 3, "Status": status})
    assert sent == ("GET", "edge_stacks/3", None)
    assert result == status


def test_endpoint_settings_are_read_from_the_endpoint_without_its_edge_key():
    security = {"allowBindMountsForRegularUsers": False}
    result, sent = _call(
        "get_endpoint_settings",
        7,
        reply={"Id": 7, "EdgeKey": "k", "SecuritySettings": security, "Gpus": []},
    )
    assert sent == ("GET", "endpoints/7", None)
    assert result == {"SecuritySettings": security, "Gpus": []}


def test_no_tool_lists_resource_controls():
    assert not hasattr(PortainerApi, "get_resource_controls")
