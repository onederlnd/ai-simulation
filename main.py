# main.py

from config import (
    NUM_TRIBES,
    INITIAL_AGENTS_PER_TRIBE,
    MAX_TURNS,
    ENABLE_CHAOS,
    CHAOS_FREQUENCY,
    CHAOS_INTENSITY,
    RESOURCE_PRODUCTION,
    RESOURCE_VARIANCE,
    MUTATION_RATE,
)
from tribes.tribe import Tribes
from world.land import produce_resources
import random

# --- initialize tribes
tribes = []
for i in range(NUM_TRIBES):
    tribe_name = f"Tribe_{i + 1}"
    tribe = Tribes(name=tribe_name)
    tribe.add_agents(INITIAL_AGENTS_PER_TRIBE)
    tribes.append(tribe)

# --- simulate loop
for turn in range(1, MAX_TURNS + 1):
    print(f"\n--- Turn {turn} ---")

    for tribe in tribes:
        for agent in tribe.agents:
            agent.age_one_year()

    for tribe in tribes:
        produce_resources(tribe, RESOURCE_PRODUCTION, RESOURCE_VARIANCE)
        actions = tribe.simulate_turn()
        print(f"{tribe.name} actions: {actions}")
        tribe.evolve_agents(MUTATION_RATE)

    # --- allows reproducton
    for tribe in tribes:
        tribe.reproduce(MUTATION_RATE)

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

print("\nSimulation complete!\n")

for tribe in tribes:
    print(
        f"{tribe.name}:\n"
        f"    {len([a for a in tribe.agents if a.alive])} agents alive\n"
        f"    resources={tribe.resources}\n"
        f"    government={tribe.government}\n"
        f"    leader={tribe.leader.name} ({tribe.leader.age} years old)\n"
    )
