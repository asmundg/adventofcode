"""Day 08: Word Pass

Part1 can be trivially solved by just following the instructions. Part
2 requires indexing into an extremely large string, which we obviously
can't hold in memory.

Since each extension step just extends the string though, we can work
backwards from an index after a given number of rounds. The index
transforms in a predictable way between iterations, so we can follow
each index down the string until it arrives in the seed block, which
gives us the character for that index.

This can probably be optimized a whole lot by bisecting the transform
stack instead of remapping the index for each extension round, since
the index doesn't move unless it was in the newly added extension. But
the current approach finishes in reasonable time, so Good Enough!

"""

import os
from dataclasses import dataclass
from textwrap import dedent


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


@dataclass(frozen=True)
class Config:
    seed: str
    start: int
    length: int


def parse(data: str) -> Config:
    seed, start, length = data.strip().split("\n")
    return Config(seed.split()[-1], int(start.split()[-1]), int(length.split()[-1]))


def part1(config: Config) -> str:
    extlen: list[int] = [0]

    def res(pos: int, stage: int) -> str:
        while stage > 0:
            after_end_prev = len(config.seed) + extlen[stage - 1]
            if pos < after_end_prev:
                # prev pos == pos
                pass
            else:
                pos = stage * 2 - 2 - (pos - after_end_prev)

            stage -= 1

        assert pos >= 0
        return config.seed[pos]

    rounds = 0
    while len(config.seed) + extlen[rounds] <= config.start + config.length:
        extlen.append(extlen[rounds] + rounds + 1)
        rounds += 1

    s = ""
    for i in range(config.length):
        s += res(config.start + i - 1, rounds)

    return s


def part2(config: Config) -> str:
    return part1(Config(config.seed, config.start + 100000000000000, config.length))


def test_part1() -> None:
    data = dedent(
        """
        Seed: abcde
        Password start: 60
        Password length: 8
        """
    ).strip()
    assert part1(parse(data)) == "dceacbed"


def test_part2() -> None:
    data = dedent(
        """
        Seed: abcde
        Password start: 60
        Password length: 8
        """
    ).strip()
    assert part2(parse(data)) == "edebcaac"


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
