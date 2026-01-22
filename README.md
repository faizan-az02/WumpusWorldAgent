# Wumpus World (Model-Based) Agent — Python

This repo contains:

- Generates a **random 4×4 Wumpus World**
- Starts at 0,0 i.e. always safe
- Runs a simple **model/knowledge-based agent** that updates a local “known world” from adjacent percepts
- Moves step-by-step, interactive, until it finds gold, then uses **BFS** to return to the start safely based on its current knowledge

## Contents

- `WumpusWorld-Model-Based-Agent.py` — main script 

## Requirements

- **Python 3.x**
- No external libraries

## How to run

From the project folder:

```bash
python WumpusWorld-Model-Based-Agent.py
```

The program prints:

- The **random map**
- A legend of symbols
- The agent’s **known world** before/after each move

## Controls / interaction

The simulation is **interactive**:

- Press **Enter** to advance after each step.
- When returning to start after grabbing gold, it also pauses between BFS path steps.

## Symbols

The world and knowledge grid use:

- `S` — Start (always at `(0,0)`)
- `#` — Agent’s current position
- `W` — Wumpus
- `P` — Pit
- `G` — Gold
- `.` — Safe
- `?` — Unknown (in the agent’s knowledge)
- `V` — Visited (in the agent’s knowledge)

## How the agent works

- At each step, it “perceives” the **4-neighborhood** (up/down/left/right) and updates `known_world`.
- It chooses the next move by priority (excluding known `W` / `P`):
  - `G` (gold) → `.` (safe) → `?` (unknown) → `V` (visited)
- If it is on `G`, it grabs it and then runs **BFS** to return to `(0,0)` using only squares that are **not known** to be `W` or `P`.

## Customizing the world

The world is generated in `main()` via:

```python
world = generateRandomWorld()
```

You can tweak size/counts, for example:

```python
world = generateRandomWorld(rows=4, cols=4, wumpus_count=1, pit_count=3, gold_count=1)
```

