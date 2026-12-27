"""Private evidence adapter. Publish only opaque references and derived measurements."""

from pathlib import Path
import os
import subprocess
import re
from semantic_lifting.reviewed import digest, canonical, require


def inputs():
    root = Path(os.environ["PCS"])
    return {
        "fighter": root / "baergrom" / "baergrom_dnd_beyond_sheet_level5.pdf",
        "rogue": root / "bonogo" / "bonogo_dnd_beyond_sheet_level5.pdf",
        "handbook": Path(os.environ["SRD"]).parent / "DnD_PHB_5.5.pdf",
        "officer": next(
            (Path(os.environ["BU"]) / "corpus").glob(
                "*/Elderwyld/*/Statblocks*/CommanderThalia.md"
            )
        ),
    }


def evidence():
    refs = {}
    pages = dict(fighter=[2], rogue=[1, 2], handbook=[93], officer=[1])
    for name, p in inputs().items():
        fp = digest(p.read_bytes())
        refs[name] = []
        for number in pages[name]:
            page = str(number)
            raw = (
                p.read_bytes()
                if p.suffix == ".md"
                else subprocess.check_output(
                    ["pdftotext", "-f", page, "-l", page, str(p), "-"]
                )
            )
            text = " ".join(raw.decode().split())
            require(text, "empty evidence")
            refs[name].append(
                (
                    dict(
                        artifact="local:" + fp,
                        pdf_page=number,
                        content_hash=digest(text.encode()),
                        page_fingerprint=digest(raw),
                    ),
                    text,
                )
            )
    return refs


def profile(refs):
    fighter = refs["fighter"][0][1]
    weapon, ability = [s for _, s in refs["rogue"]]

    def find(pattern, text):
        result = re.search(pattern, text)
        require(result, "missing sheet fact " + pattern)
        return tuple(map(int, result.groups()))

    (level,) = find(r"Fighter (\d+)", fighter)
    (capacity, sides) = find(r"(\d+)d(\d+) Superiority Dice", fighter)
    (rogue,) = find(r"Rogue (\d+)", weapon)
    bonus, n, d, modifier = find(r"Dagger \+(\d+) (\d+)d(\d+)\+(\d+) Piercing", weapon)
    unarmed, flat = find(r"Unarmed Strike \+(\d+) (\d+) Bludgeoning", weapon)
    count, size = find(r"extra (\d+)d(\d+) damage", ability)
    require(
        "Commander’s Strike" in fighter
        and "Commander’s Strike" in refs["handbook"][0][1]
        and "Commander’s Strike" in refs["officer"][0][1],
        "missing source",
    )
    return dict(
        level=level,
        capacity=capacity,
        sides=sides,
        rogue=rogue,
        bonus=bonus,
        dice=n,
        die=d,
        modifier=modifier,
        unarmed=unarmed,
        flat=flat,
        count=count,
        size=size,
    )


def bind(g, u, data, refs):
    root = data["id"]

    def add(k, **fields):
        require(k not in g.nodes, "duplicate owner")
        g.nodes[k] = dict(id=k, **fields)
        for doc in data["sources"]:
            for meta, text in refs[doc]:
                uid = digest(canonical(meta))
                require(
                    g.evidence.setdefault(uid, meta) == meta
                    and u.setdefault(uid, text) == text,
                    "source conflict",
                )
                g.edges.append(dict(subject=k, predicate="supported_by", object=uid))

    roles = dict(data["links"])
    for role, m in data["rules"].items():
        require(role not in roles, "ambiguous owner")
        key = root + "_" + role
        add(key, mechanics=m, inventory=sorted(m), type="Rule")
        roles[role] = key
    add(root, kind="Action", name=data["name"], roles=sorted(roles), type="Concept")
    for role, target in sorted(roles.items()):
        require(target in g.nodes, "missing target " + target)
        g.edges.append(
            dict(subject=root, predicate="uses_concept", role=role, object=target)
        )
