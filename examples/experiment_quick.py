"""One-call experiment quickstart for codontrace."""

from codontrace import AgentProfile, Experiment

result = Experiment.quick(
    world_ascii="""
........
..#.....
....*...
........
""",
    agent_count=3,
    seed=42,
    steps=5,
    profiles=(
        AgentProfile(name="explorer", count=2, preferred_codons=("101", "011")),
        AgentProfile(name="collector", count=1, preferred_codons=("111", "001")),
    ),
)

print(result.summary())
