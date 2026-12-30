# Which constructed spells reach Buddy?

[Single catalog](../../../catalog.csv) · [Frozen comparison](plan.json) · [Test witnesses](actual.json) · [Accepted sheet control](../binding/README.md)

The shared route is the union returned by the two pinned readers in
`combat_cast.bind`. A source can qualify through an embedded grant or
through worker permission evidence. A funded action can exist independently.

| Check | Observed |
| --- | ---: |
| Spell identities in reopened Gold and catalog | 339 |
| Constructed offline | 165 |
| In shared sheet route | 45 |
| With real worker proposal in isolated controls | 45 |
| With matching saved result after schema round trip | 45 |
| Distinct spell and printed source pairs saved | 54 |
| Constructed outside the shared route | 120 |
| Partial or held outside it | 2 + 172 |

The funding reader also names nine spells. Four overlap. Five are outside
the shared route. Funding presence alone says nothing about full execution.
This test makes no negative claim about separate historical flows such as
Sleep or Summon Fey. No change to grant eligibility, Gold or production.

## What changed our understanding

A file search undercounts supported grants. Direct permission probes
qualified 99 of 105 rows. Every fabricated source was refused. For the six
other rows, the worker does not load the embedded grant array from the roll
grant artifact in its permission table. Buddy already accepts these exact
embedded sources and the transaction controls saved each. Three returned
source holds and three returned inspection. Unifying authorizations later
must preserve these six. Synthetic single-class and origin facts isolate
the permission check. They do not establish complete legal builds.

Rebuilding the binding projection and replaying the twelve sheets reproduced
the prior receipt byte for byte. That covers a different population from the
249 passing tests in ten Buddy modules. The latter include synthetic accepted
readings, in-memory storage and stubbed authorization. We observed only
proposals that called the real worker and saves tied to a real binding, cast
ID, revision, request digest, receipt and artifact. The returned encounter
must round trip through Buddy's schema.

Existing controls reached that save boundary for 41 spells. For Acid Splash,
Chill Touch, Eldritch Blast and Sacred Flame, reuse an existing damaging
proposal's input values on a pinned active actor. Ask for fresh request
IDs, submit through the handler, retry and check that the revision advances
once. Select cases by missing proof and supported inputs. No identity
switches. Earlier selection by first example accepted a miss. Require a hit
or HP reduction to choose these additional fixture controls.

This is one or more observed paths per spell. No claim of exhaustive
scaling, complete lifecycle, current browser rendering or database reload.
[Historical signed-in casting](https://github.com/Drakosfire/DungeonMindBuddy/blob/b1c330b5085b/Docs/Reports/REPORT-H5-casting.md)
and [the twelve-character check](https://github.com/Drakosfire/DungeonMindBuddy/blob/b1c330b5085b/Docs/Reports/REPORT-automatic-binding.md)
remain separate evidence for the named releases.

## Reproduce

Use clean Buddy b1c330b5085b and RulesEngine c286e794 checkouts as U
and E. Set M to DungeonOverMind with [registration 679](https://github.com/Drakosfire/DungeonOverMind/pull/679).
Use Buddy's test Python environment with RulesIngestion dependencies, a
populated locked Cargo cache and the private twelve-character inputs in F.
The worker build needs the controls feature. Keep all sheets and raw logs
private. Set OUT to a fresh private directory and HG to the
[locator projection](../source_locators/README.md). From RulesIngestion run

```bash
export AB="$U/apps/live_control_server/services/attack_bundle"
export HI="$OUT/original.csv"
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
d=evals/semantic_lifting/srd_effects/composition/foundations/host_coverage
git show 7b96903:evals/semantic_lifting/srd_effects/catalog.csv > "$HI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/hc$seed" || exit 1
  cmp "$OUT/hc$seed/actual.json" "$d/actual.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_host_coverage.py
```

Both seeds agreed. The runner hashes each Git revision with its trailing
newline and the sorted sha256sum listing of the complete bundle. Recheck
those pins after the run. Preserve the exact baseline rather than substituting
a newer catalog with the same headline totals.
