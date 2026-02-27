import random

STARTS = [
    "Ar",
    "Bel",
    "Cor",
    "Da",
    "El",
    "Fa",
    "Gal",
    "Hel",
    "Is",
    "Jar",
    "Kel",
    "Lor",
    "Mor",
    "Nor",
    "Or",
    "Per",
    "Quin",
    "Ral",
    "Sar",
    "Tor",
]

MIDDLES = ["a", "e", "i", "o", "u", "ae", "ia", "ai"]

ENDS = ["n", "r", "s", "th", "l", "m", "ric", "dor", "wyn", "den", "var"]

LAST_STARTS = ["Val", "Drak", "Sol", "Ar", "Vire", "Mor", "Thorn", "Kade", "Lun", "Zor"]
LAST_ENDS = ["en", "ar", "is", "on", "or", "us", "eth", "an"]


def generate_first_name():
    return random.choice(STARTS) + random.choice(MIDDLES) + random.choice(ENDS)


def generate_last_name():
    return random.choice(LAST_STARTS) + random.choice(LAST_ENDS)


def generate_full_name():
    return f"{generate_first_name()} {generate_last_name()}"
