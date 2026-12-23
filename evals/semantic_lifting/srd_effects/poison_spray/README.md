# H4 · One more attack from Gold alone

**8 of 339 interactions constructed offline, up from 7.** Four attacks,
three damage saves and one staged save. Two partial results and 329 holds.
The [only changed row](gain.csv) replaces Poison Spray in the
[revision 12 matrix](../projection/projection.csv). All 338 other rows,
including the seven prior routes and proofs, matched. The Combat catalog
still contains three attacks. We did not execute Poison Spray in Rust.

## What unlocked it

[Gold revision 13 and goal](https://github.com/Drakosfire/DungeonOverMind/pull/268)
preserve the page 153 spell, its ownership edge and both existing joined
sources. The attack paragraph (0a3409c7…) supports one ranged attack
against a creature for 1d12 Poison. The upgrade paragraph (a9cb027e…)
supports a distinct owned rule for 2, 3 and 4 dice at character levels
5, 11 and 17. The new rule reuses the total character level policy.
The attack uses the shared spell attack procedure and costs zero slots.

The older patcher updates existing nodes. The [comparison runner](../../../../scripts/poison_projection.py)
adds a sourced Rule within its original member before projection. It
checks ownership, support and parent hash and preserves existing fields.
Use its successor function for this patch. The frozen portfolio probe
enumerates both graphs independently. Expected spell identity and values
appear only in scoring after discovery. No spell list or parser change.

**Lesson.** A single supported claim can contain two distinct mechanics.
Expose the roles separately and link shared procedures. This was manual
authoring. The compiler consumes the tier table through a die-specific
field and does not certify coverage of extra riders. Check those before
adding an attack entry to another spell. Neither a valid character grant
nor live admission follows from construction.

## Evidence and repeat

Use the [same offline environment and inputs](../projection/README.md#reproduce-offline)
with the graph patch and gate from DungeonOverMind #268, RulesIngestion
base 8626ef3 plus this runner, RulesEngine 0e3d8c7 and unchanged host
catalogs. Supply fresh output directories. Keep programs and receipts local.

```sh
python -m scripts.poison_projection "$A" "$Z" "$REF"
python -m scripts.poison_projection "$A" "$Z" "$REF" --out "$OUT"
PYTHONHASHSEED=17 python -m scripts.poison_projection "$A" "$Z" "$REF" --out "$SECOND"
cmp "$OUT/projection.csv" "$SECOND/projection.csv"
python -m pytest -q tests/semantic_lifting/test_{poison_projection,spell_projection,spell_audit}.py
```

Both runs renamed 339 roots, rejected 20 entry omissions and rejected
each of the four new role omissions independently. The seven retained
programs reproduced the original 48 factory responses and 33 attack
outcomes. No inference or service cost. Receipts 19042090d7962befa94f71dc
and be6812b7faaa22daf77a56b8 took 6.17 and 5.89 seconds including replay.
First attempt 62d4c77d45364116cb5098a8 stopped when the missing scaling
role correctly rejected the route with the shared “attack growth” error.
Only the test expectation changed.
Final lint-clean replay c8b1efd6586c46b1be3a7087 matched both matrices (5.89 seconds).

* Revision 13 SHA-256 `e519d271547e16e368078b45a364dfc89dd7d1ecb329e0a01880a1afae7ee96f`
* Matrix SHA-256 `960356577fc724ad2523188f7994986207ea5b9b2ed258d48f83386895797314`

Adapted from the System Reference Document 5.2.1 by Wizards of the Coast
LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd), under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
