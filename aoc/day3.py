#!/usr/bin/env python

import fileinput
import itertools

grid = set()

for y, line in enumerate(fileinput.input()):
    line = line.strip()
    for x, c in enumerate(line):
        if c == '#':
            grid.add((x, y))

mx = max(x for x, y in grid)
my = max(y for x, y in grid)

part1 = 0
for x1, y1 in grid:
    for x2 in range(x1 + 1, mx + 1):
        if (x2, y1) in grid:
            y2 = y1 + (x2 - x1)
            if (x1, y2) in grid and (x2, y2) in grid:
                part1 += 1
                print(f'{x1=} {y1=} {x2=} {y2=}')

# 688 is too high
print(f'{part1=}')

# Each pair of trees defines a rotated rectangle.
part2 = set()
for (x1, y1), (x2, y2) in itertools.combinations(grid, 2):
    dx = x2 - x1
    dy = y2 - y1
    x3, y3 = x1 - dy, y1 + dx
    x4, y4 = x2 - dy, y2 + dx

    # print(f'{x1},{y1} {x2},{y2} -> {x3},{y3} {x4},{y4}')

    if (x3, y3) in grid and (x4, y4) in grid:
        rect = [(x1, y1), (x2, y2), (x3, y3), (x4, y4)]
        rect.sort()
        k1, k2, _, _ = rect
        part2.add((k1, k2))

print(f'{len(part2)}')
