# H4 · Remaining 35 composition candidates

[Goal and gate](https://github.com/Drakosfire/DungeonOverMind/blob/b2bec4d1/Research/preflight/srd-remaining.md)
· [Earlier 0/36](../../spell_coverage/COMPOSITION.md)
· [One known transfer](../foundation/README.md)
· [Source index](../../spell_coverage/results/sources.csv)

## Results

**Zero complete casts across the 35 candidates. Five new target-count
projections.** [Read each spell](review.md) · [Filter the catalog](catalog.csv)
· [Execution boundaries](boundaries.md). No candidate reached Rust.
Only the six controls executed. Leave H5 and prior catalog scores unchanged.

| Frozen comparison | A · current graph | B · previous roles | C · enriched graph |
|---|---:|---:|---:|
| Candidate spells attempted | 35 | 35 | 35 |
| Complete new programs | 0 | 0 | 0 |
| Valid target ceilings in the six reviewed cases | 1 | 1 | 6 |
| Legal slot counts verified | 8 | 8 | 47 |
| Prior program and proof matches | 6 | 6 | 6 |
| Control replay checks passed | 63 | 63 | 63 |
| Invalid grant variants refused | 21 | 21 | 21 |

Every arm traversed all 339 identities on this composition path. The
other 304 results were unchanged. This does not requalify the older
46 programs from other paths. All 35 attempts and six controls were
checked under renamed identities. The historical 0/36 remains a separate
experiment. These are known candidates, not an unseen sample.

A held 34 at ownership and one at evidence. B added the original 54
role records. C retained those roles, added 100 facts to 36 owners and
matched seven physical excerpts to three joined units. The header,
effects and trigger on either side of a page break can share a unit.
Keep both unit and original locator. See Animal Friendship, Charm Monster
and Shield. Their anchors resolve in C. Shield still fails on timing.

B to C changed 13 first error strings, only 11 categories. Mass Heal and
Power Word Heal changed the field list at the same stabilization guard.
C first stopped on grant roles (9), trigger terms (7), range (5), unknown
consequence (4), grant reach (3), save terms (2), dice (2), transition
fields (2) and leftover damage terms (1). A first error describes the
chosen binding. It is neither exhaustive nor a lower bound on engine work.

### What actually transferred

The unchanged [target reader](../../../../../semantic_lifting/target_scaling.py)
already projected Blindness/Deafness. Animal Friendship, Charm Person,
Heroism, Charm Monster and Freedom of Movement joined it. We tested every
legal slot, rejected the slot below base, 10 and a boolean, and compared
opaque identities. These are ceilings only. Keep the unique slot provider
even if another reader wants that value repeated on an effect. Two proposed
duplicate providers were removed in source review before scoring.

The six counts depend on facts across roots and owned rules. The spell
compiler still requires local fields in some readers. For example,
Blindness/Deafness has slot level on its upcast owner. Mirroring just the
range exposes the save reader's local requirement. Even if that passed,
the character needs a choice and recipient-local retries without paralysis.
In another example, resistance already reduces damage. Its existence in
the allocation input cannot create a source that adds it and removes it.

### What to build next

The labels count requirements once per spell. Roll modifiers occur in 13
cases, including eligibility and situational modifiers. They are different
operations. A failed save leading to a continuing effect occurs in 11.
Six of those involve an area, five interact with harm events and four retry.
Do not add overlapping counts or treat any as promised unlocks.

Prioritize a save outcome that can attach a named effect to one recipient
with independent duration and release. Reuse the working slot reader.
Blindness/Deafness is the narrowest useful test for this change. Compare
against the existing Hold controls to prove that concentration and
paralysis do not leak into other grants. Sunburst is a demanding transfer
check for the blindness clause. Full Sunburst still needs damage, area
and darkness removal. The narrower alternative is a source-bound defense
grant for the five resistance users. Even the simplest pair needs a choice
or a consumed component.

### Reproduce

Use RulesIngestion 546d2c4, RulesEngine 3bdddea and DungeonOverMind b5789db8.
Keep the [previous variables](../foundation/README.md) and exact controls
binary. ARCHIVE is native revision 5. GRAPH is the private graph-17 artifact
from parity, BASE is check-17 and PROOF is result-17 from grant transfer.
The Invisibility successor must match the recorded digest before B or C.
Run from the RulesIngestion root in the locked environment with BB,
DUNGEON_RESEARCH_ROOT and COMPOSE_BIN set. Use a new private OUT directory.

    P=evals/semantic_lifting/srd_effects/composition/remaining
    export PYTHONPATH="$PWD"
    python "$P/compare.py" "$ARCHIVE" "$GRAPH" "$BASE" "$PROOF"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python "$P/compare.py" "$ARCHIVE" "$GRAPH" "$BASE" "$PROOF" "$OUT/report-$seed"
    done
    cmp "$OUT/report-17" "$OUT/report-71"

Use report.py at the findings revision to regenerate the public tables.

    python "$P/report.py" "$GRAPH" "$OUT/report-17" "$OUT/report-71" "$OUT"
    cmp "$OUT/catalog.csv" "$P/catalog.csv"
    cmp "$OUT/review.md" "$P/review.md"

Receipts 7019a02e61da67cef29d3d72 and ad63e68005c202bff634581a.
Both outputs hashed to
c749d40aa0357077be47431b1d7cd516359f0079b4aa0339211b6c1572e4c443.
Elapsed 9.96 and 10.00 seconds with peak RSS 601620 and 600600 KiB
respectively. These are whole offline runs including qualification, not
cast latencies. No provider calls. Keep raw inputs and output private.
The gate accepts zero gains. Any new compilation preserves the proposal
and stops scoring pending independent, complete replay. Never count an
unverified program. C is a bundle, so individual edits do not get causal
credit. Other graph representations and routes remain untested.

## Source review

The frozen catalog supplies the 35 transfer rows other than Invisibility.
Read [obligations.psv](obligations.psv) alongside the native title, casting
header, components, range, duration and every owned unit. The review records
reusable pieces, how they must interact and the outstanding behavior to
verify. It is a human source review, not a second evaluator. Include normal
funding, eligibility, scoped release and rollback on rejected requests for
every row. Supply area membership, visibility, distances and adjudicated
actor facts externally. Never supply the mechanical result under test.

[additions.json](additions.json) is the C intervention. Keys identify
existing owners by spell and suffix. Only add fields, never replace native
ones. Where facts are split over header, effect and higher-slot providers,
mirror the reviewed quantities on the consuming owner for a diagnostic.
New terms such as resistance choices preserve actual obligations. A reader
can reject those terms. A smaller first error is not evidence of coverage.

All 35 receive typed facts. The adjustment includes seven physical anchors
for Animal Friendship, Shield and Charm Monster. For each one reconstruct
the exact whitespace-normalized source window using the listed half-open
word offsets. The Charm Monster header also includes the title with its
layout dash normalized. Verify the original PDF snippet digest and the
joined unit content before relating them. Preserve the physical citation
as a qualifier. The crosswalk is local to this reviewed edition. It does
not assert that page fingerprints, excerpts and units are interchangeable.

Separate test of the existing target ceiling on six sources with stated
slot growth. Check every legal level, invalid levels and renamed identities.
This partial result never counts toward complete casts. Preserve exactly
the target count and policy from the earlier Blindness/Deafness example.
