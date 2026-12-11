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

def passes_condition(condition: tuple, num: int) -> bool:
    op, rhs = condition
    if op == '<':
        return num < rhs
    elif op == '>':
        return num > rhs
    else:
        raise ValueError(op)

acc = 2026
for instr in instrs:
    condition = instr.condition
    if condition and not passes_condition(condition, acc):
        continue

    acc = acc * instr.sign + instr.offset
    print(f'{acc=}')


def preimage(instr: Instr, num: int) -> list[int]:
    # num = pre_pass * instr.sign + instr.offset
    pre_pass = (num - instr.offset) * instr.sign
    if not instr.condition:
        return [pre_pass]
    pre_fail = num

    # print(instr, f'{pre_fail=}, {pre_pass=}')
    # print(f'{passes_condition(instr.condition, pre_fail)=}')
    # print(f'{passes_condition(instr.condition, pre_pass)=}')

    preimages = []
    if not passes_condition(instr.condition, pre_fail):
        preimages.append(pre_fail)
    if passes_condition(instr.condition, pre_pass):
        preimages.append(pre_pass)
    return preimages

accs = {2026}
print(accs)
print(f'{len(instrs)=}')
for n, instr in enumerate(reversed(instrs)):
    accs = {a  for acc in accs for a in preimage(instr, acc)}
    print(n, len(accs))

print(len(accs))
