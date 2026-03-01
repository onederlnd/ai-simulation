# tribes/relations.py

import random
from utils import log

STANCE = ["friendly", "neutral", "tense"]


class RelationManager:
    def __init__(self, tribes):
        self.relations = {}
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                key = self._key(a, b)
                self.relations[key] = "neutral"
        self.tense_duration = {}
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                key = self._key(a, b)
                self.tense_duration[key] = 0

    def _key(self, a, b):
        return tuple(sorted([a.name, b.name]))

    def get_stance(self, a, b):
        return self.relations.get(self._key(a, b), "neutral")

    def update(self, tribes):
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                key = self._key(a, b)
                current = self.relations[key]
                new_stance = self._calculate_stance(a, b, current)
                if new_stance != current:
                    log(f"{a.name} and {b.name}: {current} -> {new_stance}")
                self.relations[key] = new_stance

        if new_stance == "tense":
            self.tense_duration[key] = self.tense_duration.get(key, 0) + 1
        else:
            self.tense_duration[key] = 0

    def get_tense_duration(self, a, b):
        return self.tense_duration.get(self._key(a, b), 0)

    def _calculate_stance(self, a, b, current):
        score = 0

        if a.resources < 20 or b.resources < 20:
            score -= 1

        a_pop = len([x for x in a.agents if x.alive])
        b_pop = len([x for x in b.agents if x.alive])
        if abs(a_pop - b_pop) > 5:
            score -= 1

        if a.government.type == b.government.type:
            score += 1

        if a.aggression_score > 0.5 or b.aggression_score > 0.5:
            score -= 1

        if current == "friendly":
            score += 1
        elif current == "tense":
            score -= 1

        score += random.choice([-1, 0, 0, 1])
        if current == "neutral":
            if score >= 1:
                return "friendly"
            elif score <= -1:
                return "tense"
            else:
                return current
        else:
            if score >= 2:
                return "friendly"
            elif score <= -2:
                return "tense"
            else:
                return current

    def summary(self, tribes):
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                stance = self.get_stance(a, b)
                log(f"    {a.name} <-> {b.name}: {stance}")

    def trade_and_raid(self, tribes):
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                stance = self.get_stance(a, b)

                if stance == "friendly":
                    amount = random.randint(3, 8)
                    if a.resources >= amount and b.resources >= amount:
                        a.resources += amount
                        b.resources -= amount
                        log(f" {a.name} traded {amount} resources with {b.name}")

                elif stance == "tense":
                    raider, target = random.choice([(a, b), (b, a)])
                    amount = random.randint(2, 6)
                    if target.resources >= amount:
                        target.resources -= amount
                        raider.resources += amount
                        log(
                            f"    {raider.name} raided {amount} resources from {target.name}"
                        )
