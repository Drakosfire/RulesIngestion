# H4 · A choice before an attack settles

[Single catalog](../../catalog.csv) · [Prior expenditure](../economy/README.md) · [Research decision](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-context-direction.md) · [Worker contract](https://github.com/Drakosfire/RulesEngine/blob/main/contracts/action-factory.md#before-ordinary-weapon-settlement)

## Result

One additional owner transferred through Gold under the same Rust worker,
compiler and comparison runner. Both abilities are partial in the catalog.
The 339 spell decisions and 40 prior item checks remain unchanged.

| Gold input | Payment and contribution | Provisional total vs AC 15 | Scope |
|---|---|---|---|
| Precision Attack | one die from the existing superiority pool | 12 plus 3 hits, 12 plus 1 misses and pays | ordinary weapon, live printed profile in Buddy |
| Guided Strike | one Channel Divinity use from a supplied balance | 12 plus 10 hits | self only, offline |

The two contribution shapes were anticipated. This tests a different
owner, cost and contribution with a held-out definition. It does not
establish discovery of a new operator. The runner tests both paths in
advance. It intentionally has no access to the user's campaign.
Self use of the second grant has no allied Reaction. Hold that separate
choice, distance, off-turn and consent until it has its own proof.
Neither case establishes spell attacks, switching targets, nested choices,
arbitrary stacking or general resource refresh. One eligible grant per
ordinary attack. The host owns the opening balance and availability.

## Reproduction

Use the [existing item outputs](../items/README.md), including IT/transfer17
and its private Gold file. Set BU to Buddy, PHB to the reviewed local 2024
handbook and CARGO_TARGET_DIR to the study build directory. Use Python
with RulesIngestion and DungeonOverMind/Research/preflight on PYTHONPATH.
Build RulesEngine 483a1ab with cargo build --locked --features controls --bin attacks.
Keep private material and generated outputs outside the repositories.

    study=evals/semantic_lifting/srd_effects/composition/interventions
    for stage in control transfer; do
      python "$study/study.py" "$stage"
      for seed in 17 71; do
        PYTHONHASHSEED=$seed python "$study/study.py" "$stage" "$OUT/$stage$seed"
      done
      cmp "$OUT/${stage}17" "$OUT/${stage}71"
      cmp "$OUT/${stage}17.bundle" "$OUT/${stage}71.bundle"
    done
    cmp "$OUT/control17.bundle" "$BU/apps/live_control_server/services/attack_bundle/interventions.json"
    cmp "$OUT/transfer17.bundle" "$study/transfer-programs.json"
    python -m pytest -q tests/semantic_lifting/test_h4_catalog.py

This exact historical comparison pins the debug binary bytes. Build
paths or toolchains can change them. A rebuilt worker with different
bytes needs a fresh paired control and registered comparison. Preserve
the original receipts. Refresh using the [existing command](../linked/README.md#refresh-the-shared-catalog).
The spell review reader must filter by kind. Including held gear there
prevented refresh, as the existing equipment audit owns those rows.

## Evidence and lessons

Reviewed handbook pages 92 and 94 supply the maneuver limit, cost and
timing. The printed sheet identifies the grant. Page 76 separates
self use from allied intervention. Source pages remain private. The
installed artifact carries only derived mechanics and proof references.
Each owner loses admission on each of six deleted links. Keeping the
same identifiers while changing a natural exception, its relationship,
or typed cost must fail as well. Python equality alone accepted true as
a count. A missing natural exception could leave an apparently valid
program. Both are regression cases.

Use the existing probe, keep the selected face and ask only for reachable
ordinary misses. Price the adjustment independently of success. Settle
the same attack once. The worker rejects a malformed grant when the roll
is available. Our first test expected it to reject before requesting the
initial d20. No balance is reserved by either prompt.

Control receipts 958ebf0188b15a43ebd7587b and f82e89462fc62fb28dc6adaf
retained all 40 item checks. Transfer 4533fe5cddc9d8afe7e0c3f7 and
0499c29c1b1f27b37a35aec7 preserved that outcome digest and verified
12 omissions plus eight malformed replies, as well as stale rolls,
natural results, no balance, wrong owner and retry stability.
