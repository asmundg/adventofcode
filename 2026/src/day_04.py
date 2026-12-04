"""Day 04: Perilous Pier

Trap puzzle! This looks a whole lot like a BFS search, where you
incrementally construct instruction prefixes and prune ones that don't
match the target. This works for part1, but is slow, and completely
explodes on part2.

The trick is realizing that the repeating pattern introduces some hard
constraints that means we don't need to blindly grow
prefixes. Instead, for any given instruction, it needs to match the
entire target when repeated. This means we can trivially check whether
there exists an instruction _of a given length_ which would line up
with the output.

E.g. for a target of length 9, an instruction of length 3 exists if
the (0,2), (3,6), (6,8) substrings have the same characters in their
first, second and third positions, ignoring question marks. We don't
actually need to find a concrete instruction, only the shortest
possible instruction length. So we just run this test for incrementing
slice lengths until we find one that matches.

"""

import os
from math import ceil
from textwrap import dedent


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


def parse(data: str) -> list[str]:
    return data.strip().split("\n")


def solve(target) -> int:
    slice_size = 1
    padded = target + "?" * len(target)
    while slice_size <= len(target):
        slices = ceil(len(target) / slice_size)
        for offset in range(slice_size):
            chars = {c for s in range(slices) for c in padded[s * slice_size + offset] if c != "?"}
            if len(chars) > 1:
                break
        else:
            return slice_size

        slice_size += 1

    assert False


def part1(lines: list[str]) -> int:
    return sum(solve(line) for line in lines)


def part2(lines: list[str]) -> int:
    return part1(["".join(lines)])


def test_part1() -> None:
    data = dedent(
        """
        rgbrgbrgbr
        ?rv
        o??v???y
        ??bg?v??
        ??b?????
        ???
        """
    ).strip()
    assert solve("rgbrgbrgbr") == 3
    assert solve("?rv") == 2
    assert solve("o??v???y") == 5
    assert solve("??bg?v??") == 4
    assert solve("??b?????") == 1
    assert solve("???") == 1
    assert solve("yo??v") == 5
    assert part1(parse(data)) == 16


def test_part2() -> None:
    data = dedent(
        """
        rro??
        ?g
        ?g???
        ??r?????
        ??g?
        ??
        yy?v?o
        ???v
        b?g??
        ?y??v?or
        ????r?o
        ??
        ?????
        ?r??v?r
        """
    ).strip()

    assert part2(parse(data)) == 16


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
