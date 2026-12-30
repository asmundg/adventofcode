"""Day 07: Lava Flows

Part 1 is a basic eval tree, since we can just recursively resolve
expressions until we hit a concrete coordinate and then roll back
up. This doesn't work for part 2, because we need to walk expressions
backwards and we get into some hairy situations where we only know
that some nodes are equidistant from some other nodes.

However, if we math out the equations for the coordinates, it turns
out that these relative positions are all constrained in ways that fix
them in space. Instead of actually figuring out the equations, once we
know that we're dealing with equations, we can just go to a logic
solver.

Mashing in all of the expressions into z3 works. Yay!

"""

import os
import re
from dataclasses import dataclass
from textwrap import dedent

import z3


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


@dataclass(frozen=True)
class Raw:
    node: str
    coord: tuple[int, int]


@dataclass(frozen=True)
class Between:
    node: str
    nodes: tuple[str, str]


@dataclass(frozen=True)
class Relative:
    node: str
    relative: str
    delta: tuple[int, int]


type Resolver = set[Raw | Between | Relative]


def parse(data: str) -> Resolver:
    resolver: Resolver = set()
    for line in data.strip().split("\n"):
        if m := re.fullmatch(r"([A-Z]+) is at ([0-9]+),([0-9]+)", line):
            resolver.add(Raw(m[1], (int(m[2]), int(m[3]))))
        elif m := re.fullmatch(r"([A-Z]+) is ([\+\-][0-9]+),([\+\-][0-9]+) from ([A-Z]+)", line):
            resolver.add(Relative(m[1], m[4], ((int(m[2]), int(m[3])))))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            resolver.add(Between(m[1], (m[2], m[3])))
        else:
            raise ValueError(line)

    return resolver


def part1(resolver: Resolver, target: str = "SHOVEL") -> str:
    lookup = {}
    solver = z3.Solver()
    for node in resolver:
        match node:
            case Raw(t, coord):
                if t not in lookup:
                    lookup[t] = z3.Real(f"{t}_x"), z3.Real(f"{t}_y")
                for xy in (0, 1):
                    solver.add(lookup[t][xy] == coord[xy])

            case Between(t, (dep_a, dep_b)):
                for n in [t, dep_a, dep_b]:
                    if n not in lookup:
                        lookup[n] = z3.Real(f"{n}_x"), z3.Real(f"{n}_y")

                for xy in (0, 1):
                    solver.add(lookup[t][xy] - lookup[dep_a][xy] == lookup[dep_b][xy] - lookup[t][xy])

            case Relative(t, node, delta):
                for n in [t, node]:
                    if n not in lookup:
                        lookup[n] = z3.Real(f"{n}_x"), z3.Real(f"{n}_y")

                for xy in (0, 1):
                    solver.add(lookup[t][xy] == lookup[node][xy] + delta[xy])

    assert solver.check() == z3.sat
    m = solver.model()
    x = m[lookup[target][0]]
    y = m[lookup[target][1]]
    assert isinstance(x, z3.RatNumRef) and isinstance(y, z3.RatNumRef)
    return ",".join((str(x.as_long()), str(y.as_long())))


def part2(resolver: Resolver) -> str:
    return part1(resolver, "X")


def test_part1() -> None:
    data = dedent(
        """
        A is at 10606,13707
        B is +17,-161 from A
        C is -91,+60 from D
        E is at 10379,13888
        G is +0,-0 from H
        SHOVEL is between F and C
        F is at 9960,13817
        D is between E and B
        """
    ).strip()
    assert part1(parse(data)) == "10185,13797"


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
