"""Create deterministic lineage-seeded initialization metadata."""

from codontrace import AgentFactory, InitializationConfig, World2D

world = World2D(width=10, height=6)

agents = AgentFactory.create_many(
    world=world,
    config=InitializationConfig(
        count=10,
        seed=7,
        genome_strategy="lineage_seeded",
        placement_strategy="poisson_disk",
        min_distance=1,
    ),
)

for agent in agents:
    print(
        agent.id,
        agent.lineage_id,
        "parent=",
        agent.parent_id,
        "gen=",
        agent.generation,
        agent.position,
        agent.genome.pretty(),
    )
