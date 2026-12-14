# 64-Maze Blitz — Fastest Python Solver

[![make.fun competition](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/fouroneadoa/maze-blitz-64-v2/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/fouroneadoa/maze-blitz-64-v2/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of grid mazes (4-directional steps
from `S` to `E`, `-1` if unreachable), built for the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

Hybrid algorithm, standard library only:

- **Small mazes** — 1-bit bitboard BFS on padded big integers (the newline
  column is a wall, so shifts never wrap rows).
- **Most mazes** (`bip.py`) — bipartite bitboard BFS over black cells only,
  with eight two-step move masks and a bidirectional probe that kills
  walled-pocket mazes early; dense mazes stay bidirectional.
- **Corridor family** (`corridor.py`) — serpentine/spiral mazes (few
  junctions, counted bit-parallel) use corridor-jump junction Dijkstra with
  memchr run jumps; perfect/braided mazes use a flat-array scalar BFS.

Modules are imported lazily so each run only compiles what it needs.
Reads `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`/`INPUT_DIR`) and writes
`/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`/`OUT_DIR`); falls back to
stdin/stdout when no input file is present.
