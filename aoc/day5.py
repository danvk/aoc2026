#!/usr/bin/env python
# https://adventofcode.com/2026/day/5
from dataclasses import dataclass
import fileinput

for line in fileinput.input():
    line = line.strip()
    print(line)

command_strs = line.split(' ')
print(command_strs)

@dataclass
class Command:
    op: str
    arg1: int = None
    arg2: int = None

commands = []
for cs in command_strs:
    assert cs.startswith('[')
    assert cs.endswith(']')
    cs = cs[1:-1]
    print(cs)
    if cs[0] == '*':
        commands.append(Command(op='*', arg1=int(cs[1:])))
    elif cs[0] == '/':
        commands.append(Command(op='/', arg1=int(cs[1:])))
    elif cs == 'oct' or cs == 'bksp':
        commands.append(Command(op=cs))
    elif '->' in cs:
        a, b = cs.split('->')
        commands.append(Command(op='->', arg1=int(a), arg2=int(b)))
    else:
        commands.append(Command(op='#', arg1=int(cs)))

print(commands)

def run_command(cmd: Command, val: int) -> int:
    op = cmd.op
    if op == '#':
        return val * 10 + cmd.arg1
    elif op == '*':
        return val * cmd.arg1
    elif op == '/':
        return val // cmd.arg1
    elif op == '->':
        return int(str(val).replace(str(cmd.arg1), str(cmd.arg2)))
    elif op == 'oct':
        return int(f'{val:o}')
    elif op == 'bksp':
        return int(str(val)[:-1] or '0')
    assert False, cmd


reachable = {0}
fringe = set(reachable)
for i in range(3):
    nf = set()
    for val in fringe:
        for cmd in commands:
            nv = run_command(cmd, val)
            if nv not in reachable:
                nf.add(nv)
    reachable.update(nf)
    fringe = nf
    # print(fringe)

# print(reachable)
# print(len(reachable))
print('part 1', sum(reachable))


reachable = {0}
fringe = set(reachable)
while fringe:
    nf = set()
    for val in fringe:
        for cmd in commands:
            nv = run_command(cmd, val)
            if nv not in reachable and nv < 10_000:
                nf.add(nv)
    reachable.update(nf)
    fringe = nf

# print(reachable)
# print(len(reachable))
print('part 2', sum(reachable))

