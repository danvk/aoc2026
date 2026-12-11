# Tests for https://adventofcode.com/2026/day/11
# Run from the repo root with:
#   uv run --with pytest python -m pytest aoc/day11_test.py
from aoc.day11 import evaluate, parse_instr


def test_evaluate():
    instrs = [
        parse_instr("acc = acc + 100"),
        parse_instr("acc = 50 - acc"),
    ]

    assert -50 == evaluate(instrs, 0)
    assert 0 == evaluate(instrs, -50)
