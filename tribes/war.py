# tribes/war.py

import random
from utils import log

WAR_TENSE_THRESHOLD = 5
CASUALTY_RESOURCE_LOOT = 0.2


class WarManager:
    def __init__(self):
        self.active_wars = {}

    def _key(self, a, b):
        return tuple(sorted([a.name, b.name]))

    def at_war(self, a, b):
        return self._key(a, b) in self.active_wars

    def declare_war(self, a, b):
        key = self._key(a, b)
        if key not in self.active_wars:
            self.active_wars[key] = 0
            log(f"⚔️  WAR DECLARED: {a.name} vs {b.name}!")

    def update(self, tribes, relations, world):
        self._check_for_new_wars(tribes, relations, world)
        self._resolve_active_wars(tribes, relations, world)
        self._check_for_peace(tribes, relations)

    def _check_for_new_wars(self, tribes, relations, world):
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                if self.at_war(a, b):
                    continue

                # border required
                if not world.shares_border(a, b):
                    continue

                # auto trigger
                if relations.get_tense_duration(a, b) >= WAR_TENSE_THRESHOLD:
                    self.declare_war(a, b)
                    relations.record_event(a, b, "war")
                    continue

                # leader-driven
                for attacker, defender in [(a, b), (b, a)]:
                    if not attacker.leader or not attacker.leader.alive:
                        continue
                    if not world.shares_border(attacker, defender):
                        continue
                    warrior_count = len(
                        [x for x in attacker.agents if x.alive and x.role == "warrior"]
                    )
                    warrior_ratio = warrior_count / max(
                        1, len([x for x in attacker.agents if x.alive])
                    )
                    if (
                        attacker.leader.ambition > 0.85
                        and warrior_ratio > 0.3
                        and random.random() < 0.15
                    ):
                        self.declare_war(attacker, defender)
                        log(
                            f"👑 {attacker.leader.name} led {attacker.name} to declare war on {defender.name}!"
                        )
                        break

    def _combat_power(self, tribe):
        warriors = [a for a in tribe.agents if a.alive and a.role == "warrior"]
        civilians = [a for a in tribe.agents if a.alive and a.role != "warrior"]
        power = sum(a.strength * 1.5 + a.aggression for a in warriors)
        power += sum(a.strength * 0.5 for a in civilians)
        power += tribe.aggression_score * 10
        power += random.uniform(-3, 3)
        return max(0.1, power)

    def _take_casualties(self, tribe, count):
        casualties = []
        warriors = [a for a in tribe.agents if a.alive and a.role == "warrior"]
        civilians = [a for a in tribe.agents if a.alive and a.role != "warrior"]

        for _ in range(count):
            if warriors:
                victim = random.choice(warriors)
                warriors.remove(victim)
            elif civilians:
                victim = random.choice(civilians)
                civilians.remove(victim)
            else:
                break
            victim.alive = False
            casualties.append(victim)
            log(f"💀 {victim.name} ({tribe.name} died in battle!")
        return casualties

    def _capture_agents(self, loser, winner, count):
        candidates = [a for a in loser.agents if a.alive and not a.enslaved]
        captured = random.sample(candidates, min(count, len(candidates)))
        for agent in captured:
            loser.agents.remove(agent)
            agent.enslaved = True
            agent.role = "slave"
            winner.agents.append(agent)
            log(f"   {agent.name} was captured and enslaved by {winner.name}!")

    def _transfer_territory(self, loser, winner, world):
        if not loser.territory:
            return

        candidates = []
        for x, y in loser.territory:
            for tile in world.get_adjacent(x, y):
                if tile.owner == winner.name:
                    candidates.append((x, y))
                    break

        if not candidates:
            candidates = loser.territory[:]

        tx, ty = random.choice(candidates)
        loser.territory.remove((tx, ty))
        winner.territory.append((tx, ty))
        world.grid[ty][tx].owner = winner.name
        loser.land = max(0, loser.land - 1)
        winner.land += 1
        log(f"    {winner.name} seized tile ({tx}, {ty}) from {loser.name}!")

    def _resolve_active_wars(self, tribes, relations, world):
        from config import (
            MOUNTAIN_DEFENSE_BONUS,
            RIVER_ATTACK_PENALTY,
            SUPPLY_DRAIN_PER_TURN,
        )

        tribe_map = {t.name: t for t in tribes}
        ended = []

        for key, turns in list(self.active_wars.items()):
            self.active_wars[key] += 1
            name_a, name_b = key
            a = tribe_map.get(name_a)
            b = tribe_map.get(name_b)
            if not a or not b:
                ended.append(key)
                continue

            power_a = self._combat_power(a)
            power_b = self._combat_power(b)

            # find contested border tile
            border_tiles_a = [
                (x, y)
                for x, y in a.territory
                if any((n.x, n.y) in set(b.territory) for n in world.get_adjacent(x, y))
            ]
            border_tiles_b = [
                (x, y)
                for x, y in b.territory
                if any((n.x, n.y) in set(a.territory) for n in world.get_adjacent(x, y))
            ]

            # terrain defense bonus for defender
            if border_tiles_b:
                bx, by = random.choice(border_tiles_b)
                defending_tile = world.grid[by][bx]
                if defending_tile.terrain == "mountains":
                    power_b *= 1 + MOUNTAIN_DEFENSE_BONUS
                if defending_tile.has_river:
                    power_a *= 1 - RIVER_ATTACK_PENALTY

            if border_tiles_a:
                ax, ay = random.choice(border_tiles_a)
                attacking_tile = world.grid[ay][ax]
                if attacking_tile.terrain == "mountains":
                    power_a *= 1 + MOUNTAIN_DEFENSE_BONUS
                if attacking_tile.has_river:
                    power_b *= 1 - RIVER_ATTACK_PENALTY

            # supply drain
            dist_a = world.get_front_distance(a, b)
            dist_b = world.get_front_distance(b, a)
            a.resources = max(0, a.resources - int(SUPPLY_DRAIN_PER_TURN * dist_a))
            b.resources = max(0, b.resources - int(SUPPLY_DRAIN_PER_TURN * dist_b))

            total = power_a + power_b
            if random.random() < power_a / total:
                winner, loser = a, b
            else:
                winner, loser = b, a

            log(f"⚔️  {winner.name} wins this battle against {loser.name}!")

            self._take_casualties(loser, random.randint(1, 2))
            self._take_casualties(winner, random.randint(0, 1))

            if loser.territory:
                self._transfer_territory(loser, winner, world)

            loot = int(loser.resources * CASUALTY_RESOURCE_LOOT)
            loser.resources = max(0, loser.resources - loot)
            winner.resources += loot
            if loot:
                log(f"💰 {winner.name} looted {loot} resources from {loser.name}!")

            if random.random() < 0.3:
                self._capture_agents(loser, winner, 1)

            alive = len([ag for ag in loser.agents if ag.alive])
            if alive < 3 or not loser.territory:
                log(f"🏳️  {loser.name} has been conquered by {winner.name}!")
                ended.append(key)
                relations.relations[relations._key(a, b)] = "tense"

        for key in ended:
            self.active_wars.pop(key, None)

    def _check_for_peace(self, tribes, relations):
        tribe_map = {t.name: t for t in tribes}
        ended = []

        for key, turns in list(self.active_wars.items()):
            name_a, name_b = key
            a = tribe_map.get(name_a)
            b = tribe_map.get(name_b)

            if not a or not b:
                continue

            alive_a = len([ag for ag in a.agents if ag.alive])
            alive_b = len([ag for ag in b.agents if ag.alive])
            weaker = a if alive_a < alive_b else b
            stronger = b if weaker == a else a

            if (
                weaker.resources < 15
                or len([ag for ag in weaker.agents if ag.alive]) < 5
            ):
                if random.random() < 0.4:
                    log(f"    {weaker.name} sued for peace with {stronger.name}!")
                    ended.append(key)
                    relations.relations[relations._key(a, b)] = "neutral"
                    continue

            for tribe in tribes:
                if tribe.name in [name_a, name_b]:
                    continue
                if tribe.government.type == "democracy" and random.random() < 0.1:
                    log(
                        f"    {tribe.name} brokered peace deal between {a.name} and {b.name}!"
                    )
                    ended.append(key)
                    relations.relations[relations._key(a, b)] = "neutral"
                    break
        for key in ended:
            self.active_wars.pop(key, None)

    def war_summary(self):
        if not self.active_wars:
            log("    No active wars")
            return
        for (name_a, name_b), turns in self.active_wars.items():
            log(f"    {name_a} vs {name_b} - turn {turns}")
