"""Replay the installed worker. Use a disposable bundle, never an encounter."""

from pathlib import Path
import json
import sys
import shutil
import subprocess
import tempfile


def replay(worker, bundle, profile):
    with tempfile.TemporaryDirectory() as scratch:
        shutil.copytree(bundle, scratch, dirs_exist_ok=True)
        shutil.copyfile(profile, Path(scratch) / "funding.json")
        terms = json.loads(profile.read_bytes())["program"]["ports"]["funding"][
            "choices"
        ]

        def actor(k):
            return dict(
                actor=dict(scope="character", prone=False),
                state=dict(
                    target=k,
                    hp=24,
                    maximum=24,
                    temporary=0,
                    defenses=[],
                    adjustments=[],
                ),
            )

        facts = dict(
            actors={k: actor(k) for k in ["a", "b", "c"]},
            caster="a",
            cast="cast",
            target="b",
            visible=True,
            distance=60,
        )
        with subprocess.Popen(
            [worker, scratch, "--stdio"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        ) as p:

            def ask(query):
                print(json.dumps(dict(capability=query)), file=p.stdin, flush=True)
                line = p.stdout.readline()
                assert line, "worker refused profile"
                return json.loads(line)

            for pool in ["ranger_favored_enemy", "slot:1"]:
                (choice,) = [
                    k
                    for k, v in terms.items()
                    if v["pool"] == pool and "ranger_favored_enemy" in v["sources"]
                ]
                q = dict(
                    sources=["ranger_favored_enemy"],
                    balances={"slot:1": 2, "ranger_favored_enemy": 2},
                    choice=choice,
                    facts=facts,
                )
                for invalid in [
                    dict(facts=dict(facts, distance=91)),
                    dict(facts=dict(facts, visible=False)),
                    dict(sources=[]),
                    dict(balances={pool: 0}),
                ]:
                    assert ask(dict(q, **invalid))["status"] == "invalid"
                ans = ask(q)
                assert (
                    ans["effective_level"] == 1
                    and ans["changes"] == {pool: 1}
                    and ans["result"]["expiry"] == 600
                    and ans["result"]["grant"]["target"] == "b"
                ), ans

                def observe(e, **kw):
                    return ask(
                        dict(
                            choice=choice,
                            facts=dict(
                                facts,
                                event=dict(id="event", actor="a", **e),
                                **dict(dict(elapsed=1), **kw),
                            ),
                        )
                    )

                hit = dict(
                    kind="attack",
                    target="b",
                    delivery="weapon",
                    hit=True,
                    critical=False,
                    dice=[4],
                )
                out = observe(hit)
                assert out["result"]["damage"]["allocation"]["hp"] == 20, out
                mixed = observe(hit, base=dict(kind="Piercing", incoming=22))["result"][
                    "combined"
                ]
                assert (
                    mixed["allocation"]["taken"] == 26
                    and mixed["allocation"]["hp"] == 0
                    and mixed["allocation"]["excess"] == 2
                    and not mixed["life"]["dead"]
                )
                assert (
                    observe(dict(hit, critical=True, dice=[4, 5]))["result"]["damage"][
                        "allocation"
                    ]["hp"]
                    == 15
                )
                assert observe(dict(hit, target="c", dice=None))["status"] == "invalid"
                assert observe(hit, elapsed=600)["status"] == "invalid"
                check = dict(
                    kind="check",
                    finding="b",
                    skill="Wisdom (Survival)",
                    roll=dict(
                        advantage=False, disadvantage=False, modifier=3, faces=[4, 14]
                    ),
                )
                assert observe(check)["result"]["total"] == 17
                move = dict(
                    kind="activate",
                    target="c",
                    distance=20,
                    visible=True,
                    available=True,
                    owner="a",
                    can_act=True,
                    turn=1,
                    action="Bonus Action",
                )
                assert observe(move)["status"] == "invalid"
                result = observe(move, dropped=True)
                assert result["grant"]["target"] == "c" and "changes" not in result, (
                    result
                )
                assert not observe(dict(kind="focus_lost"))["active"]
            p.stdin.close()
            assert p.wait(timeout=5) == 0
            print("Both prices and subscription controls passed.")


if __name__ == "__main__":
    replay(*map(Path, sys.argv[1:]))
