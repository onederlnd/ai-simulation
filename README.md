# ⚔ AI Civilization Simulation

A living, emergent civilization simulator where tribes evolve, agents form lineages, governance rises and falls, and societies generate their own history autonomously.

Think: **RimWorld + Civilization + emergent AI sandbox.**

---

## Overview

This simulation runs a world of autonomous agents organized into tribes. Behavior emerges from trait interactions rather than scripted rules. Tribes expand territory, wage war, trade resources, form political systems, and generate historical events — all without manual intervention.

---

## Features

### Agents
- Autonomous actors with traits: `strength`, `intelligence`, `ambition`, `aggression`, `empathy`, `cooperation`, `risk_taking`, `loyalty`
- Full lifecycle: aging, reproduction, mutation, death
- Genealogy tracking via parent references
- Roles: `farmer`, `warrior`, `scholar`, `elder`, `slave`
- Generated names with family lineages

### Tribes
- Manage agents, resources, territory, and governance
- Multi-resource economy: `food`, `wood`, `stone`, `gold`
- Starvation mechanics — food shortages kill agents
- Reproduction tied to food surplus
- Dead agent cleanup with genealogy preservation

### Governance
- Three government types: `dictatorship`, `council`, `democracy`
- Dynamic leadership selection and succession
- Coup mechanics driven by agent ambition and tribe instability
- Democratic peace intervention in active wars

### World
- Procedurally generated terrain using Perlin noise
- Terrain types: `plains`, `forest`, `mountains`, `river`
- Rivers generated from mountain sources flowing downhill
- Territory ownership and expansion
- Resource production per terrain type
- Tile richness depletion and regeneration

### Relations & Diplomacy
- Tribe stances: `neutral`, `friendly`, `tense`
- Stance shifts based on resources, population, governance affinity, and aggression
- Stance inertia — established relations resist change
- Trade between friendly tribes
- Raiding between tense tribes

### War
- Wars trigger automatically after sustained tension or via ambitious leaders
- Border required to declare war
- Multi-turn combat with terrain modifiers
- Mountain defense bonus, river attack penalty
- Supply drain over distance
- Casualties (warriors first, then civilians)
- Territory transfer tile by tile
- Resource looting
- Agent capture and enslavement
- Peace via exhaustion or democratic intervention

### Resources
- Four resource types produced by terrain each turn
- Terrain-specific yields: plains → food, forest → wood, mountains → stone, river → food + gold
- Tile richness depletes with use and regenerates slowly

---

## Project Structure

```
ai-simulation/
├── agents/
│   ├── agent.py          # Agent behavior, traits, lifecycle, reproduction
│   └── names.py          # Name generation
├── tribes/
│   ├── tribe.py          # Tribe state, population, roles, resources
│   ├── governance.py     # Political systems and leadership logic
│   ├── relations.py      # Inter-tribe stances, trade, raiding
│   └── war.py            # War declaration, combat, peace
├── world/
│   ├── land.py           # World map, terrain generation, rivers, territory
│   └── resources.py      # Resource production per terrain type
├── frontend/
│   └── index.html        # React + Canvas web interface
├── logs/
│   └── simulation.log    # Persistent simulation event log
├── api.py                # FastAPI backend, WebSocket, simulation loop
├── config.py             # All simulation constants and tuning values
├── utils.py              # Shared logging utility
├── main.py               # CLI simulation loop (no web UI)
└── requirements.txt      # Python dependencies
```

---

## Installation

### Prerequisites
- Python 3.10+
- pip

### Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd ai-simulation

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Dependencies

```
fastapi
uvicorn[standard]
websockets
noise
```

---

## Running the Simulation

### Web Interface (recommended)

```bash
uvicorn api:app --reload
```

Then open `http://localhost:8000` in your browser.

### CLI Only

```bash
python main.py
```

---

## Web Interface

The web interface provides a real-time visual view of the simulation.

### Controls
| Control | Action |
|---------|--------|
| ▶ Next Turn | Advance one turn manually |
| ⏩ Auto | Run turns automatically |
| ⏸ Pause | Stop auto run |
| ↺ Reset | Reset simulation with current settings |
| ⚙ Settings | Open settings modal |
| 🐢 🚶 🏃 ⚡ | Speed control (2000ms → 80ms per turn) |

### Map
- **Click and drag** to pan
- **+ / −** buttons to zoom in and out
- **⌂** to reset the view
- Minimap in bottom-right corner

### Panels
- **World Map** — canvas-rendered terrain and territory with war pulse animation
- **Relations** — live stance between every tribe pair
- **Tribes** — resource bars, stats, and agent roster (click to expand)
- **Event Log** — live WebSocket feed of simulation events (click header to collapse)
- **Legend** — terrain and tribe color reference

---

## Configuration

All simulation behavior is tunable via `config.py` without code changes.

```python
# Simulation
NUM_TRIBES = 3
INITIAL_AGENTS_PER_TRIBE = 5
MAX_TURNS = 20

# Resources
INITIAL_RESOURCES = 50
EXPANSION_COST = 15
MIN_POP_TO_EXPAND = 5

# Evolution
MUTATION_RATE = 0.05

# Chaos
ENABLE_CHAOS = False
CHAOS_FREQUENCY = 5
CHAOS_INTENSITY = 0.5

# Leadership
MIN_LEADER_AGE = 25

# World
WORLD_WIDTH = 10
WORLD_HEIGHT = 10

# Terrain
TERRAIN_SCALE = 4.0
TERRAIN_OCTAVES = 6
TERRAIN_SEED = 42
NUM_RIVERS = 3

# War
MOUNTAIN_DEFENSE_BONUS = 0.4
RIVER_ATTACK_PENALTY = 0.2
SUPPLY_DRAIN_PER_TURN = 3

# Food
FOOD_PER_AGENT = 1
SURPLUS_REPRODUCTION = 20
```

Settings can also be changed at runtime via the ⚙ Settings modal in the web interface. Changes apply immediately and reset the simulation.

---

## Architecture Principles

1. **Emergence over scripting** — behavior arises from system interactions, not hardcoded rules
2. **Layered architecture** — Agent → Social → Political → Economic → Civilization
3. **Never skip layers** — each system builds on the one below it
4. **Separation of responsibilities** — tribe owns state, governance owns logic, war owns conflict
5. **Tunable without rewrites** — all constants live in `config.py`

---

## Design Philosophy

> Build a living AI civilization simulation where tribes evolve into civilizations, agents form families and lineages, governance emerges dynamically, societies generate history autonomously, and behavior emerges rather than being scripted.

The simulation is intentionally open-ended. Run it long enough and you will see:
- Bloodlines spread across conquered tribes
- Democratic tribes brokering peace between warring neighbors
- Ambitious leaders dragging their people into unwinnable wars
- Starvation collapsing a once-dominant civilization
- Slaves outliving the empires that captured them

---

## Roadmap

Planned features in development order:

- [ ] Natural disasters (earthquakes, floods, plague, drought, wildfire)
- [ ] Named cities with founding thresholds and bonuses
- [ ] Elections and leader manifestos in democracies
- [ ] Rebellions and splinter tribe formation
- [ ] Scenario editor — manual world and tribe setup
- [ ] Click-to-inspect tiles
- [ ] Tribe detail modal
- [ ] Agent inspector and family tree
- [ ] Live resource charts on tribe cards
- [ ] Map overlays (resource heatmap, population density)
- [ ] Notifications panel for major events
- [ ] LLM-driven agent decisions via Claude API
- [ ] FastAPI → React production build

---

## License

MIT License. Do whatever you want with it.

---

*Built iteratively with Claude as simulation architect.*