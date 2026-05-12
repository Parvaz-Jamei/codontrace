"""Quick factory example for codontrace v0.2.0a3."""

from codontrace import CausalReplay, WhiteBoxAgent, World2D

world = World2D.from_ascii(
    """
....
.A*.
....
"""
)

agent = WhiteBoxAgent.quick(
    genome=["101", "111", "000"],
    atp=5.0,
    position=(1, 1),
)

trace = agent.run(world, steps=3)
explanation = CausalReplay.explain_last_action(trace)

print(world.render_ascii())
print(explanation.summary)
