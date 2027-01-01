"""Preserve earlier worker traces while qualifying actual selections and checks."""

from pathlib import Path
import os
import sys
import shutil
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_option_contributions import compile_contributions
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_mastery_worker.study import engine, host
from ..rank_option_worker.study import readers, freeze as earlier, here as predecessor
from ..rank_entry_worker.study import worker_replay
from ..graph_composition.study import check_programs
from semantic_lifting.rank_free_changes import compile_free_changes
from hashlib import sha256
import subprocess, re

here = Path(__file__).resolve().parent
original = Path(os.environ["OWTRACE"])


def freeze():
    pins = earlier()
    # The active set reader changes. Keep the predecessor as a separate input.
    pins["set_check"] = sha256(
        subprocess.check_output(
            [
                "git",
                "show",
                "c0fdf1b381795556afe1b54bb3a7c31f4020c3fc:src/bin/attacks/revisions.rs",
            ],
            cwd=engine,
        )
    ).hexdigest()
    return dict(
        pins,
        worker_observed=gate.digest(Path(os.environ["OWTRACE"]) / "observed.json"),
        worker_host=gate.digest(predecessor / "host.py"),
        policy_compiler=gate.digest("semantic_lifting/rank_free_changes.py"),
        option_index=gate.digest(os.environ["ORINDEX"]),
    )


def scope(g, u, pins):
    require(
        digest(canonical(compile_free_changes(g))) == pins["free_program"],
        "change policy drift",
    )
    options = compile_contributions(g, u)["ports"]["option_contributions"]["effects"]
    owners = {effect["track"] for effect in options.values() if effect.get("allowance")}
    text = subprocess.check_output(
        ["pdftotext", "-f", "26", "-l", "81", "-raw", os.environ["SRD"], "-"], text=True
    )
    clauses = re.findall(
        r"Whenever you gain a (\w+) level, you can replace one of your cantrips with another cantrip of your choice from the (\w+) spell list\.",
        " ".join(text.replace("-\n", "").split()),
    )
    eligible = {left.lower() for left, right in clauses if left == right}
    links = [
        e
        for e in g.edges
        if e["predicate"] == "selection_free_change" and e["subject"] in owners
    ]
    require(
        owners == {"cleric", "druid"}
        and owners <= eligible
        and len(links) == len(owners)
        and all(
            e["event"] == "advance"
            and "replace_source" not in g.nodes[e["object"]]["mechanics"]
            for e in links
        ),
        "scope mismatch",
    )


def run(out):
    pins = freeze()

    def construct():
        require(
            __debug__
            and not os.getenv("PYTHONOPTIMIZE")
            and gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["adapter"],
            "frozen host",
        )
        before = readers()
        g, u = read_gold(Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"])
        require(
            digest(canonical(compile_contributions(g, u)))
            == pins["option_program"]
            == gate.load(here.parent / "rank_option_contributions/summary.json")[
                "program"
            ],
            "option drift",
        )
        scope(g, u, pins)
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        out.mkdir()
        for name in ("book.json", "expected.json", "oracle.json", "mastery.json"):
            shutil.copyfile(original / name, out / name)
        result = worker_replay(
            out,
            engine,
            out.parent / "mixed-history-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        prior = result.pop("legacy")
        require(
            prior == gate.load(original / "observed.json"),
            "earlier observations changed",
        )
        stats = result["stats"]
        stats.update(prior=len(rows))
        require(
            stats
            == dict(
                prior=174,
                ranks=40,
                members=360,
                advances=38,
                refreshes=40,
                growth=4,
                mixed=380,
                allowed=1044,
                over=1966,
                refused=1396,
            ),
            stats,
        )
        require(before == readers() and pins == freeze(), "input drift")
        result.update(legacy=prior["trace"], readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-option-revisions",
        here / "plan.json",
        predecessor / "summary.json",
        dict(construction="option_revisions"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
