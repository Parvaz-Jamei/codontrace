# Extensibility

`codontrace` v0.2.0a3 supports three extension paths without changing core code:

1. **Custom actions** through `ActionRegistry`.
2. **Ledger-safe ATP effects** through `EnergyEffect` returned in `ActionResult.energy`.
3. **Installed plugin packages** discovered from package metadata entry points.

## Custom action with ATP effect

```python
from codontrace import Codon, CodonTable
from codontrace.actions import ActionContext, ActionResult, EnergyEffect, default_action_registry


def charge(ctx: ActionContext) -> ActionResult:
    return ActionResult.executed(
        reason="charged",
        position_after=ctx.position,
        world_delta={"charged": True},
        energy=EnergyEffect(credit=1.0, reason="charge_action"),
    )


table = CodonTable.default_minimal().replace(Codon("001", "CHARGE", 0.0))
registry = default_action_registry().extend("CHARGE", charge)
```

Handlers do not receive `ATPAccount`. The agent core applies credits/debits and records ledger entry ids in `TraceEvent.ledger_entry_ids`.

## Plugin entry point

Plugin packages can expose a registrar:

```toml
[project.entry-points."codontrace.actions"]
my_actions = "my_package.actions:register_actions"
```

```python
from codontrace import ActionRegistry


def register_actions(registry: ActionRegistry) -> ActionRegistry:
    return registry.extend("REST", rest_handler)
```

Consumers can load installed plugins:

```python
from codontrace import discover_action_plugins

registry = discover_action_plugins()
```

## World objects

`WorldObject` is metadata for domain-specific entities such as food, hazards, beacons, nests, or lights.

```python
from codontrace import World2D, WorldObject

world = World2D(5, 5)
world.add_object((2, 2), WorldObject(kind="FOOD", amount=3.0, metadata={"source": "demo"}))
objects = world.objects_at((2, 2))
removed = world.remove_objects((2, 2), kind="FOOD")
```
