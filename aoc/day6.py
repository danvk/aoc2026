#!/usr/bin/env python
# https://adventofcode.com/2026/day/6
import fileinput
from collections import defaultdict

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
                    # print(f'{n} = {d} for {start}')
        fringe = nf
        d += 1
    return ds

cds = [distances(n) for n in corners]
print(cds)
for k in adj:
    if cds[0][k] == cds[1][k] and cds[1][k] == cds[2][k] and cds[2][k] == cds[3][k]:
        print(k)
