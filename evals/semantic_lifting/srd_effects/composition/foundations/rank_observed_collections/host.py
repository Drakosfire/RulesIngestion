"""Independent observation checks on the real revision reader and local worker."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
import sys
from application_state.player_sheets import Sheet, SpellRoster
from apps.live_control_server.services import spell_rosters as rosters, attack_worker


def run(out):
    windows = json.loads((out / "book.json").read_bytes())
    port = json.loads((attack_worker.BUNDLE / "progression.json").read_bytes())[
        "ports"
    ]["progression"]
    labels = port["selection"]["labels"]
    stats = Counter()
    trace = sha256()

    def verify(sheet, owner, observed):
        result = rosters.comparison(sheet)["spell_rosters"][owner]
        pick = sheet.spell_rosters[owner]
        assert result["prepared"] == sorted(labels[x] for x in pick.prepared)
        assert result["cantrips"] == sorted(labels[x] for x in pick.cantrips)
        assert result.get("unprepared", []) == sorted(
            labels[x] for x in set(observed) - set(pick.prepared)
        )
        trace.update(json.dumps([sheet.classes, result], sort_keys=True).encode())

    for key, src in sorted(port["selection"]["sources"].items()):
        for level in range(1, 21):
            sheet = Sheet(
                name="Local",
                classes=key.title() + " " + str(level),
                level=level,
                extraction="manual",
            )
            data = rosters.menu(sheet.classes, level)
            menu = data["sources"][key]
            free = [o["id"] for o in menu["options"] if not o["tier"]][
                : menu["cantrips"]
            ]
            options = [o["id"] for o in menu["options"] if o["tier"]]
            selected = options[: menu["prepared"]]
            pick = SpellRoster(
                program=data["program"],
                rank=level,
                cantrips=free,
                prepared=selected,
                collection=selected if menu["book"] else None,
            )
            sheet.spell_rosters = {key: pick}
            verify(sheet, key, selected)
            stats["legacy"] += 1

            def refuse(wrong):
                sheet.spell_rosters = {
                    key: pick.model_copy(update={"collection": wrong})
                }
                try:
                    rosters.comparison(sheet)
                except ValueError:
                    stats["invalid"] += 1
                else:
                    raise AssertionError((key, level, wrong))

            if not menu["book"]:
                refuse(selected)
                stats["other"] += 1
                continue
            assert key == "wizard" and sorted(options) == windows[level - 1]["domain"]
            stats.update(
                ranks=1, eligible=len(options), additional=len(options) - len(selected)
            )
            for wrong in (
                None,
                selected[:-1],
                options + selected,
                options + free[:1],
                options + ["missing"],
            ):
                refuse(wrong)
            for k in src["holds"]:
                refuse([*selected, k])
            higher = sorted(
                k
                for k, tier in src["options"].items()
                if tier > windows[level - 1]["ceiling"]
            )
            if higher:
                refuse([*selected, higher[0]])
            full = SpellRoster(**(pick.model_dump() | {"collection": options[::-1]}))
            sheet.spell_rosters = {key: full}
            verify(sheet, key, options)
            after = full.model_copy(update={"prepared": options[-len(selected) :]})
            sheet.spell_rosters = {key: after}
            verify(sheet, key, options)
            check = rosters.compare_change(
                SimpleNamespace(
                    classes=sheet.classes,
                    level=level,
                    owner=key,
                    before=full,
                    after=after,
                    moment="refresh",
                )
            )
            assert check["prepared"]["within_limit"] and check["prepared"][
                "removed"
            ] == len(selected)
            stats["changes"] += 1
            if level < 20:
                other = f"Cleric {20 - level}"
                for path in ((other, sheet.classes), (sheet.classes, other)):
                    verify(
                        sheet.model_copy(
                            update=dict(classes=" / ".join(path), level=20)
                        ),
                        key,
                        options,
                    )
                    stats["mixed"] += 1
    attack_worker.stop()
    assert (
        stats["legacy"] == 160 and stats["eligible"] == 2758 and stats["other"] == 140
    )
    assert stats["invalid"] == 296 and stats["changes"] == 20 and stats["mixed"] == 38
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    out = Path(sys.argv[1])
    (out / "observed.json").write_text(json.dumps(run(out), sort_keys=True))
