# H4 · What transferred after freezing composition?

**Two of the 274 held-out spells settled.** Charm Monster and Stoneskin
used the relationships already in the [earlier full treatment](../held/RESULTS.md).
No transfer-specific fields were added. The eight development spells bring
the total gain to ten. [Current catalog](../../spell_coverage/results/contributions.csv).

| Offline qualification | Prior | After development | After transfer |
| --- | ---: | ---: | ---: |
| Complete within the tested contract | 55 | 63 | 65 |
| Partial | 2 | 2 | 2 |
| Held | 282 | 274 | 272 |

## What composed

* **Independent terms.** The compiler checks explicit ownership and reverse
  corroboration separately from ordinary references. Splitting Protection
  from Poison into three supported providers and reversing the edges gave
  the same executable program. Removal is immediate. Resistance and the
  save modifier apply only to relevant later events. Across the controls,
  27 incomplete or extra-field variants were refused.
* **Modifiers.** Blur checks the observer's means of perception. Guidance
  binds a chosen skill to a bonus die, Enhance Ability a chosen ability to
  a roll mode. Protection from Energy scopes one resistance to a source.
  Rolls use the existing opposition rule. Damage enters existing mitigation
  before the subscription sees the amount taken.
* **Events.** Animal Friendship and Charm Person share Charmed with
  different selection and save terms. A start-of-turn offer for Heroism
  uses the caster's modifier, the temporary HP replacement decision and
  the grant's lifetime. Frightened immunity and refresh cease on release.
  The common round cursor orders events and rejects duplicates and
  backwards ticks. Existing repeat-save behavior remains under parity.
* **Frozen transfer.** Charm Monster binds any creature without requiring
  Humanoid, and starts its additional-target progression at slot four.
  Mixed saves, charm restrictions, immunity, knowledge at release, ally
  damage and fully prevented damage exercised the existing terms. Stoneskin
  grants three damage resistances at once. It preserved an overlapping
  defense after focus ended and rejected stale, ineligible, wrong-owner
  and underpriced material. A trusted host attests the component identity.
  The receipt names the consumed item. No inventory was written.

| Cases | Settled | Refused | Repeated with renamed roots |
| --- | ---: | ---: | ---: |
| Eight development spells | 20 | 62 | 82 |
| Charm Monster | 5 | 10 | 15 |
| Stoneskin | 3 | 13 | 16 |

## What this establishes

All 31 earlier collisions cleared the specific ownership check. **Zero
of those 31 completed.** Twelve next stopped at an unknown consequence,
six at trigger terms, five at range, four at a non-finite clock, two at
ambiguous action roles and two at other obligations. Shield can reference
Magic Missile without owning it. Both Magic Missile and Darkness still
lack a consumable consequence. Count terminal behavior separately from
movement through a reader.

Of 272 remaining holds, 248 stopped in compose and 24 in action_links.
The largest first stops in compose were unknown consequence (90),
trigger terms (81) and range (31). No additional root reached the new
contribution reader. Each of the old 282 had at least one necessary
claim, often just one. The catalog retains the other obligations.
A trigger refusal does not establish that adding a trigger would finish
the spell. Inspect complete source relationships before estimating gains.

The implementation composes a finite vocabulary inside a common action.
It still requires typed, manually asserted Gold facts, matching roles,
and one compatible entry. Some conditions require bundled semantics.
There is no arbitrary chaining of every existing operator, concurrent
cast scheduler or automatic prose reader. One offline transaction consumes
actor facts, range, sight, relationship, roll and timing observations.
Other active defenses and roll modes come from the host. Concentration
loss is an observed event here. A supplied departure clears its own
grants. Harm to one recipient releases only that recipient, an explicit
Combat adjudication for ambiguous multiple-target wording. Existing
temporary HP and future refresh are separate. No changes to Buddy,
live admission, persistent clocks, spatial adjudication or production.

## Reproduction and scope

Start with [the development replay](README.md). Compiler 5683a07,
RulesEngine a3beb77, harness 2c9c430. Compare proof.json with transfer.json
and the [registered inputs](https://github.com/Drakosfire/DungeonOverMind/blob/da8ba775/Research/preflight/catalog.json).
Only the prior proof file and independent withheld expectations join the
freeze. The treatment switches from the eight-root overlay to the old
full graph (7e7a3162…), with identical definition amendments in both.
The historical candidates and their gaps were known. Material value and
payment support existed before freeze and had a generic unit test. The
withheld identities were excluded from development spell fixtures.
This demonstrates implementation reuse on these fixtures, with no
blind sampling or population estimate.

Use new output names. The baseline path final17 must contain the exact
proof digest in README.md. The two reports, Gold revisions and compiled
files were each byte-identical across seeds.

    cp -n "$P/proof-17" "$P/final17"
    python -m $MOD.study transfer
    PYTHONHASHSEED=17 python -m $MOD.study transfer "$P/a"
    PYTHONHASHSEED=71 python -m $MOD.study transfer "$P/b"
    cmp "$P/a" "$P/b" && cmp "$P/a.gold" "$P/b.gold" && cmp "$P/a.compiled" "$P/b.compiled"
    python -m $MOD.catalog "$P/a" | cmp - evals/semantic_lifting/srd_effects/spell_coverage/results/contributions.csv

| Artifact | SHA-256 |
| --- | --- |
| Reopened Gold | f358c7e914392c46a343ee7d0b94282453178c4ee35b3b9979ea3dca0ab14690 |
| Verified report | c0c8ef66261dd66d5bb0ce70ba780396681414eb78cc5985381a572cbfe84197 |
| Catalog | ea5599d636be6f65d6c3c148a870e6fa05f78c2610e8af7a62dcab89e1adfd10 |

Receipts 98eca9f5237882412891d32d and 056ce187fc11bb8d2339c1b4.
The two seeds preserved 55 earlier outcomes including refusal checks
and 202 pinned worker tests per run. The 66 emitted programs include
partial Sunburst. Hideous Laughter still lacks its factory binding.
