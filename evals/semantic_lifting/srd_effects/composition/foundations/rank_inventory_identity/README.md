## Inventory identity across Players and Combat

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/906)
follows the [instance lifecycle replay](../rank_instance_events/README.md).

### Goal

Identify the evidence needed to recognize the same individual item in
both readers. Compare Amulet of Health, Staff of Healing and Bag of
Holding, freeze the comparison and attempt all other headings. Test
duplicate labels, reordered lines, remaining stock, changed custody and
historical cutoffs. Separate evidence available today from synthetic
declarations supplied to the frozen worker. Require no writes, new
bindings or benefit activation.

### Findings

All 258 source headings reached the actual Players projection and
Combat placement functions on synthetic assertions. The 43 installed
action bindings overlap zero of the 140 required source keys. Buddy's
Binding validator rejected all 258 exact source keys. This measures
installed identifiers only. It says nothing about similarly named
gear, external holdings or what a label might mean.

The two readers kept two like-named entities separate. Sheet lines
belong to one revision. The old review went stale on reorder. During a
session 9 handoff, session start preserved the previous holder, session
end invalidated the old review and an unordered placement stayed
uncertain. The new holder needed new evidence for the same physical
copy. Custody does not establish an active bond.

The **synthetic** declaration names a single individual, its definition,
World and graph key, plus the actor, evidence basis, sheet revision and
digest, and review version. Only World and graph key establish the
physical token in this fixture. Production also needs the native binding
scope. A stack debited down to one is still a stack. In the explicit
split experiment neither child nor remainder inherited the declaration.
The child accepted a fresh declaration with a distinct token.

The probe counted 25 distinct refusal categories per heading, once even
when both readers exercised them. These 6,450 refusals belong to the
comparison guard. They are **not live protections**. A GM count can
override the display state even with contested evidence. Check the
underlying dated custody independently. No database, access control,
rendering, settlement or concurrency proof is implied.

The frozen worker received 516 requests with synthetic qualification,
rest and capacity facts. For 140 requirements, each matching focus
allowed a start and focus on the twin blocked it. The remaining 118
headings supplied no requirement and returned unspecified for both
requests. All 174 prior programs matched. Three controls preceded 255
transfer attempts. The second process reversed transfer order. The first
pair of runs covered stock depletion only. Adding a separate, explicit
split increased the refusal categories from 23 to 25 without changing
the decisions. No execution promotion, automatic association or benefit.

### Replay

Follow the [worker replay](../rank_instance_events/README.md) through
its two bundles. Use DungeonOverMind 7fcdfa29 and a Python environment
with Buddy's backend test dependencies. Set FCR and E to clean Buddy
and RulesEngine checkouts at the revisions below. Use a new output
directory on the Projects volume and keep the earlier bundles available.

```sh
export IHB=9394e67312998d0db11f30459bd8aaa2d510b358 IHE=9505d80c7952a938fb4620495d77a7d3b6862b8c
export LXF="$F/rank_instance_events" IHD="$OUT/bondWorker93" IHI="$OUT/identity-index.csv"
git show 78b8a27:evals/semantic_lifting/srd_effects/catalog.csv > "$IHI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_inventory_identity.study "$OUT/identity$seed" || exit 1
  cmp "$OUT/identity$seed/summary.json" "$F/rank_inventory_identity/summary.json" || exit 1
done
```

Receipts `641e3196427ce9a640ed0234` and `dbcbbd6e32ec9509936b51ee`
match the [published summary](summary.json). The single catalog records
the missing live binding on exactly 140 existing rows. Next distinguish a
reviewed source reference from an executable action grant. Keep all
writes and benefits held until custody, focused time, overlapping owners,
retries and reversals are supported.
