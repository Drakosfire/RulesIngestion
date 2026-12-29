"""Exercise the frozen worker with the generated SRD and independent crew bundles."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(worker, bundle, artifacts):
    for name in ["funding", "crew"]:
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(bundle, root, dirs_exist_ok=True)
            p = Path(root) / "funding.json"
            shutil.copyfile(artifacts / (name + ".json"), p)
            port = json.loads(p.read_text())["program"]["ports"]["funding"]
            choices = port["choices"]
            with subprocess.Popen(
                [worker, root, "--stdio"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            ) as proc:

                def ask(sources, balances, **kw):
                    print(
                        json.dumps(
                            dict(funding=dict(sources=sources, balances=balances, **kw))
                        ),
                        file=proc.stdin,
                        flush=True,
                    )
                    return json.loads(proc.stdout.readline())

                def price(pool, units=1):
                    (key,) = [
                        k
                        for k, c in choices.items()
                        if c["pool"] == pool and c["units"] == units
                    ]
                    return key

                if name == "crew":
                    left = ask(["deck"], {"crew": 3}, choice=price("crew", 2))[
                        "changes"
                    ]
                    assert left == dict(crew=1)
                    left = ask(["mate"], left, choice=price("crew"))["changes"]
                    assert left == dict(crew=0)
                    assert ask(["deck"], left, occurrence="scene")["changes"] == dict(
                        crew=1
                    )
                else:
                    line = "gnome_forest"
                    fern = ["druid_druidic", line]
                    full = {line: 2, "slot:1": 2}
                    offers = ask(fern, full)["offers"]
                    assert (
                        len(offers) == 3
                        and len(offers[price("slot:1")]["sources"]) == 2
                    )
                    for account in full:
                        assert ask(fern, full, choice=price(account))["changes"] == {
                            account: 1
                        }
                    assert (
                        ask(fern[:1], {"slot:1": 2}, choice=price(line))["status"]
                        == "invalid"
                    )
                    ritual = price(None, 0)
                    assert ask(fern, full, choice=ritual)["status"] == "invalid"
                    assert not ask(fern, full, choice=ritual, elapsed=100)["changes"]
                    assert choices[ritual]["effect"]["route"]["recall_hours"] == 24
                    for pool, grant, args in [
                        (
                            "fighter_second_wind_uses",
                            "fighter_second_wind",
                            dict(hp=8, maximum=10, face=8),
                        ),
                        ("rage_uses", "rage_entry", dict(clear=True)),
                    ]:
                        assert (
                            ask([grant], {pool: 2}, choice=price(pool))["status"]
                            == "invalid"
                        )
                        result = ask([grant], {pool: 2}, choice=price(pool), **args)
                        assert result["changes"] == {pool: 1} and result["gain"] == (
                            2 if "face" in args else 0
                        )
                        for ev, n in [
                            ("finish_short_rest", 1),
                            ("finish_long_rest", 2),
                        ]:
                            assert ask([grant], {pool: 0}, occurrence=ev)[
                                "changes"
                            ] == {pool: n}
                proc.stdin.close()
                assert proc.wait(timeout=5) == 0
                print(name, "passed")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
