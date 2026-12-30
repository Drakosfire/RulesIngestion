"""Compare rank-local selections through the installed adapter, without trusting the compiled offer list."""

from collections import Counter
from pathlib import Path
from itertools import combinations
from hashlib import sha256
import os
import sys
import json
import subprocess

from apps.live_control_server.services import attack_worker as w


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def run(out):
    w.BUNDLE = out / "bundle"
    trace = sha256()
    stats = Counter()
    data = json.loads((out / "reference.json").read_bytes())
    names = sorted(data["axes"])
    keys = {
        axis[:3].upper(): axis
        for axis in "strength dexterity constitution intelligence wisdom charisma".split()
    }
    scores = dict(zip(keys.values(), [18, 16, 14, 12, 10, 8], strict=True))

    def request(owner, level=1, **changes):
        table = data["choices"][owner]
        core = dict(
            owner=owner,
            domain="sage_origin",
            selected=table["allowed"][: table["count"]],
            scores=scores,
        )
        return dict(dict(core=core, level=level, chosen=[], electives=[]), **changes)

    first = request("fighter")
    old = [
        dict(rank_lookup=dict(ranks=[["fighter", 1]], total=1)),
        dict(starting_scores=dict(observations=[[1, 2, 3, 4]] * 6)),
        dict(starting_skills=first["core"]),
    ]
    prior = [w.ask(q) for q in old]
    assert (
        prior[0]["bonus"] == 2
        and prior[1] == {"totals": [9] * 6}
        and len(prior[2]["baseline"]) == 18
    )
    invalid = {"status": "invalid"}
    assert w.ask(dict(training_grants=first)) == invalid
    w.stop()
    profile = w.BUNDLE / "training_grants.json"
    raw = Path(os.environ["GKPROGRAM"]).read_bytes()
    profile.write_bytes(raw + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(w.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert bad.returncode and b"training grants bundle mismatch" in bad.stderr
    profile.write_bytes(raw)
    assert [w.ask(q) for q in old] == prior
    stats["prior"] = len(old)
    seen = set()

    def ask(q):
        answer = w.ask(dict(training_grants=q))
        trace.update(canonical([q, answer]))
        return answer

    def reject(q):
        assert ask(q) == invalid, q
        stats["refused"] += 1

    def trained(q):
        c = q["core"]
        return set(c["selected"]) | set(data["fixed"][c["domain"]])

    def verify(q, upgrades=(), branch=False):
        level = q["level"]
        base = q["core"]
        selected = base["selected"]
        fixed = data["fixed"][base["domain"]]
        bonus = 2 + (level - 1) // 4
        added = set()
        expert = set()
        for (k, rank, _), values in q["chosen"]:
            seen.add((k, rank if k != "feat_skilled" else 0))
            (expert if k in upgrades else added).update(values)
        rows = {}
        for key, (label, short) in data["axes"].items():
            src = []
            if key in fixed:
                src.append(base["domain"])
            if key in selected:
                src.append(data["choices"][base["owner"]]["source"])
            scale = 2 if key in expert else int(bool(src or key in added))
            rows[key] = dict(
                label=label,
                axis=keys[short],
                sources=src,
                scale=scale,
                value=(scores[keys[short]] - 10) // 2 + bonus * scale,
            )
        expected = dict(
            awards=q["chosen"], pending_branch=level >= 3 and not branch, baseline=rows
        )
        result = ask(q)
        assert expected == result, (q, result, expected)

    def pick(q, k, rank, count, domain, token=""):
        result = ask(q)
        assert set(result) == {"next"}, (q, result)
        option = result["next"]
        assert (
            option["id"] == [k, rank, token]
            and option["count"] == count
            and option["allowed"] == sorted(domain)
            and not option["insufficient"]
        ), (q, result, sorted(domain))
        chosen = sorted(domain)[:count]
        q["chosen"].append([option["id"], chosen])
        return set(chosen)

    # Development controls. A later elective must not qualify an earlier upgrade.
    rogue = "rogue_expertise"
    origin = request("rogue", 6, lineage="human")
    start = trained(origin)
    extra = pick(origin, "human_skillful", 0, 1, names)
    one = pick(origin, rogue, 1, 2, start | extra)
    pick(origin, rogue, 6, 2, (start | extra) - one)
    verify(origin, {rogue})
    reject(dict(origin, level=5))
    reject(dict(origin, chosen=origin["chosen"][:2] + [[[rogue, 6, ""], sorted(one)]]))
    later = request("rogue", 6, electives=[["feat_skilled", 4, "award"]])
    reject(dict(later, chosen=[[[rogue, 1, ""], ["skill_survival", "skill_stealth"]]]))
    for owner in sorted(data["choices"]):
        for level in range(1, 21):
            q = request(owner, level)
            known = trained(q)
            upgrades = set()
            if owner == "barbarian" and level >= 3:
                pick(q, "barb_primal_skill", 3, 1, data["choices"][owner]["allowed"])
            schedule = {
                "rogue": [(1, rogue, 2), (6, rogue, 2)],
                "bard": [(2, "bard_expertise", 2), (9, "bard_expertise", 2)],
                "ranger": [(2, "ranger_deft_expertise", 1), (9, "ranger_expertise", 2)],
                "wizard": [(2, "wizard_scholar", 1)],
            }
            if owner == "wizard":
                known &= {
                    "skill_" + s
                    for s in "arcana history investigation medicine nature religion".split()
                }
            for rank, key, count in schedule.get(owner, []):
                if rank <= level:
                    known -= pick(q, key, rank, count, known)
                    upgrades.add(key)
            verify(q, upgrades)
            stats["ranks"] += 1
    bard = request("bard", 9, branch="college_of_lore")
    prior_skills = trained(bard)
    up = pick(bard, "bard_expertise", 2, 2, prior_skills)
    extra = pick(bard, "lore_bonus_proficiencies", 3, 3, names)
    pick(bard, "bard_expertise", 9, 2, (prior_skills | extra) - up)
    verify(bard, {"bard_expertise"}, True)
    reject(dict(bard, branch=None))
    reject(dict(bard, branch="thief"))
    elf = request("fighter", lineage="elf")
    pick(
        elf,
        "elf_keen_senses",
        0,
        1,
        ["skill_insight", "skill_perception", "skill_survival"],
    )
    verify(elf)
    reject(dict(elf, lineage="human"))
    reject(dict(elf, chosen=[[elf["chosen"][0][0], ["skill_arcana"]]]))

    feat = "feat_skilled"
    token = [feat, 0, "origin"]
    all_keys = sorted([*names, *data["tools"]])
    probe = request("fighter", electives=[token])
    assert ask(probe)["next"]["allowed"] == all_keys
    known = trained(probe)
    for values in combinations(all_keys, 3):
        q = dict(probe, chosen=[[token, list(values)]])
        verify(q)
        stats["choices"] += 1
        stats["mixed"] += 0 < len(set(values) & set(names)) < 3
        stats["overlaps"] += bool(known.intersection(values))
    other = [feat, 4, "four"]
    repeated = request(
        "fighter",
        4,
        electives=[token, other],
        chosen=[[token, names[:3]], [other, names[3:6]]],
    )
    verify(repeated)
    reject(dict(repeated, electives=[token, token]))
    reject(dict(repeated, level=3))
    reject(dict(repeated, chosen=[repeated["chosen"][1]]))
    for picks in [names[:1], names[:4], [names[0]] * 3, ["unknown", *names[:2]]]:
        reject(dict(probe, chosen=[[token, picks]]))
    for override in [
        dict(level=0),
        dict(level=21),
        dict(level=True),
        dict(core=[]),
        dict(electives=[["other", 0, "a"]]),
        dict(electives=[[feat, 0, ""]]),
        dict(lineage="unknown"),
        dict(chosen=[[[rogue, 1, ""], names[:2]]]),
        dict(branch="college_of_lore"),
        dict(unearned=True),
    ]:
        reject(dict(first, **override))
    assert w.ask(dict(training_grants=first, **old[0])) == invalid
    stats["awards"] = len(seen)
    stats["transfer"] = len({k for k, _ in seen} - {rogue, "human_skillful"})
    w.stop()
    verify(origin, {rogue})
    assert [w.ask(q) for q in old] == prior
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    root = Path(sys.argv[1])
    (root / "observed.json").write_bytes(canonical(run(root)))
