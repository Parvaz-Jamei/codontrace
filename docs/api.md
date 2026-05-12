# Public API Highlights

## Professional multi-agent run

```python
from codontrace import AgentFactory, AgentProfile, InitializationConfig, Simulation, SimulationConfig, World2D

world = World2D.from_ascii("""
........
..#.....
....*...
........
""")

agents = AgentFactory.create_many(
    world=world,
    config=InitializationConfig(
        count=20,
        seed=42,
        genome_strategy="profiled_random",
        placement_strategy="poisson_disk",
        profiles=(
            AgentProfile(name="explorer", count=10, preferred_codons=("101", "011")),
            AgentProfile(name="collector", count=10, preferred_codons=("111", "001")),
        ),
    ),
)

result = Simulation.run(
    world=world,
    agents=agents,
    config=SimulationConfig(steps=50, scheduler="random_order", seed=42),
)

print(result.trace_digest)
```

## Beginner quick run

```python
from codontrace import AgentProfile, Experiment

result = Experiment.quick(
    world_ascii="""
........
..#.....
....*...
........
""",
    agent_count=20,
    seed=42,
    steps=50,
    profiles=(
        AgentProfile(name="explorer", count=10, preferred_codons=("101", "011")),
        AgentProfile(name="collector", count=10, preferred_codons=("111", "001")),
    ),
)

print(result.summary())
```

## Reproducible specs

```python
from codontrace import (
    AgentFactory,
    AgentProfile,
    AgentSpec,
    InitializationConfig,
    Simulation,
    SimulationConfig,
    SimulationResult,
    Trace,
    World2D,
)

world = World2D(8, 8)
config = InitializationConfig(
    count=4,
    seed=11,
    profiles=(AgentProfile(name="explorer", count=4, genome_length=3),),
)
specs = AgentFactory.create_specs(world=world, config=config)
payload = [spec.to_dict() for spec in specs]
restored = tuple(AgentSpec.from_dict(item) for item in payload)
```

## Object-based serialization

```python
agents = AgentFactory.create_many(world=world, config=config)
result = Simulation.run(
    world=world,
    agents=agents,
    config=SimulationConfig(steps=3, scheduler="round_robin"),
)

jsonl_text = result.trace.to_jsonl_string()
restored_trace = Trace.from_jsonl_string(jsonl_text)

world_payload = world.to_dict()
restored_world = World2D.from_dict(world_payload)

result_payload = result.to_dict()
restored_result = SimulationResult.from_dict(result_payload)
```

The core API does not perform path-based save/load operations. User applications own file I/O, notebooks, dashboards, reports, and visualizations.
