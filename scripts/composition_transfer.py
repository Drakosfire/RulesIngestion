"""One intervention: add owner relationships. Preserve every source and rejection."""

import json
import os
import sys
from pathlib import Path

from scripts import composition_study as study
from scripts.compose_cases import replay
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.compose import lower
from semantic_lifting.reviewed import canonical, digest, require, Review

HERE = study.HERE


def tree(root, paths):
    return digest(
        canonical(
            {str(p.relative_to(root)): digest(p.read_bytes()) for p in sorted(paths)}
        )
    )


def frozen(paths, om, engine):
    paths.update(
        controls=om / "Docs/Plans/RulesGraph/srd-composition.json",
        contract=om / "Research/preflight/srd-composition-transfer.md",
        runner=Path(__file__),
        program_set=Path(os.environ["CONTROL_OUTPUT"]),
        binary=Path(os.environ["COMPOSE_BIN"]),
    )
    for name in ("allocation", "life", "subscriptions"):
        paths[name] = Path(os.environ["BB"]) / (name + ".json")
    ri = study.ROOT
    snapshot = {k: digest(p.read_bytes()) for k, p in paths.items()}
    snapshot["compiler"] = tree(
        ri,
        [
            *ri.glob("semantic_lifting/**/*.py"),
            *ri.glob("scripts/*.py"),
            *ri.glob("mechanical_definitions/*.py"),
        ],
    )
    snapshot["rust"] = tree(
        engine,
        [*engine.glob("src/**/*.*"), engine / "Cargo.lock", engine / "Cargo.toml"],
    )
    return snapshot


def trial(g, k, units):
    try:
        return lower(g, k, units), ""
    except KeyError as err:
        if k in study.CONTROLS:
            raise
        return None, "missing typed field " + str(err)
    except Review as err:
        return None, str(err)


def compare(paths, patch):
    current, prior, rest = study.provenance(paths)
    base = json.loads(paths["controls"].read_bytes())
    original, counts = study.qualify(paths, base)
    require(canonical(original) == paths["program_set"].read_bytes(), "control drift")
    counts["replays"] = replay(original["controls"])
    raw, units = study.source(paths)
    parent = study.add_roles(raw, base, paths["archive"])
    before = indexed(parent)
    roots = sorted(current)
    owners = {o for k in rest for o in before.links(k, "has_rule")}
    require(
        set(patch["semantics"]) == owners
        and all("recipient" in v for v in patch["semantics"].values()),
        "incomplete treatment",
    )
    candidate = study.add_roles(parent, patch, paths["archive"])
    after = indexed(candidate)
    names = {k: f"opaque_{i}" for i, k in enumerate(sorted(set(roots) | owners))}
    alternate = indexed(renamed(candidate, names))
    records = []
    proposals = {}
    for k in roots:
        old, error = trial(before, k, units)
        new, reason = trial(after, k, units)
        if k not in rest:
            require(old == new and reason == error, "spillover " + k)
        if k in study.CONTROLS:
            require(
                canonical(new) == canonical(original["controls"][k]), "lost control"
            )
        if k not in rest:
            continue
        own = sorted(before.links(k, "has_rule"))
        require(
            own and not old and all(before.links(o, "supported_by") for o in own),
            "ownership " + k,
        )
        alias, _ = trial(alternate, names[k], units)
        require(bool(alias) == bool(new), "opaque drift")
        if new:
            require(alias["program"] == new["program"], "identity-dependent result")
            proposals[k] = new
        records.append(
            dict(
                spell=k,
                owners=" ".join(own),
                before=error,
                after=reason,
                outcome="requires replay" if new else "held",
                opaque="constructed" if alias else "held",
            )
        )
    require(len(records) == 36 and len(prior) == 46, "population")
    counts.update(attempted=len(records), owners=len(owners), compiled=len(proposals))
    return dict(
        records=records, proposals=proposals, patch=digest(canonical(patch))
    ), counts


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    engine = Path(os.environ["RE"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = study.inputs(om, Path(sys.argv[1]), Path(sys.argv[2]))
    pin = frozen(paths, om, engine)
    record = {}

    def construct():
        patch = gate.load(Path(sys.argv[3]))
        result, measurements = compare(paths, patch)
        require(
            pin == frozen(paths, om, engine) and gate.load(Path(sys.argv[3])) == patch,
            "drift",
        )
        record.update(result)
        return measurements

    with gate.experiment(
        "srd-composition-transfer",
        HERE / "transfer.json",
        paths["archive"],
        {"portfolio": "ac", "composition": "controls", "relationships": "candidates"},
        pin,
        check=len(sys.argv) == 3,
        construct=construct,
    ) as receipt:
        if receipt:
            with Path(sys.argv[4]).open("xb") as f:
                f.write(canonical(record))
            print(
                receipt.stem,
                json.loads(receipt.read_bytes())["measurements"],
                record["patch"],
            )


if __name__ == "__main__":
    main()
