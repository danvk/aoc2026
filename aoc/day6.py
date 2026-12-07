#!/usr/bin/env python
# https://adventofcode.com/2026/day/6
import fileinput
from collections import defaultdict
import itertools

adj = defaultdict(list)
for line in fileinput.input():
    line = line.strip()
    left, right = line.split('-')
    rights = right.split(',')

    li = int(left)
    for r in rights:
        ri = int(r)
        adj[li].append(ri)
        adj[ri].append(li)

print(adj)

corners = [k for k, ns in adj.items() if len(ns) == 2]
print(corners)


def distances(start: int):
    ds = {start: 0}
    visited = {start}
    fringe = set(visited)
    prevs = {}
    d = 1
    while fringe:
        nf = set()
        for v in fringe:
            ns = adj[v]
            for n in ns:
                if n not in visited:
                    visited.add(n)
                    nf.add(n)
                    ds[n] = d
                    prevs[n] = v
                    # print(f'{n} = {d} for {start}')
        fringe = nf
        d += 1
    return ds, prevs

cds = [distances(n)[0] for n in corners]
# print(cds)
for k in adj:
    if cds[0][k] == cds[1][k] and cds[1][k] == cds[2][k] and cds[2][k] == cds[3][k]:
        print(k)


def path(end: int, prevs: dict[int, int]):
    p = [end]
    v = end
    while True:
        prev = prevs.get(v)
        if prev is None:
            break
        p.append(prev)
        v = prev
    p.reverse()
    return p


for i, k in enumerate(corners):
    ds, prevs = distances(k)
    for k2 in corners:
        if k == k2:
            continue
        d = ds[k2]
        if d in (2, 40):
            print('----')
            # this is a candidate top edge.
            grid = {}
            seen = set()
            for x, v in enumerate(path(k2, prevs)):
                grid[(x, 0)] = v
                seen.add(v)
            maxx = max(x for (x, y) in grid)
            print(maxx)
            num_to_cell = {}
            for y in range(1, maxx+1):
                for x in range(maxx+1):
                    v = grid[(x, y-1)]
                    ns = adj[v]
                    vs = [n for n in ns if n not in seen]
                    assert len(vs) == 1
                    grid[(x, y)] = vs[0]
                    seen.add(vs[0])

                    num_to_cell[vs[0]] = (x, y)
            assert len(seen) == len(adj)
            onex, oney = num_to_cell[1]
            twox, twoy = num_to_cell[2]
            if onex - twox == 47 - 29 and twoy - oney == 59 - 30:
                for n in [1, 2, 3, 2026]:
                    print(f'{n}: {num_to_cell[n]}')

            # now work down using the adjacency data
            # print(f'{k}->{k2}: {ds[k2]}, {path(k2, prevs)}')

"""
1: (27, 4) -> 47, 30 +20, +26
2: (9, 33) -> 29, 59
3: (36, 9)
2026: (13, 12) -> 33,38
"""