"""Causal replay demo for codontrace v0.2.0a3."""

from codontrace import (
    ATPAccount,
    CausalReplay,
    CodonTable,
    SemanticGenome,
    Trace,
    WhiteBoxAgent,
    World2D,
)


def main() -> None:
    world = World2D.from_ascii(
        """
...
.A.
...
"""
    )
    snapshot = world.clone()
    agent = WhiteBoxAgent(
        id="agent-1",
        genome=SemanticGenome.from_codons(["101"]),
        codon_table=CodonTable.default_minimal(),
        atp_account=ATPAccount(initial_atp=5.0),
        position=(1, 1),
    )
    trace = Trace()
    agent.step(world, trace)
    explanation = CausalReplay.explain_last_action(trace, snapshot)
    print(explanation.summary)
    for result in explanation.perturbation_results:
        print(result.to_dict())


if __name__ == "__main__":
    main()
