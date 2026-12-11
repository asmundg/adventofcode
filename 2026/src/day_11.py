"""Day 11: Sprawling Warehouse

Fun! Part 1 is straght forward instruction execution. Part 2 requires
us to walk backwards through the instructions to find the values that
would have produced the next output. I.e. we start at 2026, then find
that 2385 is the only value that produces it (2385 - 359). When we
have predicates, the path splits, and there is exactly one number for
which the predicate is true that produces the target, but all numbers
missing the predicate would pass through, so all numbers from the
subsequent instruction would be a valid input.

The problem shows up because the list of valid numbers starts getting
very big, which means we can't track all of them
individually. Instead, we need to track ranges of valid numbers. This
works, because we shift all numbers on the inside of a predicate the
same way, and keep all numbers on the outside unmodified. This just
needs a bit of fiddling to split ranges when the predicate sits inside
an existing range. Then we merge any adjacent ranges back together.

Plenty of potential for off by one errors.

"""

import operator
import os
import re
from dataclasses import dataclass
from textwrap import dedent


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


@dataclass(frozen=True)
class Op:
    num: int
    op: str
    acc_first: bool
    predicate: str | None
    predicate_num: int | None


def parse(data: str) -> list[Op]:
    ops: list[Op] = []
    for line in data.strip().split("\n"):
        if m := re.fullmatch(r"acc = acc ([\+-]) (-?[0-9]+)( if acc ([<>]) (-?[0-9]+))?", line):
            ops.append(Op(int(m[2]), m[1], True, m[4], int(m[5]) if m[5] is not None else None))
        elif m := re.fullmatch(r"acc = (-?[0-9]+) ([\+-]) acc( if acc ([<>]) (-?[0-9]+))?", line):
            ops.append(Op(int(m[1]), m[2], False, m[4], int(m[5]) if m[5] is not None else None))
        else:
            raise ValueError(line)

    return ops


def part1(ops: list[Op], target: int) -> int:
    acc = target
    for op in ops:
        if (p := op.predicate) and (n := op.predicate_num):
            if not (operator.gt if p == ">" else operator.lt)(acc, n):
                continue

        a, b = (acc, op.num) if op.acc_first else (op.num, acc)
        acc = (operator.add if op.op == "+" else operator.sub)(a, b)
    return acc


type Range = tuple[int, int]


def shift_range(r: Range, n: int) -> tuple[int, int]:
    return r[0] + n, r[1] + n


def split_range(r: Range, n: int, split_left: bool) -> tuple[tuple[int, int], ...]:
    if split_left and r[0] <= n < r[1]:
        return ((r[0], n), (n + 1, r[1]))
    elif r[0] < n <= r[1]:
        return ((r[0], n - 1), (n, r[1]))

    return (r,)


def adjacent_range(ra: Range, rb: Range) -> bool:
    return (ra[0] <= rb[1] and ra[1] >= rb[0] - 1) or (rb[0] <= ra[1] and rb[1] >= ra[0] - 1)


def merge_range(ra: Range, rb: Range) -> Range:
    assert adjacent_range(ra, rb)
    return (min(ra[0], rb[0]), max(ra[1], rb[1]))


def merge_ranges(r: set[Range]) -> set[Range]:
    s = list(sorted(r))
    new_s = set()
    head = s[0]
    for n in s:
        if adjacent_range(head, n):
            head = merge_range(head, n)
        else:
            new_s.add(head)
            head = n
    new_s.add(head)
    return new_s


def part2(ops: list[Op], target: int) -> int:
    reqs = [{(target, target)}]

    for op in reversed(ops):
        reqs.append(set())
        for r in reqs[-2]:
            prev = r
            match op.op:
                case "+":
                    prev = shift_range(r, -op.num)
                case "-":
                    prev = shift_range(r, op.num) if op.acc_first else (op.num - r[1], op.num - r[0])

            if (p := op.predicate) and (n := op.predicate_num):
                for s in split_range(r, n, p == ">"):
                    if r == (2380, 2381):
                        print("x", s)
                    if p == ">" and s[1] <= n:
                        reqs[-1].add(s)
                    if p == "<" and s[0] >= n:
                        reqs[-1].add(s)

                for s in split_range(prev, n, p == ">"):
                    if p == ">" and s[0] > n:
                        reqs[-1].add(s)
                    if p == "<" and s[1] < n:
                        reqs[-1].add(s)

            else:
                reqs[-1].add(prev)

        reqs[-1] = merge_ranges(reqs[-1])

    return sum(b - a + 1 for a, b in reqs[-1])


def test_part1() -> None:
    data = dedent(
        """
        acc = acc + 48 if acc < 460
        acc = 1538 - acc
        acc = 2109 - acc if acc > 1055
        acc = acc + 513
        acc = acc + -8 if acc > 1554
        acc = 3937 - acc
        acc = 4773 - acc if acc > 2385
        acc = acc + 1 if acc > 2380
        acc = 4765 - acc if acc < 2382
        acc = acc + -1 if acc < 2384
        acc = 4769 - acc if acc < 2385
        acc = acc + -359
        """
    )
    assert part1(parse(data), 2026) == 3545


def test_part2() -> None:
    data = dedent(
        """
        acc = acc + 48 if acc < 460
        acc = 1538 - acc
        acc = 2109 - acc if acc > 1055
        acc = acc + 513
        acc = acc + -8 if acc > 1554
        acc = 3937 - acc
        acc = 4773 - acc if acc > 2385
        acc = acc + 1 if acc > 2380
        acc = 4765 - acc if acc < 2382
        acc = acc + -1 if acc < 2384
        acc = 4769 - acc if acc < 2385
        acc = acc + -359
        """
    ).strip()
    assert part2(parse(data), 2026) == 40


if __name__ == "__main__":
    print(part1(parse(read_data()), 2026))
    print(part2(parse(read_data()), 2026))
