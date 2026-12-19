#!/usr/bin/env python

import importlib
import inspect
from typing import Any

__all__: list[str] = []

CORE_MODULES: list[str] = ["portainer_agent.api_client"]

OPTIONAL_MODULES = {
    "portainer_agent.mcp_server": "mcp",
}


def _expose_members(module):
    """Expose public classes and functions from a module into globals and __all__."""
    for name, obj in inspect.getmembers(module):
        if (inspect.isclass(obj) or inspect.isfunction(obj)) and not name.startswith(
            "_"
        ):
            globals()[name] = obj
            if name not in __all__:
                __all__.append(name)


# Eagerly import core modules (keeps API wrappers fast & light)
for module_name in CORE_MODULES:
    if module_name:
        module = importlib.import_module(module_name)
        _expose_members(module)

# Dynamic/lazy loading of optional modules (mcp_server)
_loaded_optional_modules: dict[str, Any] = {}


def _import_module_safely(module_name: str):
    """Try to import a module and return it, or None if not available."""
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None


#: Maps a lazy availability-flag attribute to the substring that identifies
#: its module in ``OPTIONAL_MODULES``.
_AVAILABILITY_FLAG_MODULES = {
    "_MCP_AVAILABLE": "mcp_server",
}


def _module_availability(module_substring: str) -> bool:
    """Whether the ``OPTIONAL_MODULES`` entry matching ``module_substring`` imports."""
    module_key = next((k for k in OPTIONAL_MODULES if module_substring in k), None)
    if module_key is None:
        return False
    return _import_module_safely(module_key) is not None


def _load_optional_module(module_name: str):
    """Import (once, cached) and expose an optional module's public members."""
    if module_name not in _loaded_optional_modules:
        module = _import_module_safely(module_name)
        if module is not None:
            _loaded_optional_modules[module_name] = module
            _expose_members(module)
    return _loaded_optional_modules.get(module_name)


def _find_optional_attr(name: str) -> Any:
    """Look ``name`` up across every optional module, importing each lazily."""
    for module_name in OPTIONAL_MODULES:
        module = _load_optional_module(module_name)
        if module is not None and hasattr(module, name):
            return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __getattr__(name: str) -> Any:
    if name in _AVAILABILITY_FLAG_MODULES:
        return _module_availability(_AVAILABILITY_FLAG_MODULES[name])
    return _find_optional_attr(name)


def __dir__() -> list[str]:
    return sorted(list(globals().keys()) + __all__)


from scion_sdk.connector import Connector

# Imported before the connector is declared: the import runs the effect
# mechanism's declaration pass (every declared tool's Api method becomes
# explicitly destructive) before the server is built from these classes.
from portainer_agent import tool_effects
from portainer_agent.api_client import PortainerApi
from portainer_agent.auth import get_client

connector = Connector(
    api=PortainerApi,
    get_client=get_client,
    tools="portainer_agent.mcp_server",
    extra_registrations=(tool_effects.register_tool_effects,),
    instructions="portainer-agent MCP Server — Condensed Action-Routed Tools.",
)
