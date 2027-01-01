## Observed intervals on reviewed inventory

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/925)
builds on [active copies](../rank_active_items/README.md) and
[the worker lifecycle](../rank_instance_events/README.md).

### Goal

Hold the worker, compiler, Gold inputs and Buddy inventory projection
constant. Send the exact request Buddy makes for a GM selection to
the existing lifecycle port. Supply only observed circumstances for
the chosen instance. Do this separately for Players and placed Combat.
Use three controls before the remaining 255 headings. Check which
starts, exits and interrupted attempts survive replacing the earlier
synthetic qualifications with printed classes. Preserve missing facts
and reject stale selections. Do not infer preparation, a qualifying
trait, a completed rest, a benefit or a persisted change.

### What changed

The [earlier replay](../rank_instance_events/README.md) supplied a
positive qualification for every restricted heading. Here a synthetic
manual sheet supplies one printed class and rank. Use a class listed
by the source when possible. Buddy verifies that rank, resolves a
reviewed copy from inventory, and assembles the request for capacity.
Record the request without replacing the answer. Pass that same input
as the lifecycle snapshot with the observed circumstances. The worker
recomputes the capacity decision. The UI does not submit these packets.

Use source_family in the single catalog. Ten item headings double as
action or trait evidence. Checking only kind would miss those ten.
Of 258 headings, 118 had no header requirement and stayed outside the
slot check. The other 140 produced 2,100 decisions per surface with
matching outcomes and reasons. Each of the 140 was tested against
a different copy as the focus. A changed position or a later handoff
rejected 1,120 stale submissions across the two readers.

* A qualifying rest supported 132 starts, 132 continuations and 132
  releases. That includes 119 ordinary requirements and 13 supported
  by printed membership. A wrong focus, a short interval, identification
  in the same interval, an interruption or a known release block
  accounted for 660 blocked outcomes.
* The [eight remaining qualifications](summary.json) need a feature
  or trait that grants spellcasting in seven cases, or species or an
  active bond in one. Incomplete facts never proved a loss of
  qualification. Missing information accounted for 624 unknowns.
* Death, confirmed replacement and continuous separation each ended
  140 observed bonds, even where positive qualification was unavailable.
  This matters when an item was already active. Test release separately
  from mandatory ends. There were 552 ends including voluntary releases.

The controls were Amulet of Health, Staff of Healing and Bag of Holding.
The other 255 ran after the worker and host probe were frozen. The 174
prior programs and 25,080 progression comparisons held. Zero newly
completed items. A reviewed reference, a qualifying interval and the
benefit conferred by an active item are three separate claims. These
tests observe an interval. They do not establish ordering between two
simultaneous candidates, durable rest identity, player edits or retries.

### Reproduction

Use [the inventory comparison setup](../rank_active_items/README.md).
Use Buddy df1e0d98, RulesEngine 12b844c and DungeonOverMind 85f841e1.
Set IVF to the relative directory of rank_active_items. Set IFI to
the catalog from RulesIngestion 3219bf3. Reuse IHD and LXD and the
same Cargo target and Buddy interpreter paths. From RulesIngestion run

```sh
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_observed_intervals.study "$ZZ/observedRestB$seed" || exit 1
  cmp "$ZZ/observedRestB$seed/summary.json" "$IFF/summary.json" || exit 1
done
```

First receipt 045adcf22dd3a1baafe3cf09 stopped at the controls.
A cold class lookup can ask the same worker about rank before
requesting capacity. Check the capacity request independently of the total
number of worker calls. With that instrumentation correction,
8fbeaafadc766afec4c3e0cb and e5fe7969903c87c409ecb9a4 agreed in both
orders. No worker, graph, compiler or product code changed in the probe.
