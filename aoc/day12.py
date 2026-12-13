#!/usr/bin/env python
# https://adventofcode.com/2026/day/12
import fileinput


def parse_grid(lines):
    grid = {}
    for y, line in enumerate(lines):
        line = line.strip()
        for x, c in enumerate(line):
            grid[(x, y)] = c
    return grid


def print_grid(g):
    maxx, maxy = max(g.keys())
    for y in range(maxy+1):
        for x in range(maxx+1):
            print(g[(x, y)], end='')
        print()


chunks = [[]]
for line in fileinput.input():
    line = line.strip()
    if not line:
        chunks += [[]]
    else:
        chunks[-1].append(line)

rooms = {}
for i in range(0, len(chunks), 4):
    chunk = chunks[i:i+4]
    room_chunk = chunk[0]
    assert len(room_chunk) == 1
    room = room_chunk[0][-3:-2]
    recursive = parse_grid(chunk[1])
    mundane = parse_grid(chunk[2])
    rooms[room] = (mundane, recursive)


for room, (mundane, recursive) in rooms.items():
    print(f'Room {room}:')
    print('Mundane:')
    print_grid(mundane)
    print('Recursive:')
    print_grid(recursive)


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
