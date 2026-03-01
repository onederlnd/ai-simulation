# world/resources.py

import random

TERRAIN_YEILD = {
    "plains": {"food": (4, 8), "wood": (1, 3), "stone": (0, 0), "gold": (1, 2)},
    "forest": {"food": (2, 5), "wood": (4, 8), "stone": (0, 0), "gold": (1, 2)},
    "mountains": {"food": (1, 2), "wood": (1, 2), "stone": (4, 8), "gold": (2, 4)},
    "river ": {"food": (5, 10), "wood": (1, 2), "stone": (1, 2), "gold": (2, 4)},
}


def produce_resources(tribe, world):
    totals = {"food": 0, "wood": 0, "stone": 0, "gold": 0}

    for x, y in tribe.territory:
        tile = world.grid[y][x]
        terrain = tile.terrain
        yields = TERRAIN_YEILD.get(terrain, TERRAIN_YEILD["plains"])

        richness_ratio = tile.resource_richness / 20.0

        for resource, (low, high) in yields.items():
            amount = random.randint(low, high)
            amount = max(0, int(amount * richness_ratio))
            totals[resource] += amount

        tile.resource_richness = max(1, tile.resource_richness - random.uniform(0, 0.3))
    tribe.food = getattr(tribe, "food", 0) + totals["food"]
    tribe.wood = getattr(tribe, "wood", 0) + totals["wood"]
    tribe.stone = getattr(tribe, "stone", 0) + totals["stone"]
    tribe.gold = getattr(tribe, "gold", 0) + totals["gold"]

    tribe.resources = tribe.gold
    return totals


def regenerate_tiles(world):
    from config import REGENERATION_RATE, MAX_RICHNESS

    for row in world.grid:
        for tile in row:
            if tile.resource_richness < MAX_RICHNESS:
                tile.resource_richness = min(
                    MAX_RICHNESS, tile.resource_richness + REGENERATION_RATE
                )
