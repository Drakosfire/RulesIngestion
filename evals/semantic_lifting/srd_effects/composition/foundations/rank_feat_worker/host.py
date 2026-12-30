"""Independent SRD expectations. Compare the real installed request and reply pipe."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import os
import sys
import json
import subprocess
from apps.live_control_server.services import attack_worker as w


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


origins = {"feat_alert", "feat_skilled", "feat_savage_attacker", "magic_initiate"}
styles = {
    "feat_archery",
    "feat_defense",
    "feat_great_weapon_fighting",
    "feat_two_weapon_fighting",
}
general = {"feat_ability_score_improvement", "feat_grappler"}
boons = {
    "boon_combat_prowess",
    "boon_dimensional_travel",
    "boon_fate",
    "boon_irresistible_offense",
    "boon_night_spirit",
    "boon_spell_recall",
    "boon_truesight",
}
fixed = {
    "background_criminal": ("feat_alert", None),
    "sage_origin": ("magic_initiate", "Wizard"),
    "background_acolyte": ("magic_initiate", "Cleric"),
    "background_soldier": ("feat_savage_attacker", None),
}
casters = {"bard", "cleric", "druid", "paladin", "ranger", "sorcerer", "wizard"}
alternative = {"ranger": "ranger_druidic_warrior", "paladin": "paladin_blessed_warrior"}
classes = "fighter barbarian bard cleric druid monk paladin ranger rogue sorcerer warlock wizard".split()
repeat = "feat_ability_score_improvement"


def source(owner, rank):
    prefix = "barb" if owner == "barbarian" else owner
    if rank == 19:
        return prefix + "_epic_boon"
    if rank <= 2:
        return owner + "_fighting_style"
    if rank == 7:
        return "champion_additional_style"
    return prefix + (
        "_ability_feat"
        if owner in ("ranger", "rogue", "sorcerer", "warlock", "wizard")
        else "_feat"
    )


def request(owner="fighter", level=1, **override):
    return dict(
        dict(
            owner=owner,
            level=level,
            background="background_criminal",
            chosen=[],
            observations=[],
        ),
        **override,
    )


def run(out):
    w.BUNDLE = out / "bundle"
    trace = sha256()
    stats = Counter()
    scores = dict(
        strength=14,
        dexterity=16,
        constitution=12,
        intelligence=10,
        wisdom=8,
        charisma=18,
    )
    core = dict(
        owner="fighter",
        selected=["skill_athletics", "skill_insight"],
        domain="background_soldier",
        scores=scores,
    )
    old = [
        dict(rank_lookup=dict(ranks=[["fighter", 1]], total=1)),
        dict(starting_scores=dict(observations=[[1, 2, 3, 4]] * 6)),
        dict(starting_skills=core),
        dict(training_grants=dict(core=core, level=1, chosen=[], electives=[])),
    ]
    prior = [w.ask(q) for q in old]
    assert (
        prior[0]["bonus"] == 2
        and prior[1] == {"totals": [9] * 6}
        and all(len(v["baseline"]) == 18 for v in prior[2:])
    )
    invalid = {"status": "invalid"}
    assert w.ask(dict(elective_choices=request())) == invalid
    w.stop()
    profile = w.BUNDLE / "elections.json"
    raw = Path(os.environ["FTPROGRAM"]).read_bytes()
    profile.write_bytes(raw + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(w.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert bad.returncode and b"elections bundle mismatch" in bad.stderr
    profile.write_bytes(raw)
    assert [w.ask(q) for q in old] == prior
    stats["prior"] = len(old)

    def ask(q):
        answer = w.ask(dict(elective_choices=q))
        trace.update(canonical([q, answer]))
        return answer

    def reject(q):
        assert ask(q) == invalid, q
        stats["refused"] += 1

    seen = set()
    picked = set()
    variants = set()

    def verify(q, expected, at=None, missing=False, alt=None):
        result = ask(q)
        bg = q["background"]
        obtained = [[bg, 0, *fixed[bg]], *q["chosen"]]
        assert result.get("obtained") == obtained, (q, result)
        seen.update((k, i) for k, i, _, _ in obtained)
        if at is None:
            assert result == dict(obtained=obtained, complete=True)
            return
        row = result["next"]
        assert row["id"] == at and row["alternative"] == alt
        assert row["unresolved"] == (
            {"feat_grappler": dict(minimum=13, missing=["dexterity"])}
            if missing
            else {}
        )
        assert set(row["allowed"]) == expected, (q, row, expected)
        if missing:
            stats["unknown"] += 1
        stats["windows"] += 1
        for key, item in sorted(row["allowed"].items()):
            labels = set(item["variants"])
            need = (
                {"Cleric", "Wizard", "Druid"} - {v for _, _, _, v in obtained}
                if key == "magic_initiate"
                else set()
            )
            assert need == labels
            for label in sorted(labels) or [None]:
                proposal = [*at, key, label]
                result = ask(dict(q, chosen=[*q["chosen"], proposal]))
                assert result.get("obtained") == [*obtained, proposal], (
                    q,
                    proposal,
                    result,
                )
                stats["accepted"] += 1
                picked.add(key)
                if label:
                    variants.add(label)
        return row

    origin = ["human_versatile", 0]
    for bg, (key, variant) in fixed.items():
        q = request(background=bg, lineage="human")
        verify(q, origins - ({key} if not variant else set()), origin)
        reject(dict(q, chosen=[[*origin, key, variant]]))
        reject(dict(q, chosen=[[*origin, "feat_archery", None]]))
        selected = [[*origin, "feat_skilled", None]]
        verify(dict(q, chosen=selected), styles, ["fighter_fighting_style", 1])
        verify(
            dict(
                q,
                chosen=[*selected, ["fighter_fighting_style", 1, "feat_archery", None]],
            ),
            None,
        )
    for owner in classes:
        for level in range(1, 21):
            q = request(owner, level)
            if owner == "fighter" and level >= 3:
                q["branch"] = "champion"
            ranks = [4, 8, 12, 16, 19] + {
                "fighter": [1, 6, 7, 14],
                "rogue": [10],
                "ranger": [2],
                "paladin": [2],
            }.get(owner, [])
            held = {"feat_alert"}
            for rank in sorted(r for r in ranks if r <= level):
                at = [source(owner, rank), rank]
                if rank in [1, 2, 7]:
                    need = styles - held
                    alt = alternative.get(owner)
                    verify(q, need, at, alt=alt)
                    key = sorted(need)[0]
                    if alt:
                        alt_row = [*at, alt, None]
                        assert ask(dict(q, chosen=[alt_row]))["obtained"][-1] == alt_row
                        stats["alternatives"] += 1
                else:
                    need = origins | general
                    if owner in ("fighter", "paladin", "ranger"):
                        need |= styles
                    if rank == 19:
                        need |= boons
                        if owner not in casters:
                            need.remove("boon_spell_recall")
                    need -= held
                    q["observations"].append([rank, dict(strength=13)])
                    verify(q, need, at)
                    key = repeat
                q["chosen"].append([*at, key, None])
                if key != repeat:
                    held.add(key)
            verify(q, None)
            stats["ranks"] += 1
        if owner != "fighter":
            stats["transfer"] += 1

    wiz = request("wizard", 4, observations=[[4, dict(strength=12)]])
    at = ["wizard_ability_feat", 4]
    need = (origins | general) - {"feat_grappler", "feat_alert"}
    verify(wiz, need, at, True)
    for dex in [12, 13]:
        check = dict(wiz, observations=[[4, dict(strength=12, dexterity=dex)]])
        verify(check, need | ({"feat_grappler"} if dex >= 13 else set()), at)
    for key in [
        "feat_grappler",
        "feat_archery",
        "boon_spell_recall",
        "feat_alert",
        "unknown",
    ]:
        reject(dict(wiz, chosen=[[*at, key, None]]))
    reject(
        dict(
            wiz,
            level=8,
            observations=[[8, scores]],
            chosen=[[*at, "feat_grappler", None]],
        )
    )
    reject(dict(wiz, chosen=[[*at, "magic_initiate", None]]))
    reject(dict(wiz, chosen=[[*at, repeat, "Wizard"]]))
    reject(dict(wiz, chosen=[["wizard_ability_feat", 8, repeat, None]]))
    reject(dict(wiz, chosen=[[*at, repeat, None]] * 2))
    for obs in [
        [[4, scores], [4, scores]],
        [[1, scores]],
        [[4, {"other": 12}]],
        [[4, dict(strength=0)]],
        [[4, {}]],
    ]:
        reject(dict(wiz, observations=obs))

    all_lists = request(
        "wizard",
        8,
        background="sage_origin",
        lineage="human",
        chosen=[
            [*origin, "magic_initiate", "Druid"],
            [*at, "magic_initiate", "Cleric"],
        ],
    )
    exhausted = ask(all_lists)["next"]
    assert "magic_initiate" not in exhausted["allowed"]
    reject(
        dict(
            all_lists,
            chosen=[
                *all_lists["chosen"],
                ["wizard_ability_feat", 8, "magic_initiate", "Cleric"],
            ],
        )
    )
    pending = request(
        level=7,
        chosen=[
            ["fighter_fighting_style", 1, "feat_archery", None],
            ["fighter_feat", 4, repeat, None],
            ["fighter_feat", 6, repeat, None],
        ],
    )
    assert ask(pending)["pending_branch"] == 7
    reject(
        dict(
            pending,
            chosen=[
                *pending["chosen"],
                ["champion_additional_style", 7, "feat_defense", None],
            ],
        )
    )
    for change in [
        dict(owner="unknown"),
        dict(level=21),
        dict(level=0),
        dict(level=True),
        dict(lineage="unknown"),
        dict(background="unknown"),
        dict(branch="champion"),
        dict(stale=True),
    ]:
        reject(request(**change))
    assert w.ask(dict(elective_choices=wiz, **old[0])) == invalid
    stats.update(dict(awards=len(seen), candidates=len(picked), variants=len(variants)))
    w.stop()
    assert [w.ask(q) for q in old] == prior
    verify(wiz, need, at, True)
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    root = Path(sys.argv[1])
    (root / "observed.json").write_bytes(canonical(run(root)))
