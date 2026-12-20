"""Deterministic task lifecycle and permission checks."""
from dataclasses import dataclass
from enum import Enum
from uuid import UUID, uuid4

class State(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    VERIFYING = "verifying"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"

TRANSITIONS = {
    State.CREATED: {State.RUNNING, State.CANCELLED},
    State.RUNNING: {State.VERIFYING, State.CANCELLED, State.FAILED},
    State.VERIFYING: {State.COMPLETED, State.FAILED, State.CANCELLED},
}

@dataclass
class Task:
    id: UUID
    state: State = State.CREATED

    @classmethod
    def create(cls):
        return cls(uuid4())

    def transition(self, state, *, evidence=False):
        if state not in TRANSITIONS.get(self.state, set()):
            raise ValueError("Invalid transition")
        if state == State.COMPLETED and not evidence:
            raise ValueError("Completion requires evidence")
        self.state = state

def authorize(tool, *, stopped=False):
    return not stopped and tool in {"system.info"}
