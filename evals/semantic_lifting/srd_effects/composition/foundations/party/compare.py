"""Gated read-only comparison. See README for inputs and controls."""

import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import gate
from semantic_lifting.gold_space import read_gold

from builds import PARTY
from sheets import check, derive, validate

HERE = Path(__file__).resolve().parent
RI = HERE.parents[5]
ENGINE = Path(os.environ["RE"]).resolve()
HOST = Path(os.environ["BU"]).resolve()
SVC = HOST / "apps/live_control_server/services"
BUNDLE = SVC / "attack_bundle"
BOOK = Path(os.environ["SRD"])
GOLD = Path(os.environ["IT"]) / "transfer17.gold"
CAT = HERE.parents[2] / "catalog.csv"
STANDARD = BUNDLE / "standard.json"


def freeze():
    def tree(repo, area):
        def git(*args):
            return subprocess.check_output(
                ["git", "-C", repo, *args], text=True
            ).strip()

        check(not git("status", "--porcelain", "--", area), f"dirty input {area}")
        return git("rev-parse", "HEAD:" + area)

    return dict(
        gold=gate.digest(GOLD),
        srd=gate.digest(BOOK),
        catalog=gate.digest(CAT),
        compiler=tree(RI, "semantic_lifting"),
        engine=tree(ENGINE, "src"),
        buddy=tree(HOST, "apps"),
        standard=gate.digest(STANDARD),
    )


def source():
    raw = subprocess.check_output(["pdftotext", "-raw", BOOK, "-"]).decode()
    book = [""] + [
        " ".join(p.replace("-\n", "").replace("\u200b", "").split())
        for p in raw.split("\f")
    ]
    with CAT.open() as f:
        rows = list(csv.DictReader(f))
    byid = {r["id"]: r for r in rows}
    check(len(byid) == len(rows), "ambiguous catalog id")
    spells = {r["name"].replace(" ", "_"): r for r in rows if r["kind"] == "spell"}
    check(len(spells) == 339, "spell index")
    return book, byid, spells


def printed(book, row):
    pages = list(map(int, row["pdf_pages"].split("|")))
    text = " ".join(book[p] for p in pages)
    text = re.sub("System Reference Document 5.2.1 [0-9]+ ", "", text)
    text = " ".join(text.split())
    pattern = (
        re.escape(row["name"])
        + r" (?:Level 1 \w+|\w+ Cantrip) \([^)]+\) Casting Time: (.+?) Range: (.+?) Components?: (.+?) Duration:"
    )
    match = re.search(pattern, text)
    check(match, "missing spell header " + row["name"])
    row["time"], row["range"], row["components"] = match.groups()
    check(max(map(len, match.groups())) < 180, row["name"])


def build():
    book, rows, spells = source()
    from builds import TRAITS

    chosen = {
        x
        for b in PARTY
        for x in (b.cantrips + " " + b.prepared + " " + b.extra).split()
    }
    chosen.update(
        x for _, can, prep in TRAITS.values() for x in (can + " " + prep).split()
    )
    chosen.add("Hunter’s_Mark")
    for key in sorted(chosen):
        printed(book, spells[key])
    sheets = [derive(b, book, spells) for b in PARTY]
    validate(sheets)
    return sheets, rows, spells, book


def compile_menu():
    # Reuse the prior study's construction function under this registration.
    sys.path.insert(0, str(HERE.parent))
    import study as baseline

    paths = dict(
        gold=GOLD,
        equipment=BUNDLE / "items.json",
        economy=BUNDLE / "economy.json",
        grants=HERE.parents[1] / "activated/projection/transfer-programs.json",
    )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "menu"
        counts = baseline.construct(path, paths)
        check(
            gate.load(path.with_suffix(".proof"))
            == gate.load(HERE.parent / "control-proof.json"),
            "menu proof drift",
        )
        check(path.read_bytes() == STANDARD.read_bytes(), "Buddy program drift")
    return counts


def probe(sheets):
    raw = subprocess.check_output(
        [sys.executable, "-P", HERE / "probe.py"],
        cwd=HOST,
        input=json.dumps(sheets).encode(),
        env=dict(
            os.environ, PYTHONPATH=os.pathsep.join([str(HOST), str(HOST / "src")])
        ),
    )
    return json.loads(raw)


def run(out):
    sheets, rows, spells, book = build()
    counts = compile_menu()
    observations = probe(sheets)
    graph, _ = read_gold(GOLD.read_bytes(), gate.digest(GOLD))
    from review import audit

    return audit(out, sheets, rows, spells, graph, counts, observations, book)


if __name__ == "__main__":
    with gate.experiment(
        "h4-character-obligations",
        HERE / "plan.json",
        HERE.parent / "control-proof.json",
        dict(scope="party"),
        freeze(),
        construct=lambda: run(Path(sys.argv[1])),
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])
