# Install conditional sequences without changing existing encounter grants

[Preflight](https://github.com/Drakosfire/DungeonOverMind/pull/1000) ·
[Replay](../posture_sequence_worker/README.md) ·
[Summary](summary.json) · [Single catalog](../../../catalog.csv)

The two controls and three transfers joined the 246 existing owners.
The candidate release has 350 programs, including 67 sequences. No new
owner, target fact or attack profile was necessary. The earlier
installers accepted both sequence shapes unchanged. Twelve negative
checks rejected altered parent or child fingerprints and missing or
changed target facts. The installed binary matched the six replay sets.

The first four releases can be reconstructed without subjects. The
fifth contains the actors' size, speed and immunity evidence. Rebuild
the earlier actor/action subset and its previous chain, then include
the corresponding subject subset when verifying that generation.
A subject-free digest alone cannot recover that release. Never make
new actions available to a historical pin. Keep Buddy admission pending
until it can also preserve provisional effects and atomic settlement.

## Reproduction

Use SRD 5.2.1 at RulesIngestion 6e77e0b and DungeonOverMind 1a42649b.
Follow the replay environment above, with the attacks binary beside
PROBE and the Buddy attack bundle from 0779acfb87c9. The plan pins
the compiler, engine, serving revision, bundle and binary. Use fresh
output directories. Each run also checks the candidate through stdio.

```sh
for seed in 17 93; do
  PYTHONHASHSEED=$seed python3 -m "${F//\//.}.posture_sequence_roster.study" "$OUT/$seed"
done
for file in owned_attacks.json owned_attacks.sha256 summary.json; do
  cmp "$OUT/17/$file" "$OUT/93/$file"
done
```

Receipts 3890b1d79fdbd7d4d7cd8c90 and 6e684676c7da3837351928a0
matched byte for byte on those three files. Only the first run's
candidate is needed for the Buddy port.

## Service checkpoint

Reproduce the frozen research on RulesIngestion 8d7d564 with the original
catalog and Buddy pins above. The subsequent catalog replay verifies all
three summaries and their inputs against that pre-update catalog digest.
Run `python3 -m pytest tests/semantic_lifting/test_attack_dependency_catalog.py`
from RulesIngestion for the updated [single catalog](../../../catalog.csv).

[Service](https://github.com/Drakosfire/DungeonMindBuddy/pull/10625)
and [wizard](https://github.com/Drakosfire/DungeonMindBuddy/pull/10628)
carry target facts across child choices. A later attack can depend on a
previous hit before anything is saved. Keep the posture provisional per
target, ask for proximity per relevant attack and settle the entire sequence
once. Reusing the last target alone fails when the third attack returns to
the first target.

Five parent notes changed across 5,605 entries. Two uniform and three
free-choice actions bring coverage to 50 uniform and 17 free-choice out of
181. Three transfers required only Gold changes after the controls. The
original held_child screen describes the earlier dependency check.
114 sequences and 146 strikes remain held. A one-of-each requirement
cannot use unrestricted choice. This checkpoint credits service replay
only. It grants no monster completion or production verification.
