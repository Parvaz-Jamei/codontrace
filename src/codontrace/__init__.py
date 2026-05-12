"""Public API for CodonTrace v0.2.0a3 Library-First Extensible Core."""

from codontrace.actions import (
    ActionContext,
    ActionHandler,
    ActionRegistry,
    ActionResult,
    ActionStatus,
    EnergyEffect,
    WorldView,
    default_action_registry,
)
from codontrace.agent import Agent, RunResult, WhiteBoxAgent
from codontrace.codon import Action, ActionName, Codon, CodonTable
from codontrace.energy import ATPAccount, ATPBudget, ATPLedgerEntry
from codontrace.errors import (
    CodonTraceError,
    ConfigurationError,
    InsufficientATPError,
    PlacementError,
    PluginError,
    ReplayError,
    UnsupportedActionError,
)
from codontrace.experiment import Experiment
from codontrace.genome import Genome, SemanticGenome
from codontrace.initialization import (
    AgentFactory,
    AgentProfile,
    AgentSpec,
    GenomeStrategyHandler,
    InitializationConfig,
    LineageConfig,
)
from codontrace.mutation import Mutation, MutationLog
from codontrace.plugins import discover_action_plugins
from codontrace.replay import (
    CausalReplay,
    Explanation,
    PerturbationResult,
    ReplayResult,
    ReplaySnapshot,
)
from codontrace.rng import RNGManager
from codontrace.simulation import Simulation, SimulationConfig, SimulationResult
from codontrace.trace import Trace, TraceEvent
from codontrace.world import World2D, WorldObject

__version__ = "0.2.0a3"

__all__ = [
    "Action",
    "ActionContext",
    "ActionHandler",
    "ActionName",
    "ActionRegistry",
    "ActionResult",
    "ActionStatus",
    "Agent",
    "AgentFactory",
    "AgentProfile",
    "AgentSpec",
    "ATPAccount",
    "ATPBudget",
    "ATPLedgerEntry",
    "CodonTraceError",
    "CausalReplay",
    "Codon",
    "CodonTable",
    "ConfigurationError",
    "EnergyEffect",
    "Experiment",
    "Explanation",
    "Genome",
    "GenomeStrategyHandler",
    "InitializationConfig",
    "InsufficientATPError",
    "LineageConfig",
    "Mutation",
    "MutationLog",
    "PerturbationResult",
    "PlacementError",
    "PluginError",
    "ReplayError",
    "ReplayResult",
    "ReplaySnapshot",
    "RNGManager",
    "RunResult",
    "SemanticGenome",
    "Simulation",
    "SimulationConfig",
    "SimulationResult",
    "Trace",
    "TraceEvent",
    "UnsupportedActionError",
    "WhiteBoxAgent",
    "World2D",
    "WorldView",
    "WorldObject",
    "default_action_registry",
    "discover_action_plugins",
    "__version__",
]
