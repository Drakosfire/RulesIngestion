import csv
from collections import Counter
import pytest
from scripts.hold_catalog import classify, GATES, HERE, RESULTS


def read(name):
    with (RESULTS / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def test_catalog():
    rows = read("current")
    assert Counter(r["status"] for r in rows) == dict(
        constructed=46, partial=1, held=292
    )
    assert len(set(r["spell"] for r in rows)) == 339
    assert sum(bool(r["paired_attack"]) for r in rows) == 4
    assert sum(bool(r["conflict"]) for r in rows) == 2
    notes = [s.split() for s in (HERE / "needs.txt").read_text().splitlines()]
    control = dict(retained={}, routes={}, partial=[], held=[])
    probes = {k: {} for k, _ in notes}
    for r in rows:
        k = r["spell"]
        status = r["status"]
        control["retained"][k] = ""
        if status == "constructed":
            if len(control["routes"]) < 2:
                control["routes"][k] = 1
            else:
                control["retained"][k] = "hash"
        else:
            control[status].append(k)
        if status == "held":
            probes[k] = r.copy()

    def run():
        return classify(read("spells"), control, probes, notes)

    current, summary = run()
    assert current == rows
    assert [{k: str(v) for k, v in row.items()} for row in summary] == read("mechanics")
    assert sum(r["reach"] for r in summary) == sum(
        len(t.split("+")) for key, t in notes if key in control["held"]
    )
    assert all(r["reach"] == r["single_tag"] + r["other_tags"] for r in summary)
    notes.append(notes[0])
    with pytest.raises(ValueError, match="inventory"):
        run()
    notes.pop()
    del probes[notes[0][0]][GATES[0]]
    with pytest.raises(ValueError, match="missing probe"):
        run()
