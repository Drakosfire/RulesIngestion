# SL4 · Sleep alone from automatic SRD ingestion

2026-12-21. **14/14 exact snapshots and 14/14 renamed controls** after
scope composition. The direct model result could not compile. This is
one tuned development case. No graph admission or live Combat change.

## Reproduce without inference

Start with [SL3 and the SL4 environment](README.md). Use the registered
srd-auto-effects experiment and [pinned inputs](automatic.json).
The working directory is the RulesIngestion checkout. The private run
directory on the research host is under Projects/.codex/sl-sleep/scratch/sl4.
Use a fresh report filename each time. Keep the original inputs read-only.

```bash
export RUN="$HOME/Projects/.codex/sl-sleep/scratch/sl4"
python -m scripts.discover_effects "$RUN" --plan "$RUN/qualification-plan.json" \
  --compose --qualify "$RUN/replay-$(date +%s).json"
```

Use Buddy's environment. The qualification plan is automatic.json plus a
repeat_reason documenting the offline composition test. No key is required.
The gate checks the ZIP digest. Discovery reads only 3B and cached
request fingerprints for object, edge and mechanics caches. The command
checks the reconstructed candidate against candidate.json before opening
the reviewed graph and original cases for scoring. These caches are local.
A fresh model run can differ. Use --infer only in a separate metered run.

## What to inspect

Of 26,514 automatic proposals, 24,425 passed binding checks. The inventory
had 2,100 headings and nine seed claims. The librarian returned the seed
plus 18 headings. Count only dependencies against the limit. Conditions
had no exact heading. The remaining 17 plus Sleep yielded 125 proposals.
The original exact string join alone missed cross-entry dependencies.
Precision L measures retrieval. Its saved questions do not test this cast.

| Evidence IDs in assembled.json | Relationship |
| --- | --- |
| 163.12, 163.16, 179.02 | Spell and concentration duration |
| 163.17, 163.18 | First failure grants Incapacitated until the end of the target's next turn. A second failure grants Unconscious for the duration. Success leaves the whole spell lifecycle unspecified. |
| 163.19 | Damage or a nearby actor's waking action ends that target's effect |
| 163.20, 007.04, 187.20, 005.16 | Specific automatic success versus voluntary failure under exception precedence |
| 179.09, 179.03 | Incapacitated ends its holder's concentration. Loss ends the dependent effect. |
| 191.00, 191.01, 191.03 | Unconscious entails Incapacitated and Prone. Prone persists. |

The final reviewer abstained on both priorities. Preserve that dissent in
unresolved. With --compose, require the automatic outcome inside the
entry and disjoint general choice and exception-principle evidence outside
it. Derive priority separately for each stage. This scope test is a
heuristic. A different heading alone cannot establish general applicability
in an unfamiliar book. The validator checks identities, evidence references
and structural consistency. Semantic support still warrants review.

SL3 supplies the ownership and cleanup conventions for this profile.
The actor losing concentration must own the maintained cast for it to
end. Remove only that cast's grants. Preserve independent conditions.
This does not settle every independently timed condition in other spells.
All nine compiled program fields matched. The supplied automatic-success
flag bypasses trait evaluation. The two trait phrases correspond to
does_not_sleep and immune_to_exhaustion by inspection. No eligibility
engine, generated rolls, geometry, new timing system or runtime was tested.

## Failure ledger

The initial heading limit failed before extraction. Reuse the object
response. The following six prompt versions all stopped before replay
without composition. Never count an unrun snapshot as a wrong outcome.
Use the corresponding subdirectory and --revision N to inspect a prior
cache. The first report is qualified-first.json in the parent directory.

| Revision | Directory | First blocking gap |
| --- | --- | --- |
| 1 | first | Missing repeat failure. Also asserted an unsupported lifecycle. |
| 2 | second | Timing mixed into condition identity |
| 3 | third | Timing subject was a condition instead of the target |
| 4 | fourth | Missing typed lifecycle despite a correct uncertainty note |
| 5 | fifth | Missing concentration break |
| 6 | run root | Missing initial priority and also repeat priority |

Revision 6 reused unchanged for composition. No merged model responses
or manually inserted facts. Prompt revisions clarified fields and coverage
after inspecting failures. The vocabulary is constrained to the existing
two-save profile including its stop events. Freeze it for a withheld test
before making transfer claims. Remove a required premise, corrupt a quote
or overlap general and local scopes to check rejection.

- Discovery receipt `0f849811e17c1c5661c8a45da`
- Candidate SHA-256 `7555b0683534c56e690163b5ea24f3046043efbea06ad747c13aa38fd4352722`
- Composition receipt `f5edc25a218fd2fcd32badf2`, report composed.json
- 13 metered calls including retries, OpenRouter DeepInfra FP8,
  deepseek/deepseek-v4.1-flash-1017. Recorded cost $0.014312 rounded.
  Qualification used zero remote calls.
