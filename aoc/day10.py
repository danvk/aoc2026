#!/usr/bin/env python
# https://adventofcode.com/2026/day/10
from collections import defaultdict
import fileinput
import math


PIECES = [' ', '#', '@', 'S', '.']

DXDYs = [
    (-1, 0),
    (+1, 0),
    (0, -1),
    (0, +1)
]

chunks = [[]]
for line in fileinput.input():
    line = line.strip()
    if not line:
        chunks += [[]]
    else:
        chunks[-1].append(line)


def parse_grid(lines):
    grid = {}
    sources = []
    sinks = []
    for y, line in enumerate(lines):
        line = line.strip()
        for x, c in enumerate(line):
            grid[(x, y)] = c
            assert c in PIECES
            if c == '@':
                sources.append((x, y))
            elif c == 'S':
                sinks.append((x, y))
    return grid, sources, sinks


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

scores = []
for chunk in chunks:
    grid, sources, sinks = parse_grid(chunk)

    ds = defaultdict(list)
    score = 0
    for source in sources:
        x, y = source
        s = search(source, grid)
        assert s is not None
        score += s
    scores.append(score)

print(scores)
print('part 1', math.prod(scores))
