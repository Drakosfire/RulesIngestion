## Active item observations from inventory

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/919) ·
[Previous capacity replay](../rank_existing_copies/README.md)

### Goal

Replace invented active identities with explicit GM observations over
the same reviewed copies shown by Players and Combat. Prove absence
and a complete empty declaration differ. Keep the sheet, actor, World,
binding and fictional position fixed. Refuse stale or ambiguous copies.
Compare ordinary and exceptional capacity, unresolved progression and
all 140 attunement requirements with the worker frozen. The other 118
headings supply no affirmative requirement. Do not award benefits.

### Results

[Buddy #10539](https://github.com/Drakosfire/DungeonMindBuddy/pull/10539)
passes explicit observations to the same unmodified engine as the
[conflict replay](../rank_existing_copies/README.md). Each case starts
with synthetic World assertions and GM reviews. The two readers
project copies with the same name at session eight. One transfers at
session nine. Only an independently declared set is tested for capacity.

For every one of the 140 requirements, Players and Combat agreed on
12 decisions, 1,680 paired results. An incomplete empty list left the
result open while an explicitly empty one had capacity. The exact copy
was already active. Another copy reached the limit. Two distinct other
sources left space, a conflicting pair held, and three filled the pool.
A partial list stayed unresolved. The rank-13 branch admitted a fourth
source, kept the duplicate limit and stopped at four. An unresolved
branch made the fourth uncertain. Eight stale or duplicate variants
per reader per source were refused, 2,240 total. The remaining 118
headings offered no comparison.

The first adapter accepted impossible responses in the presence of
a faulty worker. Review added malformed reply cases for a limit on
an empty set and conflicting active copies reported as available.
The real worker did not emit those contradictions. Its results were
unchanged in the second pair of runs.

This proves capacity only. It uses manual sheet fixtures, one dated
campaign, and a simulated owner. It cannot establish that any item was
attuned, that current custody is a complete list, or that benefits
are active. Zero new completed definitions.

### Reproduction

Use the directories and bundle in the previous replay with the following
changes. Check out RulesEngine 12b844c and use IAF for the relative path
to rank_existing_copies in R. Set IVI to the catalog at 1647b94 and
FCR to Buddy c5b87c46 with only player_inventory/active_items.py
taken from 53da2deb. This reconstructs the reviewed adapter on the
pinned pre-wiring readers. Use the corresponding Buddy interpreter
at $ZZ/copy-venv/bin/python3. The admission record is in DungeonOverMind
fb2d9a71. Run from RulesIngestion.

```sh
PYTHONHASHSEED=17 python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_active_items.study "$output"
```

Repeat in a new directory with seed 93. The corrected runs
8fcc311e74f96dfa8fb8bf78 and d50bdc445f70be307848358f produced the
same [summary](summary.json) and the same answers as 7ad5a491ae2e42e3248e9b82
and 71f2958d21ec0af674e18857. Two requirements and one omitted heading
preceded the other 255 sources. No compiler or engine change was needed.
