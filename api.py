# api.py

from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import asyncio
import random
from pydantic import BaseModel

import config
from tribes.tribe import Tribes
from tribes.relations import RelationManager
from tribes.war import WarManager
from world.land import WorldMap
from world.resources import produce_resources, regenerate_tiles
from utils import log, logger
import logging

# --- websocket clients
connected_clients = []

# --- simulation state
tribes = []
world = None
relations = None
turn = 0
war = None


def init_simulation():
    global tribes, world, relations, turn, war
    tribes = []
    world = WorldMap()
    turn = 0

    for i in range(config.NUM_TRIBES):
        tribe = Tribes(name=f"Tribe_{i + 1}")
        tribe.add_agents(config.INITIAL_AGENTS_PER_TRIBE)
        tribes.append(tribe)

    world.assign_starting_tiles(tribes)
    relations = RelationManager(tribes)
    war = WarManager()


def get_state():
    return {
        "turn": turn,
        "tribes": [
            {
                "name": t.name,
                "culture": t.culture,
                "resources": t.resources,
                "food": getattr(t, "food", 0),
                "wood": getattr(t, "wood", 0),
                "stone": getattr(t, "stone", 0),
                "gold": getattr(t, "gold", 0),
                "land": t.land,
                "government": t.government.type,
                "leader": t.leader.name if t.leader and t.leader.alive else "None",
                "aggression_score": t.aggression_score,
                "stability_score": t.stability_score,
                "population": len([a for a in t.agents if a.alive]),
                "agents": [
                    {
                        "name": a.name,
                        "age": a.age,
                        "role": a.role,
                        "alive": a.alive,
                        "aggression": round(a.aggression, 2),
                        "intelligence": round(a.intelligence, 2),
                        "strength": round(a.strength, 2),
                        "ambition": round(a.ambition, 2),
                    }
                    for a in t.agents
                    if a.alive
                ],
                "territory": [
                    {
                        "x": x,
                        "y": y,
                        "terrain": world.grid[y][x].terrain,
                        "resource_richness": world.grid[y][x].resource_richness,
                    }
                    for x, y in t.territory
                ],
            }
            for t in tribes
        ],
        "world": {
            "width": world.width,
            "height": world.height,
            "tiles": [
                {
                    "x": tile.x,
                    "y": tile.y,
                    "terrain": tile.terrain,
                    "owner": tile.owner,
                    "resources_richness": tile.resource_richness,
                    "strategic_value": tile.strategic_value,
                    "has_river": tile.has_river,
                    "contested": getattr(tile, "contested", False),
                    "influenced_by": getattr(tile, "influenced_by", []),
                }
                for row in world.grid
                for tile in row
            ],
        },
        "relations": {
            f"{a.name}|{b.name}": relations.get_stance(a, b)
            for i, a in enumerate(tribes)
            for b in tribes[i + 1 :]
        },
        "wars": [
            {"tribes": list(key), "turns": turns}
            for key, turns in (war.active_wars.items() if war else [])
        ],
    }


async def broadcast(message: str):
    for client in connected_clients:
        try:
            await client.send_text(message)
        except Exception:
            pass


class WebSocketLogHandler(logging.Handler):
    def __init__(self, loop):
        super().__init__()
        self.loop = loop

    def emit(self, record):
        message = self.format(record)
        asyncio.run_coroutine_threadsafe(broadcast(message), self.loop)


def run_turn():
    global turn
    turn += 1

    for tribe in tribes:
        for agent in tribe.agents:
            agent.age_one_year()

    for tribe in tribes:
        produce_resources(tribe, world)
        tribe.simulate_turn()
        tribe.evolve_agents(config.MUTATION_RATE)

    for tribe in tribes:
        tribe.reproduce(config.MUTATION_RATE)

    for tribe in tribes:
        tribe.cleanup_dead()

    for tribe in tribes:
        tribe.consume_food()

    regenerate_tiles(world)

    for tribe in tribes:
        tribe.assign_role()

    for tribe in tribes:
        world.expand_tribe(tribe)

    world.update_river_influence(tribes)

    if config.ENABLE_CHAOS and turn % config.CHAOS_FREQUENCY == 0:
        victim_tribe = random.choice(tribes)
        victim_tribe.apply_chaos(config.CHAOS_INTENSITY)

    for tribe in tribes:
        tribe.update_government()

    for tribe in tribes:
        tribe.attempt_coup()

    relations.update(tribes)
    relations.trade_and_raid(tribes)
    war.update(tribes, relations, world)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_simulation()
    loop = asyncio.get_event_loop()
    ws_handler = WebSocketLogHandler(loop)
    ws_handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(ws_handler)
    yield


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="frontend"), name="static")


class SimSettings(BaseModel):
    num_tribes: int = 3
    world_width: int = 10
    world_height: int = 10
    mutation_rate: float = 0.05
    chaos_intensity: float = 0.5
    chaos_enabled: bool = False
    initial_agents: int = 5


@app.post("/settings")
async def apply_settings(settings: SimSettings):
    import config

    print(
        f"DEBUG received: width={settings.world_width} height={settings.world_height} tribes={settings.num_tribes}"
    )

    config.NUM_TRIBES = max(2, min(8, settings.num_tribes))
    config.WORLD_WIDTH = max(5, min(100, settings.world_width))
    config.WORLD_HEIGHT = max(5, min(75, settings.world_height))
    config.MUTATION_RATE = max(0.0, min(1.0, settings.mutation_rate))
    config.CHAOS_INTENSITY = max(0.0, min(1.0, settings.chaos_intensity))
    config.ENABLE_CHAOS = settings.chaos_enabled
    config.INITIAL_AGENTS_PER_TRIBE = max(3, min(20, settings.initial_agents))
    init_simulation()
    return get_state()


@app.get("/settings")
async def get_settings():
    import config

    return {
        "num_tribes": config.NUM_TRIBES,
        "world_width": config.WORLD_WIDTH,
        "world_height": config.WORLD_HEIGHT,
        "mutation_rate": config.MUTATION_RATE,
        "chaos_intensity": config.CHAOS_INTENSITY,
        "chaos_enabled": config.ENABLE_CHAOS,
        "initial_agents": config.INITIAL_AGENTS_PER_TRIBE,
    }


@app.get("/")
async def root():
    return FileResponse("frontend/index.html")


@app.get("/state")
async def state():
    return get_state()


@app.post("/turn")
async def advance_turn():
    run_turn()
    return get_state()


@app.post("/reset")
async def reset():
    init_simulation()
    return get_state()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        connected_clients.remove(websocket)
