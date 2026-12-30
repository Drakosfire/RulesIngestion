"""Independent printed controls. No compiler or worker dependency."""

from collections import Counter
from itertools import permutations
import re
import subprocess
from semantic_lifting.reviewed import require


def read(book, page, heading):
    raw = subprocess.run(
        ["pdftotext", "-f", str(page), "-l", str(page), "-raw", book, "-"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    require(raw.count(heading) == 1, "printed heading")
    tail = " ".join(raw.split(heading)[1].split())
    values = {}
    for _ in range(4):
        m = re.match(r"([A-Za-z, ]+?) (\d+) \+ Con\. modifier ", tail)
        require(m, "unrecognized printed row")
        for t in m[1].replace(" or ", ", ").split(", "):
            name = t.strip(", ").lower()
            if not name:
                continue
            require(name not in values, "duplicate class")
            values[name] = int(m[2])
        tail = tail[m.end() :]
    return values


def printed(book):
    start = read(book, 22, "Class Hit Point Maximum")
    later = read(book, 23, "Class Hit Points per Level")
    require(start.keys() == later.keys() and len(start) == 12, "print coverage")
    return {k: (v, later[k]) for k, v in start.items()}


def cases(values):
    order = ["fighter", "wizard"] + sorted(values.keys() - {"fighter", "wizard"})

    def fixed(rows, score):
        pools = Counter()
        mod = (score - 10) // 2
        hp = 0
        for i, (key, n) in enumerate(rows):
            size, amount = values[key]
            pools[str(size)] += n
            hp += (size + mod if not i else 0) + (amount + mod) * (n if i else n - 1)
        return dict(pools=dict(pools), base=hp)

    for k in order:
        for n in range(1, 21):
            rows = [[k, n]]
            yield "single", rows, dict(first=k, score=14), fixed(rows, 14)
        size, later = values[k]
        rows = [[k, 2]]
        for score in range(1, 31):
            mod = (score - 10) // 2
            ref = fixed(rows, score)
            if later + mod < 1:
                ref.update(base=None, hold="fixed_below_minimum")
            yield "scores", rows, dict(first=k, score=score), ref
            for roll in range(1, size + 1):
                out = dict(pools={str(size): 2}, base=size + mod + max(1, roll + mod))
                yield (
                    "rolls",
                    rows,
                    dict(first=k, score=score, gains=[[k, [roll]]]),
                    out,
                )
    for a, b in permutations(sorted(order), 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                rows = [[a, i], [b, j]]
                yield "paired", rows, dict(first=a, score=14), fixed(rows, 14)
