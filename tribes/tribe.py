# tribes/tribe.py

from agents.agent import Agent
import random
from config import MIN_LEADER_AGE


class Tribes:
    def __init__(self, name, governance="democracy", culture="honor"):
        self.name = name
        self.governance = governance
        self.culture = culture
        self.resources = 50
        self.agents = []
        self.land = 1

        # governance
        self.leader = None
        self.government = random.choice(["dictatorship", "council", "democracy"])
        self.council = []

    def add_agents(self, num_agents):
        for i in range(num_agents):
            self.agents.append(Agent(f"{self.name}_agent{i + 1}"))
            self.leader = random.choice(self.agents)

    def total_power(self):
        return sum(a.aggression + a.intelligence for a in self.agents if a.alive)

    def simulate_turn(self):
        actions = {}
        for agent in self.agents:
            action = agent.decide_action(self)
            actions[agent.name] = action
        return actions

    def evolve_agents(self, mutation_rate):
        for agent in self.agents:
            agent.mutate_traits(mutation_rate)

    def apply_chaos(self, intensity):
        if random.random() < intensity:
            if self.agents:
                victim = random.choice(self.agents)
                victim.alive = False
                print(f"💀 Chaos killed {victim.name} in {self.name}")
        self.resource = max(0, self.resources - int(self.resources * intensity))

    def attempt_coup(self):
        alive_agents = [a for a in self.agents if a.alive]

        if not alive_agents or not self.leader or not self.leader.alive:
            return
        if self.government == "democracy":
            return

        if self.government == "dictatorship":
            for agent in alive_agents:
                if agent == self.leader:
                    continue

                if agent.ambition > 0.8:
                    success_chance = agent.strength / self.leader.strength

                    if random.random() < success_chance:
                        print(f"{agent.name} assassinated {self.leader.name}!")
                        self.leader.alive = False
                        self.leader = agent
                        print(f"{agent.name} is the new leader of {self.name}")

        if self.government == "council":
            for agent in alive_agents:
                if agent == self.leader:
                    continue
                if agent.strength > self.leader.strength * 1.2:
                    print(
                        f"{agent.name} forced leadership change in council of {self.name}"
                    )
                    self.update_government()
                    return

    def update_government(self):
        alive_agents = [a for a in self.agents if a.alive]
        eligible_leaders = [a for a in alive_agents if a.age >= MIN_LEADER_AGE]

        if not alive_agents:
            self.leader = None
            return

        if self.government == "dictatorship":
            # keep current leader unelss dead
            if self.leader and not self.leader.alive:
                # check for heir
                heirs = [a for a in alive_agents if self.leader in a.parents]

                if heirs:
                    self.leader = max(heirs, key=lambda a: a.age)
                    return

            if not self.leader or not self.leader.alive:
                if eligible_leaders:
                    self.leader = random.choice(eligible_leaders)

        elif self.government == "council":
            # top 3 become council
            sorted_agents = sorted(
                eligible_leaders, key=lambda a: a.strength, reverse=True
            )
            self.council = sorted_agents[:3]
            self.leader = self.council[0]

        elif self.government == "democracy":
            # new leader every cycle
            if eligible_leaders:
                self.leader = random.choice(eligible_leaders)

    def reproduce(self, mutation_rate, resource_cost=5):
        alive_agents = [a for a in self.agents if a.alive and 18 <= a.age <= 45]
        if len(alive_agents) < 2:
            return

        if self.resources < resource_cost:
            return

        parent1, parent2 = random.sample(alive_agents, 2)

        child = parent1.reproduce(parent2, mutation_rate)

        self.agents.append(child)
        self.resources -= resource_cost

        print(f"{self.name} welcomed a new child: {child.name}")
