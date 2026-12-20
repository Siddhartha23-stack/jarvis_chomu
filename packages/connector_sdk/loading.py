"""Load explicitly configured connector entry points."""
from importlib.metadata import entry_points
from packages.connector_sdk import Capability

def load(registry, allowed_names):
    loaded = []
    for entry in entry_points(group="jarvis.connectors"):
        if entry.name not in allowed_names:
            continue
        capabilities = entry.load()()
        for capability in capabilities:
            if not isinstance(capability, Capability):
                raise TypeError("Connector must return Capability instances")
            registry.register(capability)
        loaded.append(entry.name)
    return loaded
