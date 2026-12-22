from scripts.sl10_inputs import paths as prior, freeze as freeze, DOC as DOC
from pathlib import Path


def paths():
    old = prior()
    names = (
        "reference",
        "doc.json",
        "document.json",
        "structure.json",
        "assembled.json",
        "passages.json",
        "auto.json",
        "occurrences",
        "pdf",
    )
    return {
        **{k: old[k] for k in names},
        "protocol": old["protocol"].with_name("sl11.md"),
        "rows": Path("scripts/sl10_score.py"),
        **{
            k: Path("extraction") / (k + ".py")
            for k in ("native_evidence", "native_grid", "native_source")
        },
    }
