#!/usr/bin/env python
# https://adventofcode.com/2026/day/11
import fileinput

from dataclasses import dataclass

@dataclass
class Instr:
    offset: int
    sign: int
    condition: tuple | None


instrs = []
for line in fileinput.input():
    line = line.strip()
    _, rhs = line.split(' = ')
    if ' if ' in rhs:
        action, cond_str = rhs.split(' if ')
        if '>' in cond_str:
            num = int(cond_str.split(' > ')[1])
            condition = ('>', num)
        else:
            assert '<' in cond_str
            num = int(cond_str.split(' < ')[1])
            condition = ('<', num)
    else:
        action = rhs
        condition = None

    if ' + ' in action:
        num = int(action.split(' + ')[1])
        sign = 1
    elif ' - ' in action:
        num = int(action.split(' - ')[0])
        sign = -1
    else:
        raise ValueError(action)

    instr = Instr(sign=sign, offset=num, condition=condition)
    # print(instr)
    instrs.append(instr)

acc = 2026
for instr in instrs:
    condition = instr.condition
    if condition:
        op, num = condition
        if op == '<':
            ok = acc < num
        elif op == '>':
            ok = acc > num
        else:
            raise ValueError(op)
        if not ok:
            continue

    acc = acc * instr.sign + instr.offset
    print(f'{acc=}')
