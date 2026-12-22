from pathlib import Path
import os
from hashlib import sha256

DOC = Path("evals/semantic_lifting/srd_effects")
PANELS = ("test/00", "dev/15", "test/05")


def paths():
    base = Path(os.environ["P"])
    scratch = Path(os.environ["S"])
    om = Path(os.environ["OM"])
    inputs = base / "ingestion"
    releases = base / "rules-graph-releases"
    files = {
        "protocol": om / "Research/preflight/sl10.md",
        "reference": releases / "srd-5.2.1-rules-graph-candidate-de2ab44.zip",
        "source": releases / "srd-5.2.1-source-claims-de2ab44.json",
        "ledger": releases / "srd-5.2.1-heldout-witness-receipt-de2ab44.json",
        "candidate": releases / "srd-gold-f262116c.zip",
        "pdf": base / "SRD_CC_v5.2.1.pdf",
    }
    for k in (
        "passages.json",
        "assembled.json",
        "auto.json",
        "map.json",
        "runs.json",
        "benchmark/evaluation.json",
    ):
        files[k] = inputs / "3B-full-srd" / k
    for k in ("doc.json", "document.json", "structure.json"):
        files[k] = inputs / "2M-offline/inputs" / k
    for label, folder in [("H", "3D-precision/H"), ("L", "3F-precision/L")]:
        files[label] = inputs / folder / "packets.jsonl"
    for k in [
        "sl4/candidate.json",
        "sl4/composed.json",
        "sl4/qualified.json",
        "sl5/gold.json",
        "sl6/gold.json",
        "sl6/dev-support.json",
        "sl6/blind-support.json",
        "sl7/extra.json",
        "sl8/packets.lock",
    ]:
        files[k] = scratch / k
    for panel in PANELS:
        files[panel] = scratch / "sl6u" / panel / "object.json"
        files[panel + "-packet"] = scratch / "sl8" / panel / "packet.json"
    for k in (
        "occurrences",
        "roles",
        "automatic_facts",
        "automatic_slice",
        "automatic_source",
        "effect_program",
        "srd_program",
    ):
        files[k] = Path("semantic_lifting") / (k + ".py")
    for k in ("qualify_automatic", "run_srd_effects", "sl8_stages"):
        files[k] = Path("scripts") / (k + ".py")
    return files


def freeze(files):
    return {name: sha256(p.read_bytes()).hexdigest() for name, p in files.items()}
