# main.py

from config import (
    NUM_TRIBES,
    INITIAL_AGENTS_PER_TRIBE,
    MAX_TURNS,
    ENABLE_CHAOS,
    CHAOS_FREQUENCY,
    CHAOS_INTENSITY,
    MUTATION_RATE,
)
from tribes.tribe import Tribes
from tribes.relations import RelationManager
from tribes.war import WarManager
from world.land import WorldMap
from world.resources import produce_resources, regenerate_tiles
import random
from utils import log

# --- initialize tribes
tribes = []
world = WorldMap()

for i in range(NUM_TRIBES):
    tribe_name = f"Tribe_{i + 1}"
    tribe = Tribes(name=tribe_name)
    tribe.add_agents(INITIAL_AGENTS_PER_TRIBE)
    tribes.append(tribe)

world.assign_starting_tiles(tribes)
relations = RelationManager(tribes)
war = WarManager()

# --- simulate loop
for turn in range(1, MAX_TURNS + 1):
    log(f"\n--- Turn {turn} ---")

    for tribe in tribes:
        for agent in tribe.agents:
            agent.age_one_year()

    for tribe in tribes:
        produce_resources(tribe, world)
        actions = tribe.simulate_turn()
        log(f"{tribe.name} actions: {actions}")
        tribe.evolve_agents(MUTATION_RATE)

    # --- allows reproducton
    for tribe in tribes:
        tribe.reproduce(MUTATION_RATE)

    # --- cleanup dead
    for tribe in tribes:
        tribe.cleanup_dead()

    for tribe in tribes:
        tribe.consume_food()

    # regenerate tiles
    regenerate_tiles(world)

    # --- role selection
    for tribe in tribes:
        tribe.assign_role()

    # --- world tiles
    for tribe in tribes:
        world.expand_tribe(tribe)

    # --- simple chaos example
    if ENABLE_CHAOS and turn % CHAOS_FREQUENCY == 0:
        victim_tribe = random.choice(tribes)
        victim_tribe.apply_chaos(CHAOS_INTENSITY)

    # --- government
    for tribe in tribes:
        tribe.update_government()

    # --- conflict: coup
    for tribe in tribes:
        tribe.attempt_coup()

    # --- relations
    relations.update(tribes)
    relations.trade_and_raid(tribes)
    war.update(tribes, relations, world)

log("\nSimulation complete!\n")

for tribe in tribes:
    log(
        f"\n{tribe.name}:\n"
        f"    {len([a for a in tribe.agents if a.alive])} agents alive\n"
        f"    resources={tribe.resources}\n"
        f"    government={tribe.government}\n"
        f"    leader={tribe.leader.name} ({tribe.leader.age} years old)\n"
    )
log("Final Relations:")
relations.summary(tribes)
log("\nTerritory:")
world.territory_summary(tribes)
print("\nActive Wars:")
war.war_summary()
