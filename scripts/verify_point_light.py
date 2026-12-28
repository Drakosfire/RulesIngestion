"""Replay the independent observer through Buddy's exact release transport."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from semantic_lifting.point_light import GOLD, bands, observer, read_gold
from semantic_lifting.reviewed import canonical, require


def verify(gold, worker, bundle):
    graph, _ = read_gold(gold.read_bytes(), GOLD)
    policy = observer(graph)
    with TemporaryDirectory() as work:
        root = Path(work) / "bundle"
        shutil.copytree(bundle, root)
        file = root / "illumination.json"
        file.write_bytes(canonical(policy))
        actions = json.loads((root / "factory.json").read_bytes())["decision"]["routes"]
        dark, = [a for a in actions if a["id"] == "spell_darkvision"]
        step = dark["steps"][0]
        grant = dict(id="sense", recipient="pc", action=dark["id"],
                     program=step["program"], remaining_cycles=1)
        cases = []

        def source(key, inner, outer, feet, magic=False):
            if feet > inner + outer:
                return []
            return [dict(source=key, kind="Bright Light" if inner and feet <= inner
                         else "Dim Light", magical=magic)]

        def sample(sources, ambient, perceived=None, *, grants=(), distance=0,
                   suppression=False, sky="Darkness"):
            sight = dict(recipient="pc", distance_feet=distance, grants=grants)
            q = dict(sight=sight, ambient=sky, sources=sources, magical_darkness=suppression)
            cases.append((dict(illumination=q), ambient, perceived or ambient))

        dim = source("a", 0, 5, 5)
        sample(dim, "Dim Light")
        sample(source("a", 0, 5, 6), "Darkness")
        sample(dim, "Dim Light", "Bright Light", grants=[grant], distance=150)
        sample(dim, "Dim Light", grants=[grant], distance=151)
        sample(dim, "Dim Light", grants=[dict(grant, remaining_cycles=0)])
        sample(dim, "Darkness", suppression=True, grants=[grant])
        sample(source("a", 0, 5, 5, True), "Dim Light", suppression=True)
        sample(dim, "Bright Light", sky="Bright Light")
        sample(dim + dim, None)
        sample([], None, grants=[dict(grant, program="changed")])
        opened, lowered = bands(graph, "gear_hooded_lantern_light")
        for feet, band in [(30, "Bright Light"), (31, "Dim Light"),
                           (60, "Dim Light"), (61, "Darkness")]:
            sample(source("b", *opened, feet), band)
        sample(source("b", *lowered, 5), "Dim Light")
        sample(source("b", *lowered, 6), "Darkness")
        sample(dim + source("b", *opened, 5), "Bright Light")
        sample(dim, "Dim Light")
        sample([], "Darkness")

        args = [worker, root, "--stdio"]
        rows = subprocess.check_output(args, input=b"".join(
            canonical(q) + b"\n" for q, _, _ in cases)).splitlines()
        for (_, ambient, perceived), row in zip(cases, rows, strict=True):
            result = json.loads(row)
            if ambient is None:
                require("ambient" not in result, "invalid input accepted")
                continue
            require((result["ambient"], result["perceived"]) == (ambient, perceived), "bands")
            require(result["perception"] == (policy["perception"]
                    if perceived == "Dim Light" else None), "sight check")
        file.write_bytes(b"{}")
        require(subprocess.run(args, input=b"", capture_output=True).returncode != 0,
                "changed artifact accepted")
        print(len(cases), "samples passed, changed policy rejected")


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
