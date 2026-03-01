# tribes/tribe.py

from agents.agent import Agent
import random
from config import MIN_LEADER_AGE
from tribes.governance import Governance
from utils import log


class Tribes:
    def __init__(self, name, culture="honor"):
        self.name = name
        self.culture = culture
        self.resources = 50
        self.agents = []
        self.land = 1
        self.territory = []
        self.dead_agents = []
        self.aggression_score = 0.0
        self.stability_score = 1.0
        self.home_tile = None
        self.food = 30
        self.wood = 10
        self.stone = 5
        self.gold = 10

        # governance
        self.leader = None
        gov_type = random.choice(["dictatorship", "council", "democracy"])
        self.government = Governance(gov_type)

    def add_agents(self, num_agents):
        for i in range(num_agents):
            self.agents.append(Agent())
        self.leader = random.choice(self.agents)

    def total_power(self):
        return sum(a.aggression + a.intelligence for a in self.agents if a.alive)

    def simulate_turn(self):
        actions = {"attack": 0, "cooperate": 0, "rebel": 0, "idle": 0}
        for agent in self.agents:
            if agent.alive:
                action = agent.decide_action(self)
                actions[action] += 1
        total = sum(actions.values())
        if total == 0:
            return actions
        attack_ratio = actions["attack"] / total
        rebel_ratio = actions["rebel"] / total
        cooperate_ratio = actions["cooperate"] / total

        self.aggression_score = round(attack_ratio, 2)
        self.stability_score = round(1.0 - rebel_ratio, 2)

        bonus = int(cooperate_ratio * 10)
        self.resources += bonus

        log(
            f"{self.name} | attack={actions['attack']} cooperate={actions['cooperate']} rebel={actions['rebel']} idle={actions['idle']} | aggression={self.aggression_score} stability={self.stability_score} | +{bonus} resource bonus"
        )

        # role effects
        role_counts = {"farmer": 0, "warrior": 0, "scholar": 0, "elder": 0}
        for a in self.agents:
            if a.alive and a.role:
                role_counts[a.role] = role_counts.get(a.role, 0) + 1
        farmer_bonus = role_counts["farmer"] * 2
        self.resources += farmer_bonus

        warrior_ratio = role_counts["warrior"] / max(1, sum(role_counts.values()))
        self.aggression_score = min(1.0, self.aggression_score + warrior_ratio * 0.1)

        scholar_ratio = role_counts["scholar"] / max(1, sum(role_counts.values()))
        self.stability_score = min(1.0, self.stability_score + scholar_ratio * 0.1)

        log(f"    roles: {role_counts} | +{farmer_bonus} farmer bonus")
        return actions

    def evolve_agents(self, mutation_rate):
        for agent in self.agents:
            agent.mutate_traits(mutation_rate)

    def apply_chaos(self, intensity):
        if random.random() < intensity:
            if self.agents:
                victim = random.choice(self.agents)
                victim.alive = False
                log(f"💀 Chaos killed {victim.name} in {self.name}")
        self.resources = max(0, self.resources - int(self.resources * intensity))

    def reproduce(self, mutation_rate, resource_cost=5):
        alive_agents = [a for a in self.agents if a.alive and 18 <= a.age <= 45]
        if len(alive_agents) < 2:
            return

        if not self.can_reproduce():
            return

        if self.gold < resource_cost:
            return

        parent1, parent2 = random.sample(alive_agents, 2)

        child = parent1.reproduce(parent2, mutation_rate)

        self.agents.append(child)
        self.gold -= resource_cost
        self.resources = self.gold

        log(f"{self.name} welcomed a new child: {child.name}")

    def update_government(self):
        self.government.update(self)

    def attempt_coup(self):
        self.government.attempt_coup(self)

    def assign_role(self, mutation_rate=0.05):
        for agent in self.agents:
            if not agent.alive:
                continue
            if agent.age >= 60:
                agent.assign_role(self)
                continue
            if agent.role is None or random.random() < 0.05:
                agent.assign_role(self)

    def cleanup_dead(self):
        dead = [a for a in self.agents if not a.alive]
        for a in dead:
            self.dead_agents.append(a)
            self.agents = [a for a in self.agents if a.alive]

    def consume_food(self):
        from config import FOOD_PER_AGENT, STARVATION_THRESHOLD

        alive = [a for a in self.agents if a.alive]
        consumption = len(alive) * FOOD_PER_AGENT
        self.food = max(0, self.food - consumption)

        if self.food <= STARVATION_THRESHOLD:
            candidates = sorted(
                [a for a in self.agents if a.alive], key=lambda a: a.strength
            )
            if candidates:
                victim = candidates[0]
                victim.alive = False
                log(f" {victim.name} starved in {self.name}!")

    def can_reproduce(self):
        from config import SURPLUS_REPRODUCTION

        return self.food > SURPLUS_REPRODUCTION
