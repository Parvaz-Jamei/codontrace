"""Structured trace objects for replayable agent decisions."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar, cast

from codontrace._types import JsonValue, Position
from codontrace.errors import ReplayError


@dataclass(frozen=True, slots=True)
class TraceEvent:
    """One structured decision event emitted by an agent."""

    __hash__: ClassVar[None] = None  # type: ignore[assignment]

    step: int
    agent_id: str
    codon: str
    action: str
    atp_before: float
    atp_after: float
    position_before: Position
    position_after: Position
    world_delta: dict[str, JsonValue] = field(default_factory=dict)
    status: str = "executed"
    reason: str = ""
    ledger_entry_ids: tuple[int, ...] = ()

    @property
    def ledger_entry_id(self) -> int | None:
        """Backward-compatible single-entry view for older callers."""

        return self.ledger_entry_ids[0] if self.ledger_entry_ids else None

    def to_dict(self) -> dict[str, JsonValue]:
        """Return a JSON-friendly event dictionary."""

        return {
            "step": self.step,
            "agent_id": self.agent_id,
            "codon": self.codon,
            "action": self.action,
            "atp_before": self.atp_before,
            "atp_after": self.atp_after,
            "position_before": _position_to_json(self.position_before),
            "position_after": _position_to_json(self.position_after),
            "world_delta": dict(self.world_delta),
            "status": self.status,
            "reason": self.reason,
            "ledger_entry_ids": [entry_id for entry_id in self.ledger_entry_ids],
            "ledger_entry_id": self.ledger_entry_id,
        }

    @classmethod
    def from_dict(cls, data: dict[str, JsonValue]) -> TraceEvent:
        """Restore a TraceEvent from ``to_dict()`` output."""

        try:
            step = data["step"]
            agent_id = data["agent_id"]
            codon = data["codon"]
            action = data["action"]
            atp_before = data["atp_before"]
            atp_after = data["atp_after"]
            position_before = data["position_before"]
            position_after = data["position_after"]
        except KeyError as exc:
            msg = f"TraceEvent data missing required field {exc.args[0]!r}."
            raise ReplayError(msg) from exc
        if not isinstance(step, int):
            msg = "TraceEvent.step must be an integer."
            raise ReplayError(msg)
        if (
            not isinstance(agent_id, str)
            or not isinstance(codon, str)
            or not isinstance(action, str)
        ):
            msg = "TraceEvent agent_id, codon, and action must be strings."
            raise ReplayError(msg)
        if not isinstance(atp_before, int | float) or not isinstance(atp_after, int | float):
            msg = "TraceEvent ATP values must be numeric."
            raise ReplayError(msg)
        ledger_ids_value = data.get("ledger_entry_ids", [])
        if not isinstance(ledger_ids_value, list):
            msg = "TraceEvent.ledger_entry_ids must be a list of integers."
            raise ReplayError(msg)
        ledger_entry_ids: list[int] = []
        for value in ledger_ids_value:
            if not isinstance(value, int):
                msg = "TraceEvent.ledger_entry_ids must be a list of integers."
                raise ReplayError(msg)
            ledger_entry_ids.append(value)
        world_delta = data.get("world_delta", {})
        if not isinstance(world_delta, dict):
            msg = "TraceEvent.world_delta must be a dictionary."
            raise ReplayError(msg)
        status = data.get("status", "executed")
        reason = data.get("reason", "")
        if not isinstance(status, str) or not isinstance(reason, str):
            msg = "TraceEvent.status and reason must be strings."
            raise ReplayError(msg)
        return cls(
            step=step,
            agent_id=agent_id,
            codon=codon,
            action=action,
            atp_before=float(atp_before),
            atp_after=float(atp_after),
            position_before=_position(position_before),
            position_after=_position(position_after),
            world_delta=world_delta,
            status=status,
            reason=reason,
            ledger_entry_ids=tuple(ledger_entry_ids),
        )


class Trace:
    """Append-only trace of decision events."""

    def __init__(self) -> None:
        self._events: list[TraceEvent] = []

    def append(self, event: TraceEvent) -> None:
        """Append one event."""

        self._events.append(event)

    @property
    def events(self) -> tuple[TraceEvent, ...]:
        """Return all events as an immutable tuple for autocomplete-friendly reads."""

        return tuple(self._events)

    def last(self) -> TraceEvent:
        """Return the most recent event."""

        if not self._events:
            msg = "Trace is empty."
            raise IndexError(msg)
        return self._events[-1]

    def to_list(self) -> list[dict[str, JsonValue]]:
        """Return all events as JSON-friendly dictionaries."""

        return [event.to_dict() for event in self._events]

    @classmethod
    def from_list(cls, items: list[dict[str, JsonValue]]) -> Trace:
        """Restore a trace from ``to_list()`` output."""

        trace = cls()
        for item in items:
            trace.append(TraceEvent.from_dict(item))
        return trace

    def to_json(self, *, indent: int | None = 2) -> str:
        """Serialize the trace to JSON."""

        return json.dumps(self.to_list(), indent=indent, sort_keys=True)

    def to_jsonl(self) -> str:
        """Serialize the trace as newline-delimited JSON events."""

        return "\n".join(
            json.dumps(event.to_dict(), sort_keys=True, separators=(",", ":"))
            for event in self._events
        )

    def to_jsonl_string(self) -> str:
        """Return newline-delimited JSON as a string; no file I/O is performed."""

        return self.to_jsonl()

    @classmethod
    def from_jsonl_string(cls, text: str) -> Trace:
        """Restore a Trace from a newline-delimited JSON string."""

        return cls.from_jsonl(text)

    @classmethod
    def from_jsonl(cls, text: str) -> Trace:
        """Restore a Trace from newline-delimited JSON events."""

        trace = cls()
        for line_number, raw_line in enumerate(text.splitlines(), start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                msg = f"Invalid JSONL trace at line {line_number}: {exc.msg}."
                raise ReplayError(msg) from exc
            if not isinstance(value, dict):
                msg = f"Invalid JSONL trace at line {line_number}: expected object."
                raise ReplayError(msg)
            trace.append(TraceEvent.from_dict(cast(dict[str, JsonValue], value)))
        return trace

    def digest(self) -> str:
        """Return a stable hash for replay equality checks."""

        return hashlib.sha256(self.to_json(indent=None).encode("utf-8")).hexdigest()

    def causal_slice(self, *, last_n: int = 1) -> list[TraceEvent]:
        """Return the last ``n`` events as a compact causal slice."""

        if last_n <= 0:
            msg = "last_n must be positive."
            raise ReplayError(msg)
        return self._events[-last_n:]

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[TraceEvent]:
        return iter(self._events)


def _position_to_json(position: Position) -> list[JsonValue]:
    return [position[0], position[1]]


def _position(value: JsonValue) -> Position:
    if (
        not isinstance(value, list)
        or len(value) != 2
        or not isinstance(value[0], int)
        or not isinstance(value[1], int)
    ):
        msg = "TraceEvent position fields must be [x, y]."
        raise ReplayError(msg)
    return (value[0], value[1])
