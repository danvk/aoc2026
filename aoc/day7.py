#!/usr/bin/env python
# https://adventofcode.com/2026/day/7
from collections import defaultdict
import fileinput

"""
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

instrs = defaultdict(list)
locs = {}
deps = defaultdict(list)

for line in fileinput.input():
    line = line.strip()

    instr = None
    rev_instr = None
    if 'is at' in line:
        name, rest = line.split(' is at ')
        x, y = [int(v) for v in rest.split(',')]
        instr = ('at', (x, y))
    elif ' from ' in line:
        name, rest = line.split(' is ')
        coords, target = rest.split(' from ')
        dx, dy = [int(v) for v in coords.split(',')]
        instr = ('from', target, (dx, dy))
        deps[name].append(target)
        rev_instr = ('from', name, (-dx, -dy))
        instrs[target].append(rev_instr)
        deps[target].append(name)
    elif ' is between ' in line:
        name, rest = line.split(' is between ')
        a, b = rest.split(' and ')
        instr = ('between', a, b)
        deps[a].append(name)
        deps[b].append(name)
    else:
        assert False, line
    instrs[name].append(instr)

# len(dupes)=180
# print(dupes)
# print(f'{len(dupes)=}')

# deque would be better
fringe = [k for k, vs in instrs.items() for v in vs if v[0] == 'at']
while fringe:
    v = fringe[0]
    fringe = fringe[1:]
    if v in locs:
        continue
    all_instrs = instrs[v]
    for instr in all_instrs:
        op = instr[0]
        is_filled = False
        if op == 'at':
            _, pos = instr
            is_filled = True
            locs[v] = pos
        elif op == 'from':
            _, target, (dx, dy) = instr
            if target in locs:
                tx, ty = locs[target]
                x, y = tx + dx, ty + dy
                is_filled = True
                locs[v] = (x, y)
        elif op == 'between':
            _, t1, t2 = instr
            if t1 in locs and t2 in locs:
                x1, y1 = locs[t1]
                x2, y2 = locs[t2]
                x, y = (x1 + x2) // 2, (y1 + y2) // 2
                locs[v] = (x, y)
                is_filled = True
        else:
            assert False, instr

        if is_filled:
            # print(f'{v} -> {locs[v]}')
            fringe += deps[v]
            break

print(f'SHOVEL: {locs["SHOVEL"]}')
# print(f'X: {locs["X"]}')

# 401 items are missing.
missing = [k for k in instrs if k not in locs]
# print(missing)
print(len(missing))
