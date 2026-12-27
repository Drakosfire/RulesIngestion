"""Two-step H4 replay, with separate request and settlement assertions."""

from scripts.common_replay import batch
from semantic_lifting.reviewed import require, digest, canonical
from ..contributions.behavior import read
from .cases import examples


def verify(paths, programs, k, profile, alt):
    cases = examples(k, profile, alt)
    queries = [item[1] for item in cases]
    answers = batch(paths, programs, cases=queries)
    receipts = []
    final = []
    for (tag, q, hit, want, stale, available), a in zip(cases, answers, strict=True):
        if hit is None:
            require(want is None and a == dict(status="hold"), tag + " should refuse")
            receipts.append(a)
            continue
        require(
            a.get("status") == "ask"
            and a["available"] == available
            and a["recipient"] == "ally"
            and "ledger" not in a,
            tag + " did not quote",
        )
        reply = dict(
            actor="ally",
            event=q["event"],
            context=a["context"],
            accept=hit is not False,
        )
        if hit is not False:
            reply["strike"] = hit
        answered = q | dict(response=reply)
        if stale:
            answered["tick"] += 1
        final.append((tag, answered, want))
    settlements = batch(paths, programs, cases=[q for _, q, _ in final])
    for (tag, q, want), a in zip(final, settlements, strict=True):
        receipts.append(a)
        if want is None:
            require(a == dict(status="hold"), tag + " non-atomic refusal")
            continue
        require(a["status"] == "settled", tag + " unexpected hold")
        accepted = q["response"]["accept"]
        expect = {
            "resume.owner": "leader",
            "resume.turn": 12,
            "ledger.revision": 5,
            "ledger.cursor": 16,
            "ledger.reactions.leader.last": 9,
            "ledger.reactions.ally.last": 16
            if accepted
            else q["ledger"]["reactions"]["ally"]["last"],
            "ledger.available.Bonus Action": not alt,
            "ledger.resolved": ["order"],
            "accepted": accepted,
        }
        if not alt:
            expect.update(
                {
                    "ledger.pools.superiority.remaining": 2,
                    "ledger.attack.used": q["index"] + 1,
                }
            )
        else:
            require(
                "pools" not in a["ledger"] and "attack" not in a["ledger"],
                tag + " leaked cost",
            )
        require(("strike" in a) == accepted, tag + " choice")
        if accepted:
            expect.update({"strike.actor": "ally", "strike.target": "foe"})
            if not a["strike"]["roll"]["success"]:
                require(
                    "damage" not in a["strike"] and "impact" not in a["strike"],
                    "miss damage",
                )
        for path, val in (expect | want).items():
            got = read(a, path)
            require(
                canonical(got) == canonical(val), f"{tag} {path} {got} expected {val}"
            )
    passed = sum(x["status"] == "settled" for x in receipts)
    require(passed >= 10 and len(receipts) - passed >= 12, "insufficient cases")
    return dict(
        settled=passed,
        refused=len(receipts) - passed,
        trace=digest(canonical(receipts)),
    )
