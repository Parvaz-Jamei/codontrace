"""Quickstart for codontrace v0.2.0a3."""

from codontrace import WhiteBoxAgent, World2D


def main() -> None:
    world = World2D.from_ascii(
        """
....
.A*.
....
"""
    )
    agent = WhiteBoxAgent.from_world(world, genome="101111000", initial_atp=5.0)
    result = agent.run_trial(world, steps=3, explain=True)

    print("Last action:", result.trace.last().action)
    if result.explanation is not None:
        print("Explanation:", result.explanation.summary)
    print("Final world:")
    print(result.world.render_ascii())


if __name__ == "__main__":
    main()
