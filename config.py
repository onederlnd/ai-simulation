# config.py

# --- simulation settings
NUM_TRIBES = 3
INITIAL_AGENTS_PER_TRIBE = 5
MAX_TURNS = 20

# --- resources & land
INITIAL_RESOURCES = 50
RESOURCE_PRODUCTION = 10
RESOURCE_VARIANCE = 10

# --- agent evolution
MUTATION_RATE = 0.05
GOVERNANCE_CHANGE_RATE = 0.01

# --- chaos settings
ENABLE_CHAOS = False
CHAOS_FREQUENCY = 5  # number of rounds betwee chaos
CHAOS_INTENSITY = 0.5  # 0-1 scale

# --- leadership
MIN_LEADER_AGE = 25
# --- logging
LOG_FILE = "logs/simulation.log"
