#!/usr/bin/env python
# https://adventofcode.com/2026/day/7
import fileinput

import numpy as np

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

# Each variable is a column. x and y are independent, so they share the same
# coefficient matrix A and differ only in the right-hand side (two columns of b).
names = sorted({name for name, _ in all_instrs} | {
    n for _, instr in all_instrs for n in instr[1:] if isinstance(n, str)
})
idx = {name: i for i, name in enumerate(names)}
print(f'{len(names)=}')

A = np.zeros((len(all_instrs), len(names)))
b = np.zeros((len(all_instrs), 2))

for row, (name, instr) in enumerate(all_instrs):
    op = instr[0]
    if op == 'at':
        # name = (x, y)
        _, (x, y) = instr
        A[row, idx[name]] = 1
        b[row] = (x, y)
    elif op == 'from':
        # name - target = (dx, dy)
        _, target, (dx, dy) = instr
        A[row, idx[name]] += 1
        A[row, idx[target]] -= 1
        b[row] = (dx, dy)
    elif op == 'between':
        # 2 * name - a - b = 0
        _, a, b2 = instr
        A[row, idx[name]] += 2
        A[row, idx[a]] -= 1
        A[row, idx[b2]] -= 1
    else:
        assert False, instr

sol, residuals, rank, _ = np.linalg.lstsq(A, b, rcond=None)
print(f'{A.shape=} {rank=} {residuals=}')

# A variable is pinned down only if its unit vector lies in A's row space,
# i.e. the null space of A has no component along it.
_, s, Vt = np.linalg.svd(A)
null_space = Vt[np.sum(s > 1e-9):]

for name in ('SHOVEL', 'X'):
    if name not in idx:
        continue
    determined = np.allclose(null_space[:, idx[name]], 0)
    print(f'{name}: {sol[idx[name]]} {determined=}')
