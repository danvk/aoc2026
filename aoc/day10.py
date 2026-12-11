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

    score = 0
    for source in sources:
        x, y = source
        s = search(source, grid)
        assert s is not None
        score += s
    scores.append(score)

print(scores)
print('part 1', math.prod(scores))


def moves(robots, grid):
    rs = list(robots)
    nexts = []
    for dx, dy in DXDYs:
        nrs = []
        any_moved = False
        for r in rs:
            x, y = r
            nx, ny = x + dx, y + dy
            c = grid.get((nx, ny))
            if c == '.' or c == 'S' or c == '@':
                nrs.append((nx, ny))
                any_moved = True
            else:
                nrs.append((x, y))
        if any_moved:
            nexts.append(tuple(nrs))
    return nexts


def is_terminal(robots, grid):
    for p in robots:
        if grid.get(p) != 'S':
            return False
    return True


# This works for the sample for part 2, but it's too slow for the input
# where the second problem has 12 robots.
# One idea is to explore from both ends: move both the robots and the sinks.
# This should sqrt the search space.


def step2(states, prev_states, g):
    nexts = set()
    for p in states:
        for n in moves(p, g):
            if n in prev_states:
                continue  # already found at least as good a way here
            nexts.add(n)
    return nexts


def search2(g, starts: set, stops: set, prev_starts: set, prev_stops: set):
    print(starts, stops)
    if starts.intersection(stops):
        return 0
    prev_starts.update(starts)
    next_starts = step2(starts, prev_starts, g)
    return 1 + search2(g, stops, next_starts, prev_stops, prev_starts)


scores2 = []
for chunk in chunks:
    grid, sources, sinks = parse_grid(chunk)

    state1 = tuple(sources)
    state2 = tuple(sinks)
    s = search2(grid, {state1}, {state2}, set(), set())
    print(s)
    assert s is not None

    scores2.append(s)
    break

print(math.prod(scores2))
