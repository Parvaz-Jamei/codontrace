"""Round-trip library objects through dictionaries without file I/O."""

from codontrace import (
    AgentFactory,
    AgentSpec,
    InitializationConfig,
    Simulation,
    SimulationConfig,
    SimulationResult,
    World2D,
)

world = World2D(4, 4)
specs = AgentFactory.create_specs(
    world=world,
    config=InitializationConfig(count=2, seed=7, placement_strategy="grid"),
)
restored_specs = tuple(AgentSpec.from_dict(spec.to_dict()) for spec in specs)
agents = AgentFactory.from_specs(restored_specs, world=world)
result = Simulation.run(world=world, agents=agents, config=SimulationConfig(steps=2, seed=7))
restored_result = SimulationResult.from_dict(result.to_dict())
print(restored_result.summary())
