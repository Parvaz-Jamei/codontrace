"""Extensible action handlers for codontrace."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TYPE_CHECKING, ClassVar, Literal, Protocol

from codontrace._types import JsonValue, Position
from codontrace.errors import ConfigurationError

if TYPE_CHECKING:
    from codontrace.world import World2D, WorldObject


ActionStatus = Literal["executed", "blocked", "failed"]


@dataclass(frozen=True, slots=True)
class EnergyEffect:
    """Declarative ATP effect requested by a custom action handler.

    Handlers never receive the ATPAccount itself. They can only request safe,
    ledger-recorded energy effects through this value object.
    """

    credit: float = 0.0
    debit_extra: float = 0.0
    reason: str = "custom_energy_effect"

    def __post_init__(self) -> None:
        if self.credit < 0:
            msg = "EnergyEffect.credit cannot be negative."
            raise ConfigurationError(msg)
        if self.debit_extra < 0:
            msg = "EnergyEffect.debit_extra cannot be negative."
            raise ConfigurationError(msg)
        if not self.reason:
            msg = "EnergyEffect.reason must not be empty."
            raise ConfigurationError(msg)


@dataclass(frozen=True, slots=True)
class ActionResult:
    """Declarative result returned by an action handler.

    Handlers return intent/effects. The agent core remains responsible for ATP
    accounting, TraceEvent creation, and applying default world mutations.
    """

    __hash__: ClassVar[None] = None  # type: ignore[assignment]
    VALID_STATUSES: ClassVar[tuple[ActionStatus, ...]] = ("executed", "blocked", "failed")

    status: ActionStatus
    reason: str
    position_after: Position | None = None
    world_delta: dict[str, JsonValue] | None = None
    energy: EnergyEffect | None = None

    def __post_init__(self) -> None:
        if self.status not in self.VALID_STATUSES:
            expected = ", ".join(self.VALID_STATUSES)
            msg = f"Invalid ActionResult.status {self.status!r}. Expected one of: {expected}."
            raise ConfigurationError(msg)
        if not self.reason:
            msg = "ActionResult.reason must not be empty."
            raise ConfigurationError(msg)

    @classmethod
    def executed(
        cls,
        *,
        reason: str,
        position_after: Position | None = None,
        world_delta: dict[str, JsonValue] | None = None,
        energy: EnergyEffect | None = None,
    ) -> ActionResult:
        """Create a successful action result without spelling the status string."""

        return cls(
            status="executed",
            reason=reason,
            position_after=position_after,
            world_delta=world_delta,
            energy=energy,
        )

    @classmethod
    def blocked(
        cls,
        *,
        reason: str,
        position_after: Position | None = None,
        world_delta: dict[str, JsonValue] | None = None,
        energy: EnergyEffect | None = None,
    ) -> ActionResult:
        """Create a blocked action result without spelling the status string."""

        return cls(
            status="blocked",
            reason=reason,
            position_after=position_after,
            world_delta=world_delta,
            energy=energy,
        )

    @classmethod
    def failed(
        cls,
        *,
        reason: str,
        position_after: Position | None = None,
        world_delta: dict[str, JsonValue] | None = None,
        energy: EnergyEffect | None = None,
    ) -> ActionResult:
        """Create a failed action result without spelling the status string."""

        return cls(
            status="failed",
            reason=reason,
            position_after=position_after,
            world_delta=world_delta,
            energy=energy,
        )


@dataclass(frozen=True, slots=True)
class WorldView:
    """Read-only view over World2D for custom action handlers."""

    __hash__: ClassVar[None] = None  # type: ignore[assignment]

    _world: World2D = field(repr=False)

    def in_bounds(self, position: Position) -> bool:
        """Return whether ``position`` is inside the grid."""

        return self._world.in_bounds(position)

    def is_wall(self, position: Position) -> bool:
        """Return whether ``position`` contains a wall."""

        return self._world.is_wall(position)

    def resource_amount(self, position: Position) -> float:
        """Return resource ATP at ``position`` without mutating the world."""

        return self._world.resource_amount(position)

    def nearby_resource(self, position: Position) -> bool:
        """Return whether a resource exists in the Moore neighborhood."""

        return self._world.nearby_resource(position)

    def nearby_wall(self, position: Position) -> bool:
        """Return whether a wall exists in the Moore neighborhood."""

        return self._world.nearby_wall(position)

    def get_custom_cell(self, position: Position) -> str | None:
        """Return a custom cell marker, if present."""

        return self._world.get_custom_cell(position)

    def objects_at(self, position: Position) -> tuple[WorldObject, ...]:
        """Return immutable object metadata at ``position``."""

        return self._world.objects_at(position)


@dataclass(frozen=True, slots=True)
class ActionContext:
    """Frozen context object passed to action handlers.

    Prefer ``ctx.view`` for read-only world inspection. The context object itself
    is frozen, but ``ctx.world`` remains a mutable World2D for backward
    compatibility and advanced deterministic experiments. Handlers that mutate
    ``ctx.world`` directly must report the mutation in ActionResult.world_delta.
    """

    __hash__: ClassVar[None] = None  # type: ignore[assignment]

    agent_id: str
    position: Position
    codon_bits: str
    action_name: str
    step_index: int
    world: World2D

    @property
    def view(self) -> WorldView:
        """Return a read-only world view for safe custom handlers."""

        return WorldView(self.world)


class ActionHandler(Protocol):
    """Structural protocol for custom action handlers.

    Callables do not need to inherit from a base class. They only need to accept
    an ActionContext and return an ActionResult.
    """

    def __call__(self, ctx: ActionContext) -> ActionResult: ...


@dataclass(frozen=True, slots=True)
class ActionRegistry:
    """Immutable-style registry from action names to handlers."""

    __hash__: ClassVar[None] = None  # type: ignore[assignment]

    _handlers: Mapping[str, ActionHandler] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_handlers", MappingProxyType(dict(self._handlers)))

    def get(self, name: str) -> ActionHandler | None:
        """Return a handler by action name, or None if unsupported."""

        return self._handlers.get(name)

    def names(self) -> tuple[str, ...]:
        """Return registered action names in deterministic order."""

        return tuple(sorted(self._handlers))

    def extend(self, name: str, handler: ActionHandler) -> ActionRegistry:
        """Return a new registry with an additional handler."""

        self._validate_name(name)
        if name in self._handlers:
            msg = f"Action handler {name!r} already exists. Use replace()."
            raise ConfigurationError(msg)
        return ActionRegistry({**self._handlers, name: handler})

    def replace(self, name: str, handler: ActionHandler) -> ActionRegistry:
        """Return a new registry replacing an existing handler."""

        self._validate_name(name)
        if name not in self._handlers:
            msg = f"Cannot replace unknown action handler {name!r}. Use extend()."
            raise ConfigurationError(msg)
        return ActionRegistry({**self._handlers, name: handler})

    @staticmethod
    def _validate_name(name: str) -> None:
        if not name or not name.replace("_", "").isalnum() or not name.isupper():
            msg = f"Invalid action name {name!r}. Use uppercase names like 'REST' or 'MOVE_EAST'."
            raise ConfigurationError(msg)


def wait_handler(ctx: ActionContext) -> ActionResult:
    """Default WAIT handler."""

    return ActionResult.executed(
        reason="waited",
        position_after=ctx.position,
        world_delta={"effect": "waited"},
    )


def sense_resource_handler(ctx: ActionContext) -> ActionResult:
    """Default SENSE_RESOURCE handler."""

    return ActionResult.executed(
        reason="sensed_resource",
        position_after=ctx.position,
        world_delta={"nearby_resource": ctx.view.nearby_resource(ctx.position)},
    )


def sense_danger_handler(ctx: ActionContext) -> ActionResult:
    """Default SENSE_DANGER handler."""

    return ActionResult.executed(
        reason="sensed_danger",
        position_after=ctx.position,
        world_delta={"nearby_wall": ctx.view.nearby_wall(ctx.position)},
    )


def _movement_handler(ctx: ActionContext, action_name: str) -> ActionResult:
    from codontrace.world import World2D

    dx, dy = World2D.movement_delta(action_name)
    target = (ctx.position[0] + dx, ctx.position[1] + dy)
    if not ctx.world.in_bounds(target):
        return ActionResult.blocked(
            reason="out_of_bounds",
            position_after=ctx.position,
            world_delta={"target": list(target), "movement": "out_of_bounds"},
        )
    if ctx.world.is_wall(target):
        return ActionResult.blocked(
            reason="wall_blocked",
            position_after=ctx.position,
            world_delta={"target": list(target), "movement": "wall_blocked"},
        )
    return ActionResult.executed(
        reason="moved",
        position_after=target,
        world_delta={"from": list(ctx.position), "to": list(target), "movement": "moved"},
    )


def move_north_handler(ctx: ActionContext) -> ActionResult:
    return _movement_handler(ctx, "MOVE_NORTH")


def move_south_handler(ctx: ActionContext) -> ActionResult:
    return _movement_handler(ctx, "MOVE_SOUTH")


def move_east_handler(ctx: ActionContext) -> ActionResult:
    return _movement_handler(ctx, "MOVE_EAST")


def move_west_handler(ctx: ActionContext) -> ActionResult:
    return _movement_handler(ctx, "MOVE_WEST")


def collect_resource_handler(ctx: ActionContext) -> ActionResult:
    """Default COLLECT_RESOURCE handler.

    The handler reads world state but does not mutate it. The agent core removes
    the resource and credits ATP after receiving this result.
    """

    amount = ctx.view.resource_amount(ctx.position)
    if amount <= 0:
        return ActionResult.blocked(
            reason="no_resource",
            position_after=ctx.position,
            world_delta={"collected_atp": 0.0, "resource_credit": 0.0},
        )
    return ActionResult.executed(
        reason="resource_collected",
        position_after=ctx.position,
        world_delta={"collected_atp": amount, "resource_credit": amount},
    )


def default_action_registry() -> ActionRegistry:
    """Return the immutable default handler registry."""

    return ActionRegistry(
        {
            "WAIT": wait_handler,
            "SENSE_RESOURCE": sense_resource_handler,
            "SENSE_DANGER": sense_danger_handler,
            "MOVE_NORTH": move_north_handler,
            "MOVE_SOUTH": move_south_handler,
            "MOVE_EAST": move_east_handler,
            "MOVE_WEST": move_west_handler,
            "COLLECT_RESOURCE": collect_resource_handler,
        }
    )
