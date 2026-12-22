"""SL10 offline diagnostic. Only the evaluation boundary opens reviewed data."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from extraction.native_evidence import construct
from semantic_lifting.automatic_source import Index
from semantic_lifting.occurrences import Registry
from semantic_lifting.roles import Roles
from scripts.sl10_inputs import DOC, PANELS, paths, freeze
from scripts.sl10_score import compare, totals, support, native_view, topology
from scripts.qualify_automatic import qualify
from scripts.sl8_stages import coverage
from scripts.run_srd_effects import load_slice, MEMBERS


def read(p):
    return json.loads(p.read_bytes())


def build(f, state):
    blobs = {
        k: f[k].read_bytes() for k in ("passages.json", "assembled.json", "auto.json")
    }
    index = Index(blobs)
    structure = read(f["structure.json"])
    native = construct(f["doc.json"], **read(f["document.json"]), structure=structure)
    reg = Registry(
        native,
        json.loads(blobs["assembled.json"])["records"],
        json.loads(blobs["auto.json"]),
        json.loads(blobs["passages.json"]),
        structure,
    )
    roles = Roles(reg)
    packets = {}
    for arm in ("L", "H"):
        data = [json.loads(line) for line in f[arm].read_text().splitlines()]
        packets[arm] = {p["id"]: set(p["ids"]) for p in data}
        assert len(packets[arm]) == len(data) == 113
    controls = {}
    for k in PANELS:
        name = read(f[k + "-packet"])["entry"]
        titles = read(f[k])["parsed"]["headings"]
        controls[k] = roles.assemble(name, titles)
    cells, rows = native_view(reg)
    state.update(
        cells=cells, rows=rows, reg=reg, packets=packets, index=index, controls=controls
    )
    return dict(
        bound=len(reg.bound),
        index=len(index.rows),
        roles=len(roles.types),
        native=len(reg.witnesses),
        automatic=len(reg.occurrences),
        packets=len(packets["H"]),
    )


def mira(z, tmp):
    # Only these reviewed, digest-pinned fixtures. Never execute an arbitrary ZIP.
    names = [
        "mira-fixture-probe.py",
        "mira-feat-fixture-probe.py",
        "mira-spell-grants-fixture-probe.py",
    ]
    helpers = [
        "mira_feat_choice_check.py",
        "outcome_case_receipt.py",
        "spell_list_source.py",
    ]
    for member in z.namelist():
        p = Path(member)
        if p.parent == Path("rules_graph") and (
            p.name in names + helpers or p.suffix == ".json"
        ):
            (tmp / p.name).write_bytes(z.read(member))
    results = {}
    for script in names:
        cmd = [
            sys.executable,
            "-I",
            "-B",
            "-S",
            "-c",
            "import runpy,sys;sys.path.insert(0,'.');runpy.run_path(sys.argv[1],run_name='__main__')",
            script,
        ]
        results[script] = subprocess.check_output(
            cmd, cwd=tmp, env={}, text=True
        ).splitlines()
    for script, name in zip(
        names[1:],
        ["mira-feat-source-cases.json", "srd-mira-spell-grants-outcomes.json"],
    ):
        assert len(results[script]) == len(read(tmp / name)["cases"]) > 0
    assert len(results[names[0]]) == 6
    assert len(read(tmp / "srd-mira-gold.json")["fixture"]["cases"]) == 4
    return results


def evaluate(f, state, receipt, tmp):
    reg = state["reg"]
    with ZipFile(f["reference"]) as z, ZipFile(f["candidate"]) as other:
        assert load_slice(z).compile()[0] == load_slice(other).compile()[0]
        cases = "rules_graph/" + MEMBERS["cases"]
        assert z.read(cases) == other.read(cases)
        audited = mira(z, tmp)
    path = tmp / "sleep.json"
    qualify(
        state["index"],
        read(f["sl4/candidate.json"]),
        f["reference"],
        path,
        receipt,
        freeze({"x": f["sl4/candidate.json"]})["x"],
        True,
    )
    sleep = read(path)
    sleep.pop("receipt")
    assert sleep["results"] == read(f["sl4/composed.json"])["results"]
    controls = {}
    for k, (packet, trace) in state["controls"].items():
        name = packet["entry"]
        assert packet == read(f[k + "-packet"])
        dev = k.startswith("dev/")
        item = read(f["sl5/gold.json" if dev else "sl6/gold.json"])[name]
        prior = read(f["sl6/dev-support.json" if dev else "sl6/blind-support.json"])[
            name
        ]
        required = dict(prior, **read(f["sl7/extra.json"]).get(name, {}))
        hits = coverage(reg, item, required, trace)
        assert len(hits) == len(item["atoms"])
        controls[name] = dict(hits=hits, trace=trace)
    groups = compare(f, reg, state["packets"], state["cells"])
    fields = support(f, reg, state["cells"])
    selected = {
        key for v in fields.values() for w in v["witnesses"] for key in w["row_keys"]
    }
    views = {
        str(k): row
        for k, row in state["rows"].items()
        if any(c["key"] in selected for c in row["locators"])
    }
    links = topology(f, fields)
    metrics = dict(
        automatic=len(reg.bound),
        owners=len(reg.witnesses),
        held=len(reg.held),
        flat=len(state["index"].rows),
        links=len(links),
        distinct=sum(bool(x["distinct_pairs"]) for x in links),
        forward=sum(bool(x["forward"]) for x in links),
        reverse=sum(bool(x["reverse"]) for x in links),
    )
    return dict(
        metrics=metrics,
        links=links,
        views=views,
        sleep=sleep,
        raw_block=read(f["sl4/qualified.json"])["blocked"],
        mira=audited,
        fields=fields,
        controls=controls,
        groups=groups,
        summary=totals(groups),
    )


def main(out):
    if not __debug__:
        raise ValueError("This diagnostic requires assertions")
    sys.path.insert(0, os.environ["OM"])
    from Research.preflight import gate

    f = paths()
    state = {}
    with gate.experiment(
        "srd-sl10",
        DOC / "sl10.json",
        f["reference"],
        dict(source="frozen", reader="archived", comparison="diagnostic"),
        freeze(f),
        construct=lambda: build(f, state),
    ) as receipt:
        print(receipt.stem, flush=True)
        with TemporaryDirectory() as temp:
            result = evaluate(f, state, receipt.stem, Path(temp))
        print(result["summary"], result["metrics"])
        with out.open("x") as stream:
            json.dump(result, stream, sort_keys=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
