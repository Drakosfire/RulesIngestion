"""Replay only the registered offline development comparison."""

import json, os, sys
from pathlib import Path
from semantic_lifting.casting import resolve
from zipfile import ZipFile
from scripts.sl11_inputs import paths, freeze, DOC
from scripts.sl11_source import build


def inputs(f, c):
    scores = {
        k: v + f["adjustments"].get(k, 0)
        for k, v in zip(
            "STR DEX CON INT WIS CHA".split(), f["base_scores"], strict=True
        )
    }
    return dict(
        scores=scores,
        level=f["level"],
        background=f["background"],
        **{"class": f["class"]},
        spellbook=c["spellbook"],
        prepared=c["wizard_preparation"],
        feat_choices=c["feat_choices"],
    )


def score(routes):
    return dict(
        invalid_wizard_choices=routes["class"].get("outside_book"),
        feat={"ready": "complete", "inactive": "complete"}.get(
            routes["feat"]["status"], routes["feat"]["status"]
        ),
        sleep_cast_options=[r["option"] for r in routes.values() if "option" in r],
    )


def controls(edges, sheet, baseline):
    checks = {}
    for name, r in baseline.items():
        if r["status"] != "ready":
            return {"dual_route": False}
    keys = {tuple(p["key"]) for r in baseline.values() for p in r["proof"]}
    for key in sorted(keys):
        for mode, replacement in [
            ("withdraw", []),
            ("conflict", edges[key] + [(None, "control", [])]),
        ]:
            trial = resolve({**edges, key: replacement}, sheet, "Sleep")
            checks[f"{mode} {key}"] = all(
                trial[name]["status"] == "unresolved"
                if any(tuple(p["key"]) == key for p in r["proof"])
                else trial[name] == r
                for name, r in baseline.items()
            )
    choice = sheet["feat_choices"]

    def change(**fields):
        return dict(sheet, feat_choices=dict(choice, **fields))

    alt = next(x for x in sheet["prepared"] if x != "Sleep")
    other = resolve(edges, change(spell=alt), alt)
    checks["alternative " + alt] = all(
        other[k].get("option") == dict(r["option"], spell=alt)
        for k, r in baseline.items()
    )
    changed = resolve(edges, change(ability="INT"), "Sleep")
    checks["ability"] = changed["class"] == baseline["class"] and changed["feat"].get(
        "option"
    ) == dict(baseline["feat"]["option"], ability="INT", dc=13)
    checks["list_only"] = all(
        "option" not in r
        for r in resolve(
            edges,
            sheet,
            next(x for x in sheet["spellbook"] if x not in sheet["prepared"]),
        ).values()
    )
    return checks


def main():
    sys.path.insert(0, os.environ["OM"])
    from Research.preflight import gate

    f = paths()
    state = {}
    with gate.experiment(
        "srd-sl11",
        DOC / "sl11.json",
        f["reference"],
        dict(source="native", resolver="automatic"),
        freeze(f),
        construct=lambda: build(f, state),
    ) as receipt:
        print(receipt.stem)
        edges = state["edges"]

        with ZipFile(f["reference"]) as z:
            fixture = json.loads(z.read("rules_graph/srd-mira-gold.json"))["fixture"]
        cases = fixture["cases"]
        sheets = {c["id"]: inputs(fixture, c) for c in cases}
        results = {k: resolve(edges, s, "Sleep") for k, s in sheets.items()}
        passed = {c["id"]: score(results[c["id"]]) == c["observed"] for c in cases}
        key = "both_sources"
        checks = controls(edges, sheets[key], results[key])
        report = dict(results=results, passed=passed, checks=checks)
        print(passed, len(checks), [k for k, v in checks.items() if not v])
        with Path(sys.argv[1]).open("x") as out:
            json.dump(report, out, sort_keys=True, indent=2)
        if len(passed) != 4 or not all(passed.values()) or not all(checks.values()):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
