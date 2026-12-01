"""Day 01: Dusty Shed

Of course this triggered my compulsive code golf instinct and I spent
an unreasonable amount of time trying to remember how groupby works
and forgetting about consuming iterators.

This is (at least logically) a nice little sort -> group -> sort
problem, where the first sort puts keys next to each other so we can
group them. We then sort by the lengths of the groups.

Of course this could also be done in a much simpler way using a
counting dictionary. But that would be boring.

"""

import os
from functools import reduce
from itertools import groupby
from operator import mul
from textwrap import dedent


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


def parse(data: str) -> list[int]:
    return [int(n) for n in data.split("\n")]


def grouping(nums: list[int]) -> list[int]:
    return [k for k, _ in sorted([(k, sum(1 for _ in g)) for k, g in groupby(sorted(nums))], key=lambda n: n[1])]


def part1(nums: list[int]) -> int:
    return reduce(mul, grouping(nums)[-3:], 1)


def part2(nums: list[int]) -> int:
    return reduce(mul, grouping(nums)[:3], 1)


def test_part1() -> None:
    data = dedent(
        """
        57
        57
        55
        57
        76
        78
        57
        45
        43
        78
        43
        76
        43
        78
        57
        45
        57
        76
        43
        43
        76
        """
    ).strip()
    assert part1(parse(data)) == 186276


def test_part2() -> None:
    data = dedent(
        """
        57
        57
        55
        57
        76
        78
        57
        45
        43
        78
        43
        76
        43
        78
        57
        45
        57
        76
        43
        43
        76
        """
    ).strip()
    assert part2(parse(data)) == 193050


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
