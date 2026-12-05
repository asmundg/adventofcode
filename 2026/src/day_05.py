"""Day 05: Rythmic Factory

Time to break out the regex! Part 1 can be solved by just computing
all possible inputs. Part 2 modifies this into a BFS where we just
need to find all possible numbers we can get to. Since the order of
button presses to get there doesn't matter, we only need to track
numbers we've seen and then try applying the available buttons on top
of them.

"""

import os
import re
from itertools import product
from textwrap import dedent
from typing import Callable


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


def parse(data: str) -> list[Callable[[str], str]]:
    ops: list[Callable[[str], str]] = []
    for op in data.strip().split():
        if m := re.fullmatch(r"\[([0-9]+)]", op):
            ops.append(lambda x, m=m: x + m[1] if x != "0" else m[1])
        elif m := re.fullmatch(r"\[\*([0-9]+)\]", op):
            ops.append(lambda x, m=m: str(int(x) * int(m[1])))
        elif m := re.fullmatch(r"\[/([0-9]+)\]", op):
            ops.append(lambda x, m=m: str(int(x) // int(m[1])))
        elif m := re.fullmatch(r"\[([0-9]+)->([0-9]+)\]", op):
            ops.append(lambda x, m=m: x.replace(m[1], m[2]))
        elif m := re.fullmatch(r"\[oct]", op):
            ops.append(lambda x, m=m: oct(int(x))[2:])
        elif m := re.fullmatch(r"\[bksp\]", op):
            ops.append(lambda x, m=m: x[:-1] if len(x) > 1 else "0")
        else:
            assert False, op

    return ops


def part1(ops: list[Callable[[str], str]]) -> int:
    nums: set[int] = set()
    for n in range(3):
        for steps in product(ops, repeat=n + 1):
            num = "0"
            for step in steps:
                num = step(num)
            nums.add(int(num))

    return sum(nums)


def part2(ops: list[Callable[[str], str]]) -> int:
    nums: set[str] = set(["0"])
    search: set[str] = set(["0"])
    while search:
        num = search.pop()
        for op in ops:
            new_num = op(num)
            if len(new_num) <= 4 and new_num not in nums:
                nums.add(new_num)
                search.add(new_num)

    return sum((int(num) for num in nums))


def test_part1() -> None:
    data = dedent(
        """
        [9] [*9] [/2] [1->9] [oct] [bksp]
        """
    ).strip()
    assert part1(parse(data)) == 4268


def test_part2() -> None:
    data = dedent(
        """
        [9] [*9] [/2] [1->9] [oct] [bksp]
        """
    ).strip()

    assert part2(parse(data)) == 35332647


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
