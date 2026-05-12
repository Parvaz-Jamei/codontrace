"""Use WorldObject metadata from a custom research app."""

from codontrace import World2D, WorldObject

world = World2D(5, 5)
world.add_object((2, 2), WorldObject(kind="FOOD", amount=3.0, metadata={"label": "sample"}))
print(world.objects_at((2, 2)))
print(world.to_dict()["objects"])
