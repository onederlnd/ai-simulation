# agents/agent.py

import random
from agents.names import generate_first_name, generate_last_name


class Agent:
    def __init__(self, name=None):
        self.first_name = generate_first_name()
        self.family_name = generate_last_name()

        if name:
            self.name = name
        else:
            self.name = f"{self.first_name} {self.family_name}"

        # core traits
        self.aggression = random.random()
        self.loyalty = random.random()
        self.intelligence = random.random()
        self.ambition = random.random()
        self.empathy = random.random()
        self.strength = random.random()
        self.cooperation = random.random()
        self.risk_taking = random.random()
        self.alive = True
        self.age = random.randint(16, 40)
        self.children_count = 0
        self.parents = []
        self.role = None
        self.enslaved = False

    def decide_action(self, tribe):
        roll = random.random()
        if roll < self.aggression:
            return "attack"
        elif roll < self.aggression + self.cooperation:
            return "cooperate"
        elif roll < self.aggression + self.cooperation + self.ambition:
            return "rebel"
        else:
            return "idle"

    def mutate_traits(self, mutation_rate):
        for attr in [
            "aggression",
            "loyalty",
            "intelligence",
            "ambition",
            "empathy",
            "cooperation",
            "risk_taking",
        ]:
            if random.random() < mutation_rate:
                setattr(
                    self,
                    attr,
                    min(max(getattr(self, attr) + random.uniform(-0.1, 0.1), 0), 1),
                )

    def reproduce(self, partner, mutation_rate):
        child = Agent()

        child.family_name = random.choice([self.family_name, partner.family_name])
        child.first_name = generate_first_name()
        child.name = f"{child.first_name} {child.family_name}"

        child.parents = [self, partner]
        self.children_count += 1
        partner.children_count += 1

        for trait in [
            "aggression",
            "loyalty",
            "intelligence",
            "ambition",
            "empathy",
            "cooperation",
            "risk_taking",
        ]:
            inherited = random.choice([getattr(self, trait), getattr(partner, trait)])

            # mutation
            if random.random() < mutation_rate:
                inherited += random.uniform(-0.1, 0.1)

            setattr(child, trait, min(max(inherited, 0), 1))
        return child

    def age_one_year(self):
        if not self.alive:
            return

        self.age += 1

        if self.age > 60:
            death_chance = (self.age - 60) * 0.02
            if random.random() < death_chance:
                self.alive = False
        if self.age >= 100:
            self.alive = False

    def assign_role(self, tribe):
        if self.age >= 60:
            self.role = "elder"
            return

        role_counts = {"farmer": 0, "warrior": 0, "scholar": 0}
        for a in tribe.agents:
            if a.alive and a.role in role_counts:
                role_counts[a.role] += 1

        alive_count = len([a for a in tribe.agents if a.alive])
        target = max(1, alive_count // 4)

        needed = [r for r, count in role_counts.items() if count < target]

        if needed:
            scores = {}

            for r in needed:
                if r == "farmer":
                    scores[r] = self.cooperation
                elif r == "warrior":
                    scores[r] = (self.strength + self.aggression) / 2
                elif r == "scholar":
                    scores[r] = self.intelligence
            self.role = max(scores, key=scores.get)
        else:
            scores = {
                "farmer": self.cooperation,
                "warrior": (self.strength + self.aggression) / 2,
                "scholar": self.intelligence,
            }
            self.role = max(scores, key=scores.get)
