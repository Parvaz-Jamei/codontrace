"""Deterministic multi-agent simulation runner."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Literal

from codontrace._types import JsonValue, Position
from codontrace.agent import WhiteBoxAgent
from codontrace.errors import ConfigurationError, ReplayError
from codontrace.rng import RNGManager
from codontrace.trace import Trace
from codontrace.world import World2D

SchedulerName = Literal["sequential", "round_robin", "random_order"]
CollisionPolicy = Literal["block", "allow_overlap"]
TraceMode = Literal["combined"]


@dataclass(frozen=True, slots=True)
class SimulationConfig:
    """Configuration for deterministic multi-agent runs."""

    steps: int
    scheduler: SchedulerName = "sequential"
    collision_policy: CollisionPolicy = "block"
    trace_mode: TraceMode = "combined"
    seed: int | None = None

    def __post_init__(self) -> None:
        if self.steps < 0:
            msg = "SimulationConfig.steps cannot be negative."
            raise ConfigurationError(msg)
        if self.scheduler not in {"sequential", "round_robin", "random_order"}:
            msg = f"Unsupported scheduler {self.scheduler!r}."
            raise ConfigurationError(msg)
        if self.collision_policy not in {"block", "allow_overlap"}:
            msg = f"Unsupported collision_policy {self.collision_policy!r}."
            raise ConfigurationError(msg)
        if self.trace_mode != "combined":
            msg = "Only trace_mode='combined' is supported in v0.2.0a2."
            raise ConfigurationError(msg)


@dataclass(frozen=True, slots=True)
class SimulationResult:
    """Result of a multi-agent simulation.

    This is a library object. It intentionally provides object/dict conversion
    only and performs no file I/O.
    """

    __hash__: ClassVar[None] = None  # type: ignore[assignment]

    trace: Trace
    final_world: World2D
    agent_states: tuple[dict[str, JsonValue], ...]
    world_digest: str
    trace_digest: str

    def to_dict(self) -> dict[str, JsonValue]:
        """Return a JSON-friendly result dictionary."""

        trace_items: list[JsonValue] = [item for item in self.trace.to_list()]
        agent_states: list[JsonValue] = [dict(state) for state in self.agent_states]
        final_world: JsonValue = self.final_world.to_dict()
        return {
            "trace": trace_items,
            "final_world": final_world,
            "agent_states": agent_states,
            "world_digest": self.world_digest,
            "trace_digest": self.trace_digest,
        }

    @classmethod
    def from_dict(cls, data: dict[str, JsonValue]) -> SimulationResult:
        """Restore a SimulationResult from ``to_dict()`` output; no file I/O is performed."""

        trace_raw = data.get("trace")
        world_raw = data.get("final_world")
        states_raw = data.get("agent_states")
        world_digest = data.get("world_digest")
        trace_digest = data.get("trace_digest")
        if not isinstance(trace_raw, list):
            msg = "SimulationResult.trace must be a list."
            raise ReplayError(msg)
        trace_items: list[dict[str, JsonValue]] = []
        for item in trace_raw:
            if not isinstance(item, dict):
                msg = "SimulationResult.trace entries must be dictionaries."
                raise ReplayError(msg)
            trace_items.append(item)
        if not isinstance(world_raw, dict):
            msg = "SimulationResult.final_world must be a dictionary."
            raise ReplayError(msg)
        if not isinstance(states_raw, list) or not all(
            isinstance(item, dict) for item in states_raw
        ):
            msg = "SimulationResult.agent_states must be a list of dictionaries."
            raise ReplayError(msg)
        if not isinstance(world_digest, str) or not isinstance(trace_digest, str):
            msg = "SimulationResult digests must be strings."
            raise ReplayError(msg)
        return cls(
            trace=Trace.from_list(trace_items),
            final_world=World2D.from_dict(world_raw),
            agent_states=tuple(item for item in states_raw if isinstance(item, dict)),
            world_digest=world_digest,
            trace_digest=trace_digest,
        )

    def summary(self) -> dict[str, JsonValue]:
        """Return a compact run summary for notebooks and examples."""

        return {
            "events": len(self.trace),
            "agents": len(self.agent_states),
            "world_digest": self.world_digest,
            "trace_digest": self.trace_digest,
        }


class Simulation:
    """Multi-agent runtime for deterministic codontrace experiments."""

    @staticmethod
    def run(
        *,
        world: World2D,
        agents: tuple[WhiteBoxAgent, ...],
        config: SimulationConfig,
    ) -> SimulationResult:
        """Run ``agents`` in ``world`` according to ``config``."""

        if not agents:
            msg = "Simulation.run() requires at least one agent."
            raise ConfigurationError(msg)
        _validate_agents(world, agents)
        runtime_world = world.clone()
        trace = Trace()
        rng = RNGManager(seed=config.seed).fork("simulation")
        for tick in range(config.steps):
            order = _order_agents(agents, config.scheduler, rng.fork(f"tick-{tick}"))
            occupied = {agent.position for agent in agents}
            for agent in order:
                previous_position = agent.position
                virtual_walls = _collision_walls(
                    occupied=occupied,
                    previous_position=previous_position,
                    policy=config.collision_policy,
                )
                original_walls = set(runtime_world.walls)
                runtime_world.walls.update(virtual_walls)
                try:
                    agent.step(runtime_world, trace)
                finally:
                    runtime_world.walls = original_walls
                occupied.discard(previous_position)
                occupied.add(agent.position)
        runtime_world.agent_position = None
        states = tuple(_agent_state(agent) for agent in sorted(agents, key=lambda item: item.id))
        return SimulationResult(
            trace=trace,
            final_world=runtime_world,
            agent_states=states,
            world_digest=runtime_world.digest(),
            trace_digest=trace.digest(),
        )


def _validate_agents(world: World2D, agents: tuple[WhiteBoxAgent, ...]) -> None:
    seen_ids: set[str] = set()
    seen_positions: set[Position] = set()
    for agent in agents:
        if agent.id in seen_ids:
            msg = f"Duplicate agent id {agent.id!r}."
            raise ConfigurationError(msg)
        seen_ids.add(agent.id)
        if not world.in_bounds(agent.position):
            msg = f"Agent {agent.id!r} starts outside the world."
            raise ConfigurationError(msg)
        if world.is_wall(agent.position):
            msg = f"Agent {agent.id!r} starts on a wall."
            raise ConfigurationError(msg)
        if agent.position in seen_positions:
            msg = f"Multiple agents start at {agent.position!r}."
            raise ConfigurationError(msg)
        seen_positions.add(agent.position)


def _order_agents(
    agents: tuple[WhiteBoxAgent, ...],
    scheduler: SchedulerName,
    rng: RNGManager,
) -> tuple[WhiteBoxAgent, ...]:
    ordered = tuple(sorted(agents, key=lambda agent: agent.id))
    if scheduler in {"sequential", "round_robin"}:
        return ordered
    items = list(ordered)
    for index in range(len(items) - 1, 0, -1):
        swap = rng.randrange(index + 1)
        items[index], items[swap] = items[swap], items[index]
    return tuple(items)


def _collision_walls(
    *,
    occupied: set[Position],
    previous_position: Position,
    policy: CollisionPolicy,
) -> set[Position]:
    if policy == "allow_overlap":
        return set()
    return set(occupied - {previous_position})


def _agent_state(agent: WhiteBoxAgent) -> dict[str, JsonValue]:
    return {
        "id": agent.id,
        "position": list(agent.position),
        "atp": agent.atp_account.current_atp,
        "cursor": agent.cursor,
        "step_index": agent.step_index,
        "profile": agent.profile,
        "lineage_id": agent.lineage_id,
        "parent_id": agent.parent_id,
        "generation": agent.generation,
        "genome": list(agent.genome.to_codons()),
        "state_digest": agent.state_digest(),
    }
