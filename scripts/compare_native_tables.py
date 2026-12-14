"""Score literal rows against a supplied inventory. Keep review candidates separate."""
import argparse
from collections import Counter
import json
from pathlib import Path
import unicodedata

from extraction.native_evidence import construct


def normalize(text):
    text = unicodedata.normalize("NFKC", text).translate(str.maketrans("—–’", "--'"))
    return " ".join(text.casefold().split())


def signature(title, header, values):
    return normalize(title), tuple(map(normalize, header)), tuple(map(normalize, values))


def compare(index, inventory):
    items, grids = index["items"], index["tables"]
    results = {}
    for page, tables in inventory.items():
        expected = Counter(signature(t["owner"], t["headers"], row)
                           for t in tables for row in t["rows"])
        direct, review = Counter(), Counter()
        for key in index["pages"][int(page)]:
            grid = grids.get(key)
            if grid and grid["entries"] and grid.get("signature"):
                # Compare the original physical rows even for side-by-side keys.
                rows = {}
                for entry in grid["entries"]:
                    rows.setdefault(entry["row"], []).extend(
                        grid["cells"][n]["text"] for n in entry["cells"])
                for row in rows.values():
                    direct[signature(items[grid["heading"]]["text"], grid["signature"], row)] += 1
            proposal = index["table_candidates"].get(key)
            if not proposal:
                continue
            title = items[proposal["heading"]]["text"]
            if grid:
                for ids in proposal["native_rows"]:
                    values = [grid["cells"][n]["text"] for n in ids]
                    review[signature(title, grid["signature"], values)] += 1
            else:
                labels = [items[h]["text"] for h in proposal["header"]]
                for row in proposal["rows"]:
                    values = [items[k]["text"][start:end] for k, start, end in row]
                    review[signature(title, labels, values)] += 1
        results[page] = dict(expected=expected.total(), direct=(expected & direct).total(),
                             candidate=((expected-direct) & review).total(),
                             unmatched=(direct+review-expected).total(),
                             missing=(expected-direct-review).total())
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    source = construct(args.inputs/"doc.json", **json.loads((args.inputs/"document.json").read_bytes()))
    print(json.dumps(compare(source, json.loads(args.inventory.read_bytes())), indent=2))
