#!/usr/bin/env python
# https://adventofcode.com/2026/day/12
import fileinput

for line in fileinput.input():
    line = line.strip()
    print(line)

# Idea:
# - For each "mundane" grid, find the shortest paths between
#   each entry/exit using BFS. Label these (left, Y), (right, Y),
#   (top, X), (bottom, X).
# - For each first-level recursive grid, do the same but using
#   Dijkstra. State is (x, y, side+coord). For cells that are
#   touching, there's a cost 1 path from (right, Y) <-> (left, Y).
# - Relabel the entrance/exits so that they're "flat", i.e. the
#   same (left, Y) or (top, X) scheme.
# - Rinse & repeat and hope it doesn't blow up too much.
