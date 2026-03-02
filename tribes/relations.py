# tribes/relations.py

import random
from utils import log

STANCES = ["friendly", "neutral", "tense"]


class RelationManager:
    def __init__(self, tribes):
        self.relations = {}
        self.tense_duration = {}
        self.relation_scores = {}

        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                key = self._key(a, b)
                self.relations[key] = "neutral"
                self.tense_duration[key] = 0
                self.relation_scores[key] = 0.0

    def _key(self, a, b):
        return tuple(sorted([a.name, b.name]))

    def get_stance(self, a, b):
        return self.relations.get(self._key(a, b), "neutral")

    def get_tense_duration(self, a, b):
        return self.tense_duration.get(self._key(a, b), 0)

    def record_event(self, a, b, event_type):
        """
        Call this from anywhere an interaction occurs.
        event_type: 'raid', 'trade', 'war', 'peace', 'contested_river'
        """
        key = self._key(a, b)
        if key not in self.relation_scores:
            self.relation_scores[key] = 0.0

        deltas = {
            "raid": -0.4,
            "trade": +0.3,
            "war": -1.0,
            "peace": 0.0,
            "contested_river": -0.2,
        }

        delta = deltas.get(event_type, 0.0)
        self.relation_scores[key] = max(
            -3.0, min(3.0, self.relation_scores[key] + delta)
        )
        self._update_stance_from_score(key)

    def _update_stance_from_score(self, key):
        score = self.relation_scores[key]
        if score >= 1.0:
            new_stance = "friendly"
        elif score <= -1.0:
            new_stance = "tense"
        else:
            new_stance = "neutral"

        old_stance = self.relations.get(key, "neutral")
        if new_stance != old_stance:
            log(f"🤝 {key[0]} and {key[1]}: {old_stance} → {new_stance}")
        self.relations[key] = new_stance

        # track tense duration
        if new_stance == "tense":
            self.tense_duration[key] = self.tense_duration.get(key, 0) + 1
        else:
            self.tense_duration[key] = 0

    def update(self, tribes, world=None):
        # decay scores slowly toward neutral
        for key in self.relation_scores:
            score = self.relation_scores[key]
            if score > 0:
                self.relation_scores[key] = max(0.0, score - 0.05)
            elif score < 0:
                self.relation_scores[key] = min(0.0, score + 0.05)
            self._update_stance_from_score(key)

        # contested rivers cause tension between influencing tribes
        if world:
            contested = world.get_contested_rivers()
            tribe_map = {t.name: t for t in tribes}
            for tile in contested:
                influencers = tile.influenced_by
                for i, name_a in enumerate(influencers):
                    for name_b in influencers[i + 1 :]:
                        a = tribe_map.get(name_a)
                        b = tribe_map.get(name_b)
                        if a and b:
                            self.record_event(a, b, "contested_river")

    def trade_and_raid(self, tribes):
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                stance = self.get_stance(a, b)

                if stance == "friendly":
                    amount = random.randint(3, 8)
                    if a.resources >= amount and b.resources >= amount:
                        a.resources += amount
                        b.resources -= amount
                        log(f"💰 {a.name} traded {amount} resources with {b.name}")
                        self.record_event(a, b, "trade")

                elif stance == "tense":
                    raider, target = random.choice([(a, b), (b, a)])
                    amount = random.randint(2, 6)
                    if target.resources >= amount:
                        target.resources -= amount
                        raider.resources += amount
                        log(
                            f"⚔️  {raider.name} raided {amount} resources from {target.name}"
                        )
                        self.record_event(raider, target, "raid")

    def summary(self, tribes):
        for i, a in enumerate(tribes):
            for b in tribes[i + 1 :]:
                stance = self.get_stance(a, b)
                log(f"    {a.name} ↔ {b.name}: {stance}")
