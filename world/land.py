# world/land.py

import random


def produce_resources(tribe, base, variance):
    gain = base + random.randint(-variance, variance)
    tribe.resources += max(0, gain)
