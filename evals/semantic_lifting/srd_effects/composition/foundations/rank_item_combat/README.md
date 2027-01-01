# Placed equipment

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/940) ·
[Shared reader](../rank_item_projection/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Confirm the observed set for one actor, verify it at the current encounter
position and apply the supported terms once to armor, checks and saves.
Test clear, replacement, stale evidence, retry, reload and Undo without
changing a printed sheet. After the cloak, freeze the implementation.
Attempt every other heading and all eligible combinations. Preserve the
distinction between isolated tests and live proof.

### Findings

With the implementation frozen after Cloak of Protection, three of 257
other headings supplied all the tested relationships. Ring of Protection
used the same two properties. Bracers of Defense used conditional armor
alone. Stone of Good Luck used checks and saves. Of 258 headings, 254
offered no supported contribution. Absence of an offer says nothing about
whether those items have an effect in the book.

The four individual and ten combined observations exercised 13 armor,
13 saving throw and seven check contributions. The harness checks all
three consumers for every set, including unchanged properties. Both sides
of the save threshold matter. Passing at the boundary alone cannot catch
a doubled bonus. All 14 passed retry, serialized reload, replacement
with already-included sources, Undo, clear and rejection after custody
changed. The same clear operation still worked with lost custody.

The actor making the check and the defender rolling a save can differ.
Resolve the printed modifier with the current equipment on each roll.
Keep the original modifier on the pending effect. A later save must
respect a change in equipment. A sheet, a bond and an observation answer
different questions. An item appearing on a sheet establishes none of
the other two.

The control initially tried to mutate an immutable encounter. Construct
the placement on a new record and reload through model validation. The
fixture substitutes a local repository, authorization and inventory
transport. It runs the dated projection, observation handler, change
ledger, armor worker, Hide check and grapple save. It cannot establish
live applicability, real ownership or universal action support.
Buddy #10577, #10579 and #10581 cover the storage and consumer boundaries.
Earlier 174 compiled programs remained identical. No complete-item credits.

### Reproduce

Follow [the reader setup](../rank_item_projection/README.md) with Buddy
faf9a96d, DungeonOverMind 541ec0f4 and the e74909a3 catalog as PCI.
Set PBF to the rank_item_projection directory relative to RulesIngestion.
Keep PNF pointing to rank_item_modifiers and use the same full worker
bundle and synthetic host fixtures as the reader. Start with unused paths.

```sh
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_item_combat.study "$ZZ/itemCombatB$seed" || exit 1
  cmp "$ZZ/itemCombatB$seed/summary.json" "$F/rank_item_combat/summary.json" || exit 1
done
```

Receipts c5c8b5788cc16dd477c5256a and e8ca2e74571c798dfa57edae.
The reversed order and alternate seed produced identical summaries.

### Serving replay

Run the same commands against Buddy e9e6d45b, using new destinations
and retaining the e74909a3 baseline. The two receipts were
8d267f5fe8b8c7e9ebb73ba3 and e11c4b66ecf82850fd2a70a9.
The summary SHA256 was
`ad13f74a41f8177af67c06fdc9d299519dc5d0ca6e0eafd11f17883b98b93c40`.
All decisions and ten combinations agreed after the display changes.
The control replaces the immutable actor record when changing custody.
Mutating the original would fail before testing a stale reference.

A sheet label cannot witness possession at the encounter position.
The isolated fixture supplied a dated World copy and exercised the real
worker. It does not establish production possession or general item
completion. See [Buddy's release evidence](https://github.com/Drakosfire/DungeonMindBuddy/blob/main/Docs/Reports/REPORT-rank-projection.md#placed-equipment-in-combat).
