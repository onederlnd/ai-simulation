# world/land.py

import random
from noise import pnoise2
import config
from utils import log

TERRAIN_RESOURCES = {
    "plains": (8, 12),
    "forest": (12, 18),
    "mountains": (3, 7),
}

TERRAIN_STRATEGIC = {
    "plains": 1,
    "forest": 2,
    "mountains": 3,
}


class Tile:
    def __init__(self, x, y, elevation):
        self.x = x
        self.y = y
        self.elevation = elevation
        self.has_river = False

        if elevation > 0.3:
            self.terrain = "mountains"
        elif elevation > 0.0:
            self.terrain = "forest"
        else:
            self.terrain = "plains"

        low, high = TERRAIN_RESOURCES[self.terrain]
        self.resource_richness = random.randint(low, high)
        self.strategic_value = TERRAIN_STRATEGIC[self.terrain]
        self.owner = None

    def __repr__(self):
        river = " ~river~" if self.has_river else ""
        owner = self.owner or "unclaimed"
        return f"Tile({self.x},{self.y} {self.terrain}{river} owner={owner})"


class WorldMap:
    def __init__(self):
        import config

        self.width = config.WORLD_WIDTH
        self.height = config.WORLD_HEIGHT
        self.grid = self._generate_grid()
        self._generate_rivers()

    def _generate_grid(self):
        seed_x = random.uniform(0, 1000)
        seed_y = random.uniform(0, 1000)
        grid = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                nx = (x + seed_x) / self.width * config.TERRAIN_SCALE
                ny = (y + seed_y) / self.height * config.TERRAIN_SCALE
                elevation = pnoise2(
                    nx,
                    ny,
                    octaves=config.TERRAIN_OCTAVES,
                    persistence=config.TERRAIN_PERSISTENCE,
                    lacunarity=config.TERRAIN_LACUNARITY,
                )
                row.append(Tile(x, y, elevation))
            grid.append(row)
        return grid

    def _generate_rivers(self):
        # find high elevation tiles as river sources
        all_tiles = [
            self.grid[y][x] for y in range(self.height) for x in range(self.width)
        ]
        mountain_tiles = [t for t in all_tiles if t.terrain == "mountains"]
        if not mountain_tiles:
            return

        sources = random.sample(
            mountain_tiles, min(config.NUM_RIVERS, len(mountain_tiles))
        )

        for source in sources:
            self._flow_river(source)

    def _flow_river(self, start):
        visited = set()
        current = start
        for _ in range(self.width + self.height):
            current.has_river = True
            current.terrain = "river"
            current.resource_richness = 15
            current_strategic_value = 2
            visited.add((current.x, current.y))

            # flow downhill
            neighbors = self.get_adjacent(current.x, current.y)
            neighbors = [n for n in neighbors if (n.x, n.y) not in visited]
            if not neighbors:
                break

            # prefer downhill, otherwise pick lowest neighbor
            next_tile = min(neighbors, key=lambda t: t.elevation)

            # stop at grid edge or if we've reached plains and hit the border
            if next_tile.elevation < current.elevation - 0.5:
                break

            current = next_tile

    def get_tile(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None

    def get_adjacent(self, x, y):
        neighbors = []
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            tile = self.get_tile(x + dx, y + dy)
            if tile:
                neighbors.append(tile)
        return neighbors

    def shares_border(self, tribe_a, tribe_b):
        b_tiles = set(tribe_b.territory)
        for x, y in tribe_a.territory:
            for neighbor in self.get_adjacent(x, y):
                if (neighbor.x, neighbor.y) in b_tiles:
                    return True
        return False

    def assign_starting_tiles(self, tribes):
        # spread starting positions as far apart as possible
        positions = random.sample(
            [
                (x, y)
                for x in range(self.width)
                for y in range(self.height)
                if self.grid[y][x].terrain != "mountains"
                and not self.grid[y][x].has_river
            ],
            len(tribes),
        )
        for tribe, (x, y) in zip(tribes, positions):
            tile = self.grid[y][x]
            tile.owner = tribe.name
            tribe.land = 1
            tribe.territory = [(x, y)]
            tribe.home_tile = (x, y)
            log(f"🌍 {tribe.name} starts at ({x},{y}) [{tile.terrain}]")

    def expand_tribe(self, tribe):
        alive_pop = len([a for a in tribe.agents if a.alive])
        if alive_pop < config.MIN_POP_TO_EXPAND:
            return

        candidates = []
        for x, y in tribe.territory:
            for tile in self.get_adjacent(x, y):
                if tile.owner is None and not tile.has_river:
                    candidates.append(tile)

        if not candidates:
            return

        target = max(candidates, key=lambda t: t.resource_richness)

        # mountains cost more to expand into
        cost = config.EXPANSION_COST
        if target.terrain == "mountains":
            cost = config.EXPANSION_COST * config.MOUNTAIN_EXPANSION_MULTIPLIER

        if tribe.resources < cost:
            return

        target.owner = tribe.name
        tribe.territory.append((target.x, target.y))
        tribe.land += 1
        tribe.resources -= cost
        log(f"🗺️  {tribe.name} expanded to ({target.x},{target.y}) [{target.terrain}]")

    def produce_resources(self, tribe):
        total = 0
        for x, y in tribe.territory:
            tile = self.grid[y][x]
            gain = random.randint(1, tile.resource_richness)
            # river tiles produce bonus resources
            if tile.has_river:
                gain = int(gain * 1.3)
            total += gain
        tribe.resources += total
        return total

    def get_front_distance(self, tribe_a, tribe_b):
        # estimate supply distance as avg distance from home to border tiles
        if not hasattr(tribe_a, "home_tile"):
            return 1
        hx, hy = tribe_a.home_tile
        b_set = set(tribe_b.territory)
        border_tiles = [
            (x, y)
            for x, y in tribe_a.territory
            if any((n.x, n.y) in b_set for n in self.get_adjacent(x, y))
        ]
        if not border_tiles:
            return 1
        avg_dist = sum(abs(x - hx) + abs(y - hy) for x, y in border_tiles) / len(
            border_tiles
        )
        return max(1, avg_dist)

    def territory_summary(self, tribes):
        for tribe in tribes:
            tiles = [self.grid[y][x] for x, y in tribe.territory]
            terrains = [t.terrain for t in tiles]
            rivers = sum(1 for t in tiles if t.has_river)
            log(
                f"  {tribe.name}: {len(tiles)} tiles | {terrains} | {rivers} river tiles"
            )
