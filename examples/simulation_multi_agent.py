"""Run multiple agents through the library-first Simulation API."""

from codontrace import AgentFactory, InitializationConfig, Simulation, SimulationConfig, World2D

world = World2D.from_ascii(
    """
....
....
....
....
"""
)
agents = AgentFactory.create_many(
    world=world,
    config=InitializationConfig(count=3, seed=42, placement_strategy="grid"),
)
result = Simulation.run(
    world=world,
    agents=agents,
    config=SimulationConfig(steps=5, scheduler="random_order", seed=42),
)
print(result.summary())
