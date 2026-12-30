"""Independent printed expectations. Definition names here are test cases only."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import json
import os
import subprocess
import sys
from apps.live_control_server.services import attack_worker as w


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def run(out):
    w.BUNDLE = out / "bundle"
    data = json.loads((out / "reference.json").read_bytes())
    classes = sorted(data["choices"])
    stats = Counter()
    events = Counter()
    trace = sha256()
    axes = {
        s[:3].upper(): s
        for s in "strength dexterity constitution intelligence wisdom charisma".split()
    }
    scores = dict(zip(axes.values(), [18, 16, 14, 12, 10, 8], strict=True))
    skills = set(data["axes"])
    academia = {
        "skill_" + s
        for s in "arcana history investigation medicine nature religion".split()
    }
    invalid = {"status": "invalid"}

    def ask(q):
        result = w.ask(dict(training_grants=q))
        trace.update(canonical([q, result]))
        return result

    def deny(q):
        assert ask(q) == invalid, q
        stats["refused"] += 1

    def draft(order, branches=()):
        first = order[0]
        menu = data["choices"][first]
        core = dict(
            owner=first,
            domain="sage_origin",
            selected=menu["allowed"][: menu["count"]],
            scores=scores,
        )
        q = dict(core=core, level=len(order), chosen=[], electives=[])
        if len(set(order)) > 1:
            q["path"] = dict(
                order=order,
                ranks=sorted(Counter(order).items()),
                branches=sorted(branches),
            )
        return q

    before = ask(draft(["fighter"]))
    assert "baseline" in before
    deny(draft(["fighter", "rogue"]))
    w.stop()
    path = w.BUNDLE / "joining.json"
    raw = Path(os.environ["JTPROGRAM"]).read_bytes()
    path.write_bytes(raw + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(w.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert bad.returncode and b"joining bundle mismatch" in bad.stderr
    path.write_bytes(raw)
    assert ask(draft(["fighter"])) == before

    def check(order, kind, branches=(), elective=False, inspect=False):
        q = draft(order, branches)
        stats[kind] += 1
        baseline = q["core"]
        first = order[0]
        fixed = data["fixed"][baseline["domain"]]
        selected = baseline["selected"]
        known = set(fixed) | set(selected)
        expertise = set()
        history = []
        ranks = Counter()
        if elective:
            q["electives"] = [["feat_skilled", i, str(i)] for i in (1, 3)]

        def pick(
            key, level, count, allowed, upgrade=False, automatic=False, witness=""
        ):
            token = [key, level, witness]
            if upgrade:
                allowed = (set(allowed) & known) - expertise
            if not automatic and (inspect or len(allowed) < count):
                reply = ask(q)
                assert set(reply) == {"next"}, (q, reply)
                menu = reply["next"]
                assert (
                    menu["id"] == token
                    and menu["count"] == count
                    and menu["allowed"] == sorted(allowed)
                    and menu["insufficient"] == (len(allowed) < count)
                ), (q, reply, token, sorted(allowed))
            if len(allowed) < count:
                events["insufficient"] += 1
                return False

            def priority(k):
                return (k in known, k in academia if upgrade else k not in academia, k)

            values = sorted(sorted(allowed, key=priority)[:count])
            (expertise if upgrade else known).update(values)
            history.append([token, values])
            if not automatic:
                q["chosen"].append([token, values])
            else:
                events["fixed"] += 1
            return True

        for at, track in enumerate(order, 1):
            ranks[track] += 1
            rank = ranks[track]
            if elective and at in (1, 3):
                assert pick(
                    "feat_skilled",
                    at,
                    3,
                    skills | data["tools"].keys(),
                    witness=str(at),
                )
            if rank == 1 and at > 1:
                for key, allowed, automatic in data["entries"][track]:
                    assert pick(key, at, 1, allowed, automatic=automatic)
            if track == "barbarian" and rank == 3:
                assert pick(
                    "barb_primal_skill", at, 1, data["choices"][track]["allowed"]
                )
            if (
                track == "bard"
                and rank == 3
                and dict(branches).get(track) == "college_of_lore"
            ):
                assert pick("lore_bonus_proficiencies", at, 3, skills)
            requirements = {
                ("rogue", 1): ("rogue_expertise", 2),
                ("rogue", 6): ("rogue_expertise", 2),
                ("bard", 2): ("bard_expertise", 2),
                ("bard", 9): ("bard_expertise", 2),
                ("wizard", 2): ("wizard_scholar", 1),
                ("ranger", 2): ("ranger_deft_expertise", 1),
                ("ranger", 9): ("ranger_expertise", 2),
            }
            if (track, rank) in requirements:
                key, n = requirements[track, rank]
                if not pick(
                    key, at, n, academia if track == "wizard" else skills, upgrade=True
                ):
                    return q
        bonus = 2 + (len(order) - 1) // 4
        rows = {}
        for key, (name, short) in data["axes"].items():
            src = []
            if key in fixed:
                src.append(baseline["domain"])
            if key in selected:
                src.append(data["choices"][first]["source"])
            scale = 2 if key in expertise else int(key in known)
            rows[key] = dict(
                label=name,
                axis=axes[short],
                sources=src,
                scale=scale,
                value=(scores[axes[short]] - 10) // 2 + bonus * scale,
            )
        pending = any(v >= 3 and k not in dict(branches) for k, v in ranks.items())
        result = ask(q)
        expected = dict(awards=history, pending_branch=pending, baseline=rows)
        assert result == expected, (q, result, expected)
        events["resolved"] += 1
        return q

    rogue = check(["fighter", "rogue", "fighter", "rogue"], "controls", inspect=True)
    bard = check(
        ["fighter", "bard", "fighter", "bard", "bard"],
        "controls",
        [("bard", "college_of_lore")],
        inspect=True,
    )
    path = rogue["path"]
    history = rogue["chosen"]
    for edit in [
        dict(path=None),
        dict(branch="champion"),
        dict(path=dict(path, order=["fighter"] * 4)),
        dict(path=dict(path, order=["rogue", "fighter"] * 2)),
        dict(level=5),
        dict(path=dict(path, branches=[["rogue", "thief"]])),
        dict(path=dict(path, ranks=[("bad", 2), ("fighter", 2)])),
        dict(chosen=history * 2),
        dict(chosen=history[1:]),
        dict(
            chosen=history
            + [[["rogue_multiclass/tools", 2, ""], ["equipment_tool_thieves_tools"]]]
        ),
        dict(chosen=[[["unknown", 2, ""], ["skill_stealth"]]]),
        dict(chosen=[[["rogue_multiclass/skill", 4, ""], ["skill_stealth"]]]),
        dict(chosen=[[["rogue_multiclass/skill", 2, ""], ["skill_arcana"]]]),
        dict(path=dict(path, order=["fighter", "fighter", "rogue", "rogue"])),
    ]:
        deny(dict(rogue, **edit))
    deny(dict(bard, path=dict(bard["path"], branches=[])))
    check(
        ["fighter", "wizard", "fighter", "wizard"],
        "electives",
        elective=True,
        inspect=True,
    )
    # The earlier expertise menu must exclude a skill supplied by a later entry.
    early = draft(["fighter", "rogue", "ranger"])
    later = early["core"]["selected"]
    assert "skill_survival" not in later
    early["chosen"] = [[["rogue_multiclass/skill", 2, ""], ["skill_stealth"]]]
    assert "skill_survival" not in ask(early)["next"]["allowed"]
    deny(
        dict(
            early,
            chosen=early["chosen"]
            + [[["rogue_expertise", 2, ""], ["skill_survival", "skill_stealth"]]],
        )
    )
    for k in classes:
        for n in range(1, 21):
            check([k] * n, "singles")
    for x, y in permutations(classes, 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                check([x] * i + [y] * j, "pairs")
        check([x, y] * 10, "returns", inspect=True)
    for x, y, z in permutations(classes, 3):
        check([x] * 3 + [y, x, z] + [y] * 3, "triples")
    stats["transfer"] = len(classes) - 2
    prior = ask(rogue)
    w.stop()
    assert ask(rogue) == prior
    w.stop()
    return dict(stats=dict(stats), events=dict(events), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
