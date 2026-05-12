"""Skeleton for a third-party action plugin package.

In a real plugin package, expose this in pyproject.toml:

[project.entry-points."codontrace.actions"]
my_actions = "my_package.actions:register_actions"
"""

from codontrace import ActionContext, ActionRegistry, ActionResult, EnergyEffect


def rest_handler(ctx: ActionContext) -> ActionResult:
    return ActionResult.executed(
        reason="rested",
        position_after=ctx.position,
        world_delta={"rest": True},
        energy=EnergyEffect(credit=0.25, reason="rest_recovery"),
    )


def register_actions(registry: ActionRegistry) -> ActionRegistry:
    return registry.extend("REST", rest_handler)


print(register_actions(ActionRegistry()).names())
