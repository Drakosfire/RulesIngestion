# H4 · Shared semantic graph

[Acceptance and scope](https://github.com/Drakosfire/DungeonOverMind/blob/c93e5729/Research/preflight/srd-foundation.md).
Run from RulesIngestion with the existing [composition controls](../README.md).
Use native revision 5 as A and the saved check-17 result as BASE.
Set DM_SOURCE to a DungeonMind checkout at 9f7a488 and put its src first
on PYTHONPATH. Its vNext record validator is optional to the portable
package and required for this qualification. The regular ingestion pin
54a419f lacks AssertionV2 and validate_record_graph. No pin or World
migration. Use the original controls-only binary at RulesEngine 4420385
as COMPOSE_BIN. The plan pins the exact executable. A different build
requires a separately reviewed registration. Keep outputs local.

    python -m scripts.foundation_study "$A" "$BASE"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.foundation_study "$A" "$BASE" "$OUT/graph-$seed"
    done
    cmp "$OUT/graph-17" "$OUT/graph-71"

Receipts 220a405b077845be506e21a9 and 78223cb78507f29971c3ec28 produced
identical 38,622,270-byte revisions with SHA-256
7b746a58b02ffed4e342f6518b41299cb3dda09fffb73d18e990a44a95099c95.
First run used the staged module with the plan location supplied. Second
used the installed repository path. Four Buddy-shaped assertions survived
vNext validation. Denying GM access blocked a complete fixture read.
All 5,579 native nodes and 28,372 ordered relationships survived,
including 32 triples with distinct qualifiers. Eight reaction edges are
additional. Raw PDF citations stay separate from verified compiler units.
Only the reopened revision fed the compiler. All five programs, proof
records and links matched byte for byte and all 42 replay checks passed.
No inference calls. This proves offline transport and structural conformance,
not a persisted DungeonMind server read or broader spell coverage.

## Graph-only transfer after qualification

**One known hold transferred.** Greater Invisibility already granted the
Invisible glossary rule. The source for Invisibility also supplied the
condition, touch, duration, growth and three early releases. What was
missing was a reviewed binding between the effect owner and these policies.
The earlier compiler consumed one rigid set of fields. Adding a recipient
to that graph left the extra fields unhandled.

First we changed the compiler and controls-only evaluator. The compiler
[checks clauses independently](../../../../../semantic_lifting/grant_clauses.py),
uses the existing target_scaling reader and rejects ambiguous ownership.
The Rust [grant replay](https://github.com/Drakosfire/RulesEngine/blob/3bdddea/src/lifecycle/subscriptions/life/composition/grant.rs)
pays once through the existing cast path, records benefits for the triggering
event, then updates recipients. Synthetic tests cover the four combinations
of growth and early release. Greater Invisibility still survives attacking.

We then froze RulesIngestion 3b8bf05, RulesEngine 3bdddea, the oracle,
runtime, shared graph and policy files. The [treatment](https://github.com/Drakosfire/DungeonOverMind/blob/2874c00c/Docs/Plans/RulesGraph/srd-grant-transfer.md)
adds semantics on one existing effect owner. It names the shared glossary
effect, binds the selected recipient, lifetime and slot policy, and declares
which native events end this cast and when. The repeated event names are
a reviewed completeness check. The native graph supplies their mechanical
values. The roles are manually reviewed. Automatic discovery was not tested.

| Observation | Unbound | Bound |
| --- | --- | --- |
| Existing five control artifacts | Exact | Exact |
| Existing control replays | 42 pass | 42 pass |
| Invisibility | Held at incomplete ownership | Constructed and replayed |
| New cases | No program | 9 settlements and 12 holds, also under opaque action and owner IDs |
| Dependency failures | — | 21 rejected mutations |

A level 2 cast targets one creature, level 3 permits two and level 9
permits eight. Selecting fewer is fine. Each must be a distinct known
touched actor. Legal grants, contact, observer sight, completed events
and time remain supplied facts. The duration is up to 600 rounds.
The event still gets the benefits. The affected cast ends immediately
after an attack roll, dealing damage or casting a spell by an active
recipient. Cast-wide termination is an explicit interpretation of the
wording. Removing a single grant, an unrelated actor's action and losing
a different concentration source do not cancel this cast. The remaining
source IDs survive. Full cross-condition interaction is outside this probe.

### Reproduction

Keep the earlier graph output and BASE. Use DungeonOverMind 2874c00c,
RulesIngestion 3b8bf05 and the frozen RulesEngine 3bdddea controls build.
Set COMPOSE_BIN to that composition-probe and keep BB from the controls.
Use the exact executable and clean Python source tree in transfer.json.
The research gate rejects an unregistered build or modified source.

    python -m scripts.grant_transfer "$OUT/graph-17" "$BASE"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.grant_transfer "$OUT/graph-17" "$BASE" "$OUT/result-$seed"
    done
    cmp "$OUT/result-17" "$OUT/result-71"

Receipts d49e8641852e4d5ecd48d8e1 and 3cf42c26a3578f4ff0820bbc completed.
Both produced result SHA-256
0718c348ba2527dd14e298bb525d34bf993e855dc5998f05d7309e2f19585224
and program 5397f31096be86614391dab0100e83df0eb29464a866bae3fefa5e5ab0308760.
Zero model calls. The original 0/36 and 339-row catalog remain frozen.
This adds one independently demonstrated offline construction. The other
35 were not rerun. The pair informed the design and is not a blind sample.

### Design lessons

* Preserve one assertion per edge and its qualifiers until the domain can
  prove which distinctions are irrelevant. Set-valued neighbor reads alone
  cannot prove that two identical endpoints have the same meaning.
* Treat identity, provenance and access as shared concerns. Leave vocabulary,
  dependency completeness, operator selection and timing to the domain.
  This implementation checks whole-revision pins plus clause obligations.
  A production reader still needs authorized dependency closure.
* Keep graph construction off the live combat path. The revision carries
  joined evidence and is a private build artifact. The evaluator needs only
  a verified compiled artifact and supplied facts.
* The next useful generalization test is an untouched family under a freeze.
  Count a transfer only after the complete consequences replay.
