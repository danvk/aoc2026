#!/usr/bin/env python
# https://adventofcode.com/2026/day/9
import fileinput

DXDYs = [
    (-1, 0),
    (+1, 0),
    (0, -1),
    (0, +1)
]

PIPES = {
    '-': [(-1, 0), (+1, 0)],
    '|': [(0, -1), (0, +1)],
    '7': [(-1, 0), (0, +1)],
    'J': [(-1, 0), (0, -1)],
    'F': [(+1, 0), (0, +1)],
    'L': [(+1, 0), (0, -1)],
}
PIECES = ['.','#']+list(PIPES.keys())

grid = {}

for y, line in enumerate(fileinput.input()):
    line = line.strip()
    for x, c in enumerate(line):
        grid[(x, y)] = c
        assert c in PIECES


def print_grid(g):
    maxx, maxy = max(g.keys())
    for y in range(maxy+1):
        for x in range(maxx+1):
            print(g[(x, y)], end='')
        print()


# print_grid(grid)

def candidates(g, pos):
    x, y = pos
    if g[pos] != '.':
        return g[pos]
