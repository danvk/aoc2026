#!/usr/bin/env python
# https://adventofcode.com/2026/day/10
from collections import defaultdict
import fileinput
import math

grid = {}

sources = []
sinks = []

PIECES = [' ', '#', '@', 'S', '.']

for y, line in enumerate(fileinput.input()):
    line = line.strip()
    for x, c in enumerate(line):
        grid[(x, y)] = c
        assert c in PIECES
        if c == '@':
            sources.append((x, y))
        elif c == 'S':
            sinks.append((x, y))

DXDYs = [
    (-1, 0),
    (+1, 0),
    (0, -1),
    (0, +1)
]

def search(start, g):
    """Find the sink from the start."""
    ds = {start: 0}
    fringe = [start]
    while fringe:
        p = fringe[0]
        fringe = fringe[1:]
        d = ds[p]
        x, y = p
        for dx, dy in DXDYs:
            nx, ny = x + dx, y + dy
            n = (nx, ny)
            c = g.get(n)
            if c == 'S':
                return 1 + d
            if c == '.' and n not in ds:
                ds[n] = 1 + d
                fringe.append(n)
    return None


ds = defaultdict(list)
for source in sources:
    x, y = source
    ds[y].append(search(source, grid))

print('part 1', math.prod(sum(x) for x in ds.values()))
