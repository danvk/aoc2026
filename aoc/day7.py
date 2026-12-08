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

all_instrs = []

for line in fileinput.input():
    line = line.strip()

    instr = None
    if 'is at' in line:
        name, rest = line.split(' is at ')
        x, y = [int(v) for v in rest.split(',')]
        instr = ('at', (x, y))
    elif ' from ' in line:
        name, rest = line.split(' is ')
        coords, target = rest.split(' from ')
        dx, dy = [int(v) for v in coords.split(',')]
        instr = ('from', target, (dx, dy))
    elif ' is between ' in line:
        name, rest = line.split(' is between ')
        a, b = rest.split(' and ')
        instr = ('between', a, b)
    else:
        assert False, line

    all_instrs.append((name, instr))

print(f'{len(all_instrs)=}')

for i in range(100):
    rev_instrs = []
    for name, instr in all_instrs:
        op = instr[0]
        if op == 'from':
            _, target, (dx, dy) = instr
            rev_instrs.append((target, ('from', name, (-dx, -dy))))
        elif op == 'between':
            mid = name
            _, a, b = instr
            # mid is between a and b
            # mid = (a + b) / 2
            # a = 2 * mid - b
            # b = 2 * mid - a
            rev_instrs.append((a, ('over', mid, b)))
            rev_instrs.append((b, ('over', mid, a)))

    all_instrs += rev_instrs

    instrs = defaultdict(list)
    for name, instr in all_instrs:
        instrs[name].append(instr)

    trans_instrs = []
    for name, name_instrs in instrs.items():
        from_instrs = [i for i in name_instrs if i[0] == 'from']
        for i, instr_a in enumerate(from_instrs):
            _, a, (ax, ay) = instr_a
            for j, instr_b in enumerate(from_instrs):
                if i == j:
                    continue
                _, b, (bx, by) = instr_b
                # name = a + (ax, ay)
                # name = b + (bx, by)
                # a = b + (bx - ax, by - ay)
                trans_instrs.append((a, ('from', b, (bx - ax, by - ay))))

        for instr_type in ('between', 'over'):
            between_instrs = [i for i in name_instrs if i[0] == instr_type]
            for i, instr_a in enumerate(between_instrs):
                _, a1, a2 = instr_a
                for j, instr_b in enumerate(between_instrs):
                    if i == j:
                        continue
                    _, b1, b2 = instr_b

                    if a1 == b1:
                        trans_instrs.append((a2, ('from', b2, (0,0))))
                        trans_instrs.append((b2, ('from', a2, (0,0))))
                    if a2 == b2:
                        trans_instrs.append((a1, ('from', b1, (0,0))))
                        trans_instrs.append((b1, ('from', a1, (0,0))))
                    if a1 == b2:
                        trans_instrs.append((a2, ('from', b1, (0,0))))
                        trans_instrs.append((b1, ('from', a2, (0,0))))
                    if a2 == b1:
                        trans_instrs.append((a1, ('from', b2, (0,0))))
                        trans_instrs.append((b2, ('from', a1, (0,0))))
    all_instrs += trans_instrs
    print(f'{len(trans_instrs)=}')
    all_instrs = list(set(all_instrs))
    print(f'{len(all_instrs)=}')

instrs = defaultdict(list)
locs = {}
deps = defaultdict(list)

print(f'{len(rev_instrs)=}')
print(f'{len(all_instrs)=}')

for name, instr in all_instrs:
    instrs[name].append(instr)
    op = instr[0]
    if op == 'from':
        _, target, _ = instr
        deps[target].append(name)
    elif op == 'between' or op == 'over':
        _, a, b = instr
        deps[a].append(name)
        deps[b].append(name)

"""
for name, name_instrs in instrs.items():
    if len(name_instrs) == 1:
        print(name, name_instrs[0])
    else:
        print(name)
        for ni in name_instrs:
            print(f'  {ni}')
print('---')
"""

# len(dupes)=180
# print(dupes)
# print(f'{len(dupes)=}')

num_instrs = len(instrs)

# deque would be better
fringe = [k for k, vs in instrs.items() for v in vs if v[0] == 'at']
last_count = 0
while fringe:
    if last_count != len(locs):
        print(f'{len(locs)} / {num_instrs} locations found, {len(fringe)=}')
        last_count = len(locs)
        if 'X' in locs:
            print(locs['X'])
            break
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
        elif op == 'over':
            _, mid, b = instr
            if mid in locs and b in locs:
                mx, my = locs[mid]
                bx, by = locs[b]
                # a = 2 * mid - b
                x, y = 2*mx - bx, 2*my - by
                print(f'filled via over: {v}')
                locs[v] = (x, y)
                is_filled = True
        else:
            assert False, instr

        if is_filled:
            # print(f'{v} -> {locs[v]}')
            fringe += deps[v]
            fringe = list(set(fringe))

print(f'SHOVEL: {locs["SHOVEL"]}')

# for k, pos in sorted(locs.items()):
#     print(f'{k} {pos}')

print(f'{len(locs)=}')
# 401 items are missing.
missing = [k for k in instrs if k not in locs]
# print(missing)
print(f'{len(missing)=}')


def fill_str(instr):
    return [str(locs[n]) if n in locs else n for n in list(instr)]

for name, name_instrs in sorted(instrs.items()):
    if name in locs:
        continue
    if len(name_instrs) == 1:
        print(name, fill_str(name_instrs[0]))
    else:
        print(name)
        for ni in name_instrs:
            print(f'  {fill_str(ni)}')


print(f'X: {locs["X"]}')


# next: print out remaining instructions with coords filled in?
#       I feel like I have it, but there must be a bug.

# From this rule:
# WKGRVQ
#  ['from', 'PVD', (148, 326)]
#  ['from', 'BTMM', (36, 45)]
# we can derive:
#  PVD is (x, y) from BTMM
# and the reverse

# From this rule:
# SWJM
#  ['between', 'GB', 'CCRKV']
#  ['between', 'KDB', 'GB']
#
# we can derive that KDB == CCRKV
