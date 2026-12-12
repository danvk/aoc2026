#!/usr/bin/env python
# https://adventofcode.com/2026/day/11
import fileinput
import sys
from collections.abc import Iterable
from dataclasses import dataclass
import time
from tqdm import tqdm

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
        if da == db:
            return ra + (n - da)
        return ra + (n - da) * (rb - ra) // (db - da)

    def forward_no_check(self, n: int) -> int:
        da, db = self.domain
        ra, rb = self.range
        if da == db:
            return ra + (n - da)
        return ra + (n - da) * (rb - ra) // (db - da)

    def reverse(self, n: int) -> int:
        ra, rb = self.range
        assert min(ra, rb) <= n <= max(ra, rb)
        da, db = self.domain
        if da == db:
            return da
        # n = (x - da) * (rb - ra) // (db - da) + ra
        # (db - da) / (rb - ra) * (n - ra) = x - da
        # (db - da) / (rb - ra) * (n - ra) + da = x
        return (db - da) // (rb - ra) * (n - ra) + da

    def is_in_range(self, n: int) -> bool:
        ra, rb = self.range
        return ra <= n <= rb if ra < rb else rb <= n <= ra

    def is_valid(self):
        da, db = self.domain
        ra, rb = self.range
        return da <= db and abs(rb-ra) == abs(db-da)

    def is_one_point(self):
        da, db = self.domain
        return da == db


def check_merge_ranges(ranges: list[LinearRange]):
    for r in ranges:
        if not r.is_valid():
            print(r)
            assert False
    rs = merge_ranges(ranges)
    for r in rs:
        if not r.is_valid():
            print(ranges)
            print(r)
            assert False
    return rs


def merge_ranges(ranges: list[LinearRange]) -> list[LinearRange]:
    if len(ranges) != 3:
        return ranges
    a, b, c = ranges
    if b.domain[0] != b.domain[1]:
        return ranges
    bx = b.domain[0]
    bv = b.range[0]
    assert b.range[0] == b.range[1]

    if a.forward_no_check(bx) == bv:
        # merge b into a
        return [
            LinearRange(domain=(a.domain[0], bx), range=(a.range[0], bv)),
            c
        ]
    elif c.forward_no_check(bx) == bv:
        # merge b into c
        return [
            a,
            LinearRange(domain=(bx, c.domain[1]), range=(bv, c.range[1])),
        ]
    return ranges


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
    subdomains = [(da, dn-1), (dn, dn), (dn+1, db)]
    subdomains = [sd for sd in subdomains if sd[0] <= sd[1]]

    subranges = [
        LinearRange(domain=(da, db), range=(range.forward(da), range.forward(db)))
        for da, db in subdomains
    ]
    subrs = [r for subr in subranges for r in forward(instr, subr)]
    return check_merge_ranges(subrs)


if __name__ == '__main__':

    instrs = []
    for line in fileinput.input():
        line = line.strip()
        instrs.append(parse_instr(line))

    mid = 76  # len(instrs)//2
    instrs_front = instrs[:mid]
    instrs_back = instrs[mid:]

    # acc = -121310811262642
    # acc = evaluate(instrs, acc)
    # print(f'{acc=}')

    # MIN = -1_000_000
    # MAX = 1_000_000
    init_range = LinearRange(domain=(MIN, MAX), range=(MIN, MAX))
    ranges = [init_range]
    print(time.ctime())
    for i, instr in tqdm(enumerate(instrs_front), total=len(instrs_front)):
        ranges = [subr for r in ranges for subr in forward(instr, r)]
        # print(ranges)
        # num_sole = sum(1 for r in ranges if r.is_one_point())
        print(f'--- {i}/{len(instrs_front)} {len(ranges)=}')

    print(time.ctime())
    # print(ranges)
    deltas = []
    for r in ranges:
        ra, rb = r.range
        deltas.append((min(ra, rb), +1))
        deltas.append((max(ra, rb) + 1, -1))
    deltas.sort()
    # print(deltas)
    last_x = MIN
    cum = [(MIN, 0)]
    for x, delta in deltas:
        if x != last_x:
            cum.append((x, cum[-1][1]))
            last_x = x
        cum[-1] = (last_x, cum[-1][1] + delta)
    # print(cum)

    # for r in ranges:
    #     if r.is_in_range(2026):
    #         print(r)
    #         print(r.reverse(2026))
    # ok_ranges = [
    #     r.reverse(2026) for r in ranges if r.is_in_range(2026)
    # ]
    # print(len(ok_ranges))
    # print(ok_ranges)

    accs = {2026}
    # print(accs)
    print(time.ctime())
    print(f'{len(instrs_back)=}')
    for n, instr in tqdm(enumerate(reversed(instrs_back)), total=len(instrs_back)):
        accs = {a  for acc in accs for a in preimage(instr, acc)}
        print(f'{n} / {len(instrs_back)} -> {len(accs)}')

    # print(accs)

    print(time.ctime())
    part2 = 0
    # TODO: binary search or parallel scan
    for x in tqdm(accs, smoothing=0):
        # count_direct = 0
        # for r in ranges:
        #     if r.is_in_range(x):
        #         count_direct += 1
        count = 0
        for v, c in cum:
            if v > x:
                break
            count = c
        # print(f'{x} x {count}')
        part2 += count
    print(time.ctime())
    print(f'{part2=}')

# forward:
# --- 76 len(ranges)=17846568 in 3m20s


# Plan:
# - Run ~half the instructions forward to get piecewise intervals.
# - Run the other half backwards to get points that map forward to 2026.
# - Form disjoint intervals for the first half ranges with counts:
#   - map range=[ra, rb] to [(ra, +1), (rb+1, -1)]
#   - sort and convert this to a running tally
# - For each number that maps to 2026 from the second half, use that structure
#   to figure out how many numbers map to it.
