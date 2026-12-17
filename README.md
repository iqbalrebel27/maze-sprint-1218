# Maze Sprint — Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/iqbalrebel27/maze-sprint-1218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/iqbalrebel27/maze-sprint-1218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the make.fun bounty
[Fastest Python 3.13 Maze Shortest-Path Solver](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

`main.py` (Python 3.13, standard library only) reads the mazes from
the only file in `/input` (`<id>.in`, mazes separated by one empty
line) and writes one answer per maze to `/output/<id>.out`: the
number of 4-directional moves in a shortest path from `S` to `E`,
or `-1` when `E` cannot be reached.

## How it is fast

Bidirectional breadth-first search, one whole level at a time,
always expanding the smaller frontier — so an enclosed `S` or `E`
side dies immediately instead of flooding the grid. The grid is
padded with a wall border, so neighbour steps are plain `±1` /
`±stride` integer offsets with no bounds checks and no row wrap.
One signed distance list serves both searches and the walls
(`1` = wall, built at C speed by translating the padded byte grid;
`0` = unvisited; S-side distances negative, E-side positive), and
a meeting edge yields a candidate path length; the search stops
as soon as the two frontier depths prove nothing shorter can
appear. Before searching, three exact shortcuts answer with the
Manhattan distance — which no path can beat — when `S` touches
`E`, when the maze has no walls, or when a straight or L-shaped
Manhattan route is clear. Input is read once as bytes and split
once; answers are joined and written once. No randomness:
identical input gives byte-identical output.

## Verification

Exact against an independent deque BFS on 5,093 mazes: edge cases
(1×2, 2×1, wrap traps, enclosed `E`, adjacent `S`/`E`), random
walls at 0–70% density, perfect and looped mazes, serpentines,
pillar lattices, room grids, full/diagonal/staircase wall barriers
and enclosed regions. Timing on ~320k-cell tests (median of 5,
local Python): open grid and pillar lattice ~0 ms (Manhattan
shortcut), perfect maze 33 ms, random 25% walls 70 ms, serpentine
160×2000 90 ms, no-path split grid 53 ms — about 0.39 s total CPU
across nine such tests, deterministic across repeats.
