#!/usr/bin/env python
# https://adventofcode.com/2026/day/11
import fileinput
import sys
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass
class Instr:
    offset: int
    sign: int
    condition: tuple | None


def parse_instr(line: str) -> Instr:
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

    return Instr(sign=sign, offset=num, condition=condition)


def passes_condition(condition: tuple, num: int) -> bool:
    op, rhs = condition
    if op == '<':
        return num < rhs
    elif op == '>':
        return num > rhs
    else:
        raise ValueError(op)


def evaluate(instrs: Iterable[Instr], n: int) -> int:
    for instr in instrs:
        condition = instr.condition
        if condition and not passes_condition(condition, n):
            continue

        n = n * instr.sign + instr.offset
    return n


def preimage(instr: Instr, num: int):
    # num = pre_pass * instr.sign + instr.offset
    pre_pass = (num - instr.offset) * instr.sign
    if not instr.condition:
        yield pre_pass
        return
    pre_fail = num

    # print(instr, f'{pre_fail=}, {pre_pass=}')
    # print(f'{passes_condition(instr.condition, pre_fail)=}')
    # print(f'{passes_condition(instr.condition, pre_pass)=}')

    if not passes_condition(instr.condition, pre_fail):
        yield pre_fail
    if passes_condition(instr.condition, pre_pass):
        yield pre_pass

# accs = {2026}
# print(accs)
# print(f'{len(instrs)=}')
# for n, instr in enumerate(reversed(instrs)):
#     accs = {a  for acc in accs for a in preimage(instr, acc)}
#     print(n, f'{len(accs)=} {min(accs)=} {max(accs)=}')
#     accs = {min(accs), max(accs)}
#
# print(accs)
# print(len(accs))

# min=-121_310_811_262_642
# max=  69_993_524_861_221

# Idea: at the halfway point, you could determine the exact numbers that would hit
# each condition. Then maybe you only need to count the number of preimages in each
# of those ranges, since the function should be linear within each of them?
# You have to hope there's no collapse between ranges, though.
# This also doesn't feel right because the counts still need to blow up in the first
# half of the instruction list, too.
# 89/163 instructions have an "if"

# OK… it _is_ piecewise linear.
# For each pre-image of 2026, _each piece_ has an opportunity to produce a preimage.
# Each piecewise linear section has a domain and range.
# So I just need to track the ranges and, for each pre-image halfway back,
# see how many piecewise linear sections can produce it.
# Hopefully none of the domains overlap?

MIN = -1_000_000_000_000_000
MAX = +1_000_000_000_000_000

@dataclass
class LinearRange:
    # closed intervals
    domain: tuple[int, int]
    range: tuple[int, int]

    def forward(self, n: int) -> int:
        da, db = self.domain
        assert da <= n <= db, f'{da} <= {n} <= {db}'
        ra, rb = self.range
        return ra + (n - da) * (rb - ra) // (db - da)

    def reverse(self, n: int) -> int:
        ra, rb = self.range
        assert min(ra, rb) <= n <= max(ra, rb)
        da, db = self.domain
        # n = (x - da) * (rb - ra) // (db - da) + ra
        # (db - da) / (rb - ra) * (n - ra) = x - da
        # (db - da) / (rb - ra) * (n - ra) + da = x
        return (db - da) // (rb - ra) * (n - ra) + da


def forward(instr: Instr, range: LinearRange):
    ra, rb = range.range

    cond = instr.condition
    pass_a = not cond or passes_condition(cond, ra)
    pass_b = not cond or passes_condition(cond, rb)

    if pass_a and pass_b:
        ra = ra * instr.sign + instr.offset
        rb = rb * instr.sign + instr.offset
        return [LinearRange(domain=range.domain, range=(ra, rb))]
    if not pass_a and not pass_b:
        return [range]

    assert cond
    op, num = cond
    da, db = range.domain
    dn = range.reverse(num)
    sign = +1 if rb > ra else -1
    if (op == '<' and sign == +1) or (op == '>' and sign == -1):
        # split [ra, rb] into [ra, num-1], [num, rb]
        assert min(ra, rb) < num <= max(ra, rb)
        # (da, db) -> (ra, rb)
        # (?, ?) -> (ra, num-1)  passes
        # (?, ?) -> (num, rb)    fails

        # TODO: this could be more efficient; one will pass, one will fail
        subranges = [
            LinearRange(domain=(da, dn-1), range=(ra, range.forward(dn-1))),
            LinearRange(domain=(dn, db), range=(num, rb))
        ]
    else:
        # split [ra, rb] into [ra, num], [num+1, rb]
        if not min(ra, rb) <= num < max(ra, rb):
            print(instr, range)
            assert False
        # print(instr)
        # print(range)
        # print(f'({da}, {db}) -> ({da}, {dn}) ({dn+1},{db})')
        subranges = [
            LinearRange(domain=(da, dn), range=(ra, num)),
            LinearRange(domain=(dn+1, db), range=(range.forward(dn+1), rb))
        ]
    return [r for subr in subranges for r in forward(instr, subr)]


if __name__ == '__main__':

    instrs = []
    for line in fileinput.input():
        line = line.strip()
        instrs.append(parse_instr(line))

    # acc = -121310811262642
    # acc = evaluate(instrs, acc)
    # print(f'{acc=}')

    MIN = -1_000_000
    MAX = 1_000_000
    init_range = LinearRange(domain=(MIN, MAX), range=(MIN, MAX))
    ranges = [init_range]
    for instr in instrs:
        ranges = [subr for r in ranges for subr in forward(instr, r)]
        print(ranges)
        print('---')
