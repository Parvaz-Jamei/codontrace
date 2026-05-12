"""Small deterministic 2D world for Core Kernel tests and examples."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import ClassVar

from codontrace._types import JsonValue, Position
from codontrace.errors import ConfigurationError, PlacementError


@dataclass(frozen=True, slots=True)
class WorldObject:
    """Extensible object placed on a world cell.

    Objects are metadata-rich extension hooks for custom actions: food, hazards,
    beacons, nests, light, or any domain-specific object can be represented
    without changing the core grid/wall/resource API.
    """

    __hash__: ClassVar[None] = None  # type: ignore[assignment]

    kind: str
    amount: float = 0.0
    metadata: dict[str, JsonValue] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.kind:
            msg = "WorldObject.kind must not be empty."
            raise ConfigurationError(msg)

    def to_dict(self) -> dict[str, JsonValue]:
        """Return a JSON-friendly object dictionary."""

        return {
            "kind": self.kind,
            "amount": self.amount,
            "metadata": dict(self.metadata),
        }

    @classmethod
    def from_dict(cls, data: dict[str, JsonValue]) -> WorldObject:
        """Restore a WorldObject from ``to_dict()`` output."""

        kind = data.get("kind")
        amount = data.get("amount", 0.0)
        metadata = data.get("metadata", {})
        if not isinstance(kind, str):
            msg = "WorldObject data requires a string kind."
            raise ConfigurationError(msg)
        if not isinstance(amount, int | float):
            msg = "WorldObject data requires numeric amount."
            raise ConfigurationError(msg)
        if not isinstance(metadata, dict):
            msg = "WorldObject data requires object metadata."
            raise ConfigurationError(msg)
        return cls(kind=kind, amount=float(amount), metadata=metadata)


@dataclass(slots=True)
class World2D:
    """A deterministic grid world with walls, resources, custom cells, objects, and one marker."""

    width: int
    height: int
    walls: set[Position] = field(default_factory=set)
    resources: dict[Position, float] = field(default_factory=dict)
    agent_position: Position | None = None
    custom_cells: dict[Position, str] = field(default_factory=dict)
    objects: dict[Position, tuple[WorldObject, ...]] = field(default_factory=dict)

    EMPTY: ClassVar[str] = "."
    WALL: ClassVar[str] = "#"
    RESOURCE: ClassVar[str] = "*"
    AGENT: ClassVar[str] = "A"

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            msg = "World dimensions must be positive."
            raise ConfigurationError(msg)
        all_positions = (
            self.walls | set(self.resources) | set(self.custom_cells) | set(self.objects)
        )
        for position in all_positions:
            if not self.in_bounds(position):
                msg = f"Position {position!r} is outside the world."
                raise PlacementError(msg)
        if self.agent_position is not None and not self.in_bounds(self.agent_position):
            msg = f"Agent position {self.agent_position!r} is outside the world."
            raise PlacementError(msg)
        self.objects = {position: tuple(objects) for position, objects in self.objects.items()}

    @classmethod
    def from_ascii(cls, ascii_map: str, *, allow_custom_cells: bool = False) -> World2D:
        """Create a world from ASCII rows.

        Built-in symbols are '.', '#', '*'/'F', and 'A'. Unknown symbols fail by
        default. With ``allow_custom_cells=True``, unknown non-whitespace symbols
        are stored as custom cell metadata markers that custom action handlers
        can inspect.
        """

        rows = [line.rstrip() for line in ascii_map.strip().splitlines() if line.strip()]
        if not rows:
            msg = "ASCII map must contain at least one row."
            raise ConfigurationError(msg)
        width = len(rows[0])
        if any(len(row) != width for row in rows):
            msg = "All ASCII map rows must have the same width."
            raise ConfigurationError(msg)
        walls: set[Position] = set()
        resources: dict[Position, float] = {}
        custom_cells: dict[Position, str] = {}
        agent_position: Position | None = None
        for y, row in enumerate(rows):
            for x, char in enumerate(row):
                position = (x, y)
                if char == cls.WALL:
                    walls.add(position)
                elif char in {cls.RESOURCE, "F"}:
                    resources[position] = 2.0
                elif char == cls.AGENT:
                    if agent_position is not None:
                        msg = "ASCII map supports only one tracked agent."
                        raise ConfigurationError(msg)
                    agent_position = position
                elif char == cls.EMPTY:
                    continue
                elif allow_custom_cells:
                    custom_cells[position] = char
                else:
                    msg = f"Unsupported ASCII map symbol {char!r}."
                    raise ConfigurationError(msg)
        return cls(
            width=width,
            height=len(rows),
            walls=walls,
            resources=resources,
            agent_position=agent_position,
            custom_cells=custom_cells,
        )

    @classmethod
    def from_dict(cls, data: dict[str, JsonValue]) -> World2D:
        """Restore a world from ``to_dict()`` output."""

        width = data.get("width")
        height = data.get("height")
        if not isinstance(width, int) or not isinstance(height, int):
            msg = "World data requires integer width and height."
            raise ConfigurationError(msg)
        walls = {_position(item) for item in _list(data.get("walls", []), "walls")}
        resources: dict[Position, float] = {}
        for item in _list(data.get("resources", []), "resources"):
            if not isinstance(item, list) or len(item) != 2 or not isinstance(item[1], int | float):
                msg = "World resources must be [position, amount] pairs."
                raise ConfigurationError(msg)
            resources[_position(item[0])] = float(item[1])
        custom_cells: dict[Position, str] = {}
        for item in _list(data.get("custom_cells", []), "custom_cells"):
            if not isinstance(item, list) or len(item) != 2 or not isinstance(item[1], str):
                msg = "World custom_cells must be [position, marker] pairs."
                raise ConfigurationError(msg)
            custom_cells[_position(item[0])] = item[1]
        objects: dict[Position, tuple[WorldObject, ...]] = {}
        for item in _list(data.get("objects", []), "objects"):
            if not isinstance(item, list) or len(item) != 2 or not isinstance(item[1], list):
                msg = "World objects must be [position, objects] pairs."
                raise ConfigurationError(msg)
            object_items = []
            for raw_object in item[1]:
                if not isinstance(raw_object, dict):
                    msg = "World object entry must be a dictionary."
                    raise ConfigurationError(msg)
                object_items.append(WorldObject.from_dict(raw_object))
            objects[_position(item[0])] = tuple(object_items)
        raw_agent = data.get("agent_position")
        agent_position = None if raw_agent is None else _position(raw_agent)
        return cls(
            width=width,
            height=height,
            walls=walls,
            resources=resources,
            agent_position=agent_position,
            custom_cells=custom_cells,
            objects=objects,
        )

    def clone(self) -> World2D:
        """Return a deterministic clone for replay and perturbation tests."""

        return World2D(
            width=self.width,
            height=self.height,
            walls=set(self.walls),
            resources=dict(self.resources),
            agent_position=self.agent_position,
            custom_cells=dict(self.custom_cells),
            objects={position: tuple(objects) for position, objects in self.objects.items()},
        )

    def in_bounds(self, position: Position) -> bool:
        """Return whether ``position`` is inside the grid."""

        x, y = position
        return 0 <= x < self.width and 0 <= y < self.height

    def is_wall(self, position: Position) -> bool:
        """Return whether ``position`` contains a wall."""

        return position in self.walls

    def get_cell(self, position: Position) -> str:
        """Return the visible cell symbol at ``position``."""

        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        if self.agent_position == position:
            return self.AGENT
        if position in self.walls:
            return self.WALL
        if position in self.resources:
            return self.RESOURCE
        custom = self.custom_cells.get(position)
        if custom is not None:
            return custom
        return self.EMPTY

    def set_cell(self, position: Position, value: str) -> None:
        """Set a cell to '.', '#', '*'/'F', or 'A'."""

        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        self.walls.discard(position)
        self.resources.pop(position, None)
        self.custom_cells.pop(position, None)
        if self.agent_position == position:
            self.agent_position = None
        if value == self.WALL:
            self.walls.add(position)
        elif value in {self.RESOURCE, "F"}:
            self.resources[position] = 2.0
        elif value == self.AGENT:
            self.agent_position = position
        elif value != self.EMPTY:
            msg = f"Unsupported cell value {value!r}. Use set_custom_cell() for metadata markers."
            raise ConfigurationError(msg)

    def set_custom_cell(self, position: Position, marker: str) -> None:
        """Store a custom metadata marker at ``position``.

        Custom cells are metadata only. They are not walls, resources, or ATP.
        Custom action handlers may read them through get_custom_cell().
        """

        if len(marker) != 1 or marker in {self.EMPTY, self.WALL, self.RESOURCE, "F", self.AGENT}:
            msg = "Custom cell marker must be one non-built-in character."
            raise ConfigurationError(msg)
        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        self.walls.discard(position)
        self.resources.pop(position, None)
        if self.agent_position == position:
            self.agent_position = None
        self.custom_cells[position] = marker

    def get_custom_cell(self, position: Position) -> str | None:
        """Return a custom cell marker, if present."""

        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        return self.custom_cells.get(position)

    def add_object(self, position: Position, obj: WorldObject) -> None:
        """Add a WorldObject to ``position``."""

        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        current = self.objects.get(position, ())
        self.objects[position] = (*current, obj)

    def objects_at(self, position: Position) -> tuple[WorldObject, ...]:
        """Return objects at ``position`` in insertion order."""

        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        return self.objects.get(position, ())

    def remove_objects(
        self, position: Position, *, kind: str | None = None
    ) -> tuple[WorldObject, ...]:
        """Remove and return objects at ``position``, optionally filtered by kind."""

        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        existing = self.objects.get(position, ())
        if kind is None:
            self.objects.pop(position, None)
            return existing
        removed = tuple(obj for obj in existing if obj.kind == kind)
        kept = tuple(obj for obj in existing if obj.kind != kind)
        if kept:
            self.objects[position] = kept
        else:
            self.objects.pop(position, None)
        return removed

    def move_agent(self, start: Position, delta: Position) -> tuple[Position, str]:
        """Attempt to move an agent and return ``(new_position, reason)``."""

        target = (start[0] + delta[0], start[1] + delta[1])
        if not self.in_bounds(target):
            return start, "out_of_bounds"
        if target in self.walls:
            return start, "wall_blocked"
        self.agent_position = target
        return target, "moved"

    def place_resource(self, position: Position, amount: float = 2.0) -> None:
        """Place a resource at ``position``."""

        if amount <= 0:
            msg = "Resource amount must be positive."
            raise ConfigurationError(msg)
        if not self.in_bounds(position):
            msg = f"Position {position!r} is outside the world."
            raise PlacementError(msg)
        if position in self.walls:
            msg = "Cannot place a resource inside a wall."
            raise PlacementError(msg)
        self.custom_cells.pop(position, None)
        self.resources[position] = amount

    def resource_amount(self, position: Position) -> float:
        """Return resource ATP at ``position`` without mutating the world."""

        return self.resources.get(position, 0.0)

    def collect_resource(self, position: Position) -> float:
        """Collect and remove a resource. Return collected ATP, or zero."""

        return self.resources.pop(position, 0.0)

    def nearby_resource(self, position: Position) -> bool:
        """Return whether a resource exists in the Moore neighborhood."""

        return any(resource in self._neighbors(position) for resource in self.resources)

    def nearby_wall(self, position: Position) -> bool:
        """Return whether a wall exists in the Moore neighborhood."""

        return any(wall in self._neighbors(position) for wall in self.walls)

    def render_ascii(self) -> str:
        """Render the world as ASCII."""

        rows: list[str] = []
        for y in range(self.height):
            chars: list[str] = []
            for x in range(self.width):
                chars.append(self.get_cell((x, y)))
            rows.append("".join(chars))
        return "\n".join(rows)

    def to_dict(self) -> dict[str, JsonValue]:
        """Return a deterministic JSON-friendly world representation."""

        walls: list[JsonValue] = [_position_to_json(position) for position in sorted(self.walls)]
        resources: list[JsonValue] = [
            [_position_to_json(position), amount]
            for position, amount in sorted(self.resources.items())
        ]
        custom_cells: list[JsonValue] = [
            [_position_to_json(position), marker]
            for position, marker in sorted(self.custom_cells.items())
        ]
        objects_json: list[JsonValue] = []
        for position, objects in sorted(self.objects.items()):
            object_items: list[JsonValue] = [obj.to_dict() for obj in objects]
            objects_json.append([_position_to_json(position), object_items])
        agent_position: JsonValue = (
            _position_to_json(self.agent_position) if self.agent_position is not None else None
        )
        return {
            "width": self.width,
            "height": self.height,
            "walls": walls,
            "resources": resources,
            "custom_cells": custom_cells,
            "objects": objects_json,
            "agent_position": agent_position,
        }

    def digest(self) -> str:
        """Return a stable hash of world state."""

        return hashlib.sha256(
            json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()

    @staticmethod
    def movement_delta(name: str) -> Position:
        """Return a movement delta for a movement action name."""

        deltas: dict[str, Position] = {
            "MOVE_NORTH": (0, -1),
            "MOVE_SOUTH": (0, 1),
            "MOVE_EAST": (1, 0),
            "MOVE_WEST": (-1, 0),
        }
        try:
            return deltas[name]
        except KeyError:
            expected = ", ".join(sorted(deltas))
            msg = f"Unknown movement action {name!r}. Expected one of: {expected}."
            raise ConfigurationError(msg) from None

    def _neighbors(self, position: Position) -> set[Position]:
        x, y = position
        neighbors: set[Position] = set()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                candidate = (x + dx, y + dy)
                if self.in_bounds(candidate):
                    neighbors.add(candidate)
        return neighbors


def _list(value: JsonValue, name: str) -> list[JsonValue]:
    if not isinstance(value, list):
        msg = f"World data field {name!r} must be a list."
        raise ConfigurationError(msg)
    return value


def _position_to_json(position: Position) -> list[JsonValue]:
    return [position[0], position[1]]


def _position(value: JsonValue) -> Position:
    if (
        not isinstance(value, list)
        or len(value) != 2
        or not isinstance(value[0], int)
        or not isinstance(value[1], int)
    ):
        msg = "Position data must be [x, y]."
        raise ConfigurationError(msg)
    return (value[0], value[1])
