"""Only this scoring boundary opens the control graph and case inventory."""
import json
from zipfile import ZipFile

from scripts.run_srd_effects import MEMBERS, anonymize, load_slice, score
from semantic_lifting.automatic_facts import Facts
from semantic_lifting.automatic_slice import lower
from semantic_lifting.composition import Review
from semantic_lifting.srd_program import require


def qualify(index, candidate, archive, output, receipt, sha, compose):
    report = dict(receipt=receipt, candidate_sha256=sha, results={},
                  unresolved=candidate["reviewed"]["unresolved"])
    try:
        facts = Facts(candidate, index)
        if compose:
            local = set(index.select([candidate["start"]]).values())
            report["derived_priority"] = facts.derive_priority(local)
        graph = lower(facts)
        program, refs = graph.compile()
        anonymous, aliases = anonymize(program)
        report.update(refs={k: sorted(v) for k, v in refs.items()}, evidence=graph.evidence)
    except Review as error:
        report["blocked"] = str(error)
    with ZipFile(archive) as z:
        cases = json.loads(z.read("rules_graph/" + MEMBERS["cases"]))["cases"]
        require(len({c["id"] for c in cases}) == len(cases) == 14, "inventory")
        if "blocked" in report:
            report["unrun"] = [c["id"] for c in cases]
        else:
            control = load_slice(z)
            expected, _ = control.compile()
            report["differences"] = [k for k in vars(program) if getattr(program, k) != getattr(expected, k)]
            report["traits"] = [n["any_of"] for g in (graph, control) for n in g.nodes.values()
                                if n.get("outcome") == "automatic_success"]
            report["results"] = score(dict(program=program, anonymous=anonymous, aliases=aliases), cases)
    with output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
    print(report.get("blocked", report.get("differences")), len(report["results"]), "run")
    require("blocked" not in report, report.get("blocked", "preflight"))
    require(not report["differences"] and all(r["match"] and r["renamed"]
                                             for r in report["results"].values()), "replay drift")
