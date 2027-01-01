## Existing copies and new requests

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/917) ·
[Prior identity and recipient study](../rank_reviewed_copies/README.md)

### Goal

Check every proposed requirement against a complete active set containing
two different instances of another definition that allows only one.
Verify that legal distinct combinations still start, incomplete observations
stay unknown and a mandatory ending can always remove a conflicting copy.
Preserve the 258 source decisions and earlier lifecycle cases. This
isolates the worker decision. Possession cannot establish activation.

### Baseline

On RulesEngine 9505d80 a third distinct instance can begin even with
two copies of a different source already active. The worker checked the
incoming source and overall total. It never checked the count of other
sources. All 19,460 ordered pairs permitted the start. All 140 legal
controls began, 140 incomplete sets stayed unknown and all 140 death
events ended the observed copy. The 118 headings without a requirement
remain unspecified. No benefit was executed.

For replay use the Gold export and bundle from
[instance events](../rank_instance_events/README.md), catalog from
RulesIngestion 941ce59, reviewed copy reader from #558 and preflight
from DungeonOverMind #917. Use an isolated clean RulesEngine checkout.
Set R and E to the two source roots and IAI to the frozen catalog.
Under evals/semantic_lifting/srd_effects/composition/foundations set
ICF, LXF and LWF to the relative paths from R for rank_reviewed_copies,
rank_instance_events and rank_instance_worker. LXD points to the
directory containing projection.gold. IHD contains bundle/ with the
ten pinned programs. Set IHE to the full baseline commit and add R and
DungeonOverMind/Research/preflight to PYTHONPATH. Run from R.

```sh
PYTHONHASHSEED=17 python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_existing_copies.study "$output"
```

Use a fresh output path and seed 93 for reverse transfer order.
Runs 60441a28bada38fa660e1374 and 038ee18cbd6564e050a0879c produced
identical [summaries](baseline.json). Amulet of Health and Staff of
Healing preceded the other 138 requests. Each request supplies a
qualifying recipient and an uninterrupted interval to isolate capacity.
The suite repeats the previous lifecycle and capacity answer hashes,
25,080 ordered rank splits and 174 compiled program checks.
