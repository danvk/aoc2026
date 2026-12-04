#!/usr/bin/env python
# https://adventofcode.com/2026/day/4
import fileinput

# 7202 is too low

part1 = 0
for line in fileinput.input():
    line = line.strip()

    success = True
    for n in range(1, len(line) + 1):
        idx_to_char = {}
        success = True
        for i, c in enumerate(line):
            if c == '?':
                continue
            idx = i % n
            prev = idx_to_char.get(idx)
            if not prev:
                idx_to_char[idx] = c
            elif prev != c:
                success = False
                break
        if success:
            # print(f'{line} {n}')
            part1 += n
            break

    if not success:
        print(f'{line} fail')

print(part1)
