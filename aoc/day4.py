#!/usr/bin/env python
# https://adventofcode.com/2026/day/4
import fileinput

# 7202 is too low

def num_instrs(line: str):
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
            return n

    if not success:
        print(f'{line} fail')

part1 = 0
part2_code = ''
for line in fileinput.input():
    line = line.strip()
    part1 += num_instrs(line)
    part2_code += line


print(part1)
print(num_instrs(part2_code))
