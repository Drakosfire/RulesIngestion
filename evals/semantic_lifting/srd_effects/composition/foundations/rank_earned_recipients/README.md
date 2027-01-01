## Earned evidence for item prerequisites

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/927)
compares the [observed intervals](../rank_observed_intervals/README.md)
with [earned fixed grants](../rank_fixed_worker/README.md). The prior
probe had a class, item identity and a dated position. It had no
evidence of the origin of a spell or a second active bond.

### Goal

Prove whether earned fixed grants and separately observed active
instances can supply the remaining selectors. Reuse Gold edges,
the pinned worker and both Buddy inventory projections. Test all
47 grants, all eight unresolved references, the other 132 positive
controls and 118 omissions. Compare the same saved input before
and after supplying evidence. Hold unearned and absent sources.
Preserve the difference between a grant and a payment account
and between observing custody and observing an active bond.
This test grants no item benefits and makes no live writes.

### Findings

The two projections agreed on 469 comparisons each. First keep the
unchanged 140 cases, including all 132 previous starts. The other
118 headings still have no affirmative prerequisite. Then compare
each of the seven unresolved spellcaster items with the 47 earned
links across ten features. This adds 329 paired comparisons. Each
one moved from unknown to begin when the worker's fixed selection
had the exact earned source, spell, owner and local rank. The seven
comparisons without a grant stayed unknown. An observed active
instance resolved the remaining alternative. Keeping that instance
in inventory while removing it from the active list did not qualify.

The Pearl of Power and Dwarven Thrower were development controls
alongside the earlier three. The six additional wands transferred
after freezing. No compiler, engine, graph or Buddy edits. No newly
completed items. The 174 earlier programs kept their original bodies.
Only eight evidence annotations changed in the single catalog.

The point of the comparison was the missing join. Both inventory
readers build the same request. The offline adapter adds one positive
role from a verified earned list or observed active source. It never
uses a spell label, available slot, equipped label or possession as
proof. A rank may supply several qualifying grants. Each test checks
that the intended grant is present. It does not remove the other
grants to test necessity. These fixtures establish positive examples
only. They do not cover every spellcasting feature, species or trait,
validate a saved bond or implement item benefits. Preserve missing
sources as unknown. Do not feed the focused copy back as its own
support. A second character taking over still needs a separate event.

### Reproduce

Follow [the interval setup](../rank_observed_intervals/README.md).
Use DungeonOverMind 76e434c1, Buddy 34a73e62, RulesEngine 12b844c
and the existing joined Gold file in LXD. Set IFF and IVF to the
relative foundations directories for rank_observed_intervals and
rank_active_items. Set QJI to the unmodified catalog from b4787ef.
The bundle is the installed Buddy attack_bundle. From RulesIngestion
use fresh output directories under the assigned Projects scratch.

```sh
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_earned_recipients.study "$ZZ/grantItemA$seed" || exit 1
  cmp "$ZZ/grantItemA$seed/summary.json" "$F/rank_earned_recipients/summary.json" || exit 1
done
```

Offline receipts 708a004beabe94539430400a and 6fb287ac90c7fbc485454b74
agree across transfer orders. No model calls or provider cost.
