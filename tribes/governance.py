import random
from config import MIN_LEADER_AGE
from utils import log


class Governance:
    def __init__(self, government_type):
        self.type = government_type
        self.council = []

    def update(self, tribe):
        if self.type == "dictatorshp":
            self._dictatorship_update(tribe)
        elif self.type == "council":
            self._council_update(tribe)
        elif self.type == "democracy":
            self._democracy_update(tribe)

    def _eligible_leaders(self, tribe):
        return [a for a in tribe.agents if a.alive and a.age >= MIN_LEADER_AGE]

    def _dictatorship_update(self, tribe):
        eligible = self._eligible_leaders(tribe)
        if tribe.leader and tribe.leader.alive:
            return
        if eligible:
            tribe.leader = random.choice(eligible)

    def _council_update(self, tribe):
        eligible = self._eligible_leaders(tribe)
        if not eligible:
            tribe.leader = None
            return
        sorted_agents = sorted(eligible, key=lambda a: a.strength, reverse=True)
        self.council = sorted_agents[:3]
        tribe.leader = self.council[0]

    def _democracy_update(self, tribe):
        eligible = self._eligible_leaders(tribe)
        if eligible:
            tribe.leader = random.choice(eligible)

    def attempt_coup(self, tribe):
        if self.type == "democracy":
            return
        if not tribe.leader or not tribe.leader.alive:
            return
        alive_agents = [a for a in tribe.agents if a.alive]
        for agent in alive_agents:
            if agent == tribe.leader:
                continue
            instability_bonus = 1.0 - getattr(tribe, "stability_score", 1.0)
            if agent.ambition > (0.8 - instability_bonus * 0.3):
                success = agent.strength / tribe.leader.strength
                if random.random() < success:
                    log(f"{agent.name} assassinated {tribe.leader.name}!")
                    tribe.leader.alive = False
                    tribe.leader = agent
                    log(f"{agent.name} is new leader of {tribe.name}")
                    return

    def __str__(self):
        return self.type
