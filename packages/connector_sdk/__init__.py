"""Declarative connector capability contracts."""
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Capability:
    name: str
    version: int
    read_only: bool
    scope: str
    handler: Callable

class Registry:
    def __init__(self):
        self._items = {}

    def register(self, capability):
        key = (capability.name, capability.version)
        if key in self._items:
            raise ValueError("Duplicate capability")
        self._items[key] = capability

    def invoke_read_only(self, name, version, *, stopped=False):
        item = self._items.get((name, version))
        if stopped or item is None or not item.read_only:
            raise PermissionError("Capability denied")
        return item.handler()
