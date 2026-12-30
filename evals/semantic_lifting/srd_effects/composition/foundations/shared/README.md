# Shared mechanical proof

[Existing goal](../../../../../../Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md) · [Single catalog](../../../catalog.csv) · [Plan](plan.json)

The previous population probe only assigned a verdict to lists, grants,
sources and standard actions. No shared clause could pass. Preserve that
frozen observation. Use the original [line identities](../party/clauses.txt)
to ask which decisions actually cross the service boundary.

Source declarations attach evidence and structured terms to existing Gold
nodes. Expressions starting with # are resolved on those providers. Other
choices are manually reviewed interpretations of source prose. Publish
and reopen the graph, delete each required relationship in turn, and
emit a pinned h4.action/1 artifact. No clause numbers, expected outputs,
PC identities or spell names select operations in Rust.

The service fixture accepts only installed, trusted decisions. Check
every missing input, compare typed expected values outside the worker,
persist on disposable App Postgres, retry, reject a stale revision,
reopen, undo and reapply. Server history keeps a source and subject.
Only explicitly bound results change entity fields. A receipt alone
does not authorize a resource debit or switch a live game to this provider.

The first 17 clauses exercised 50 provider edges, 34 successful decisions
and 18 invalid examples. A Dexterity modifier can be negative. Count
training once even when a tool and skill both qualify. The character
composition controls still own full choice validation, including the
alternative +1/+1/+1 pattern. Treat a GM ruling and its authority as
inputs rather than inferred decisions. The existing Fighter and Wizard
attack paths and earlier resource checks remain regression controls.

## Qualified result

The two final runs matched byte for byte for all five files in
[expected.sha256](expected.sha256). Preflight receipts
`b104c59b0b1ac98c0a1b8264` and `67cd2a2154d76582695b8b9b` used seeds 17 and 93.
The [original population experiment](../population/README.md) still reports
45 unverified shared requirements. This follow-up verified all 45 against
explicit examples in an isolated Combat service. The eight conditional
clauses in that 53-clause comparison remain outside this count.

| Slice | Original lines | Evidence |
| --- | --- | --- |
| Proof contract | All 45 | [Compiler](../../../../../../semantic_lifting/shared_terms.py), [observations and checks](study.py), [expected outcomes](examples.py) |
| Character and turn authority | 2–14, 24, 27, 103–104 | [17 clauses](actor.py) covering identity and scores through turn budgets, spending, rulings and ties |
| Movement and interactions | 15–17, 25–26, 105–106 | [7 clauses](motion.py) covering travel, visibility, opportunity, unarmed choices, escape and terrain |
| Conditions and life | 18–21, 107–119 | [17 clauses](impact.py) with [native histories](native.py) for damage, death and stabilization |
| Recovery | 22–23, 120–121 | [4 clauses](rest.py) with clock, interruption, resumption and ledger checks |

The program exposes 27 terms with 140 outputs. Every output is checked
at least once. Structural fields such as the life prefix digest are
checked for continuity. Each of 134 separate provider removals broke
compilation, and all 2,922 single input omissions were refused.
Of 212 initial queries, 59 were held without a write. The 153 successes
were saved, retried, reloaded, undone and reapplied. There were 35 additional
continuations. 44 initial successes also wrote entity fields. The other
109 persisted source-scoped decisions such as checks or choices. A recorded
choice alone cannot enforce a future action. This proves the isolated service path. Browser interaction, complete
characters, all permutations, arbitrary source combinations and live admission
remain outside the study.

The [catalog](../../../catalog.csv) has one new column, `shared_proof`.
The prefix is the digest of trace.json. `actor:2-27,103-121` links the 311
entries in first-level scope to the common actor requirements. `source:N`
identifies one of five existing entries directly cited by a shared clause.
These are navigation links. They grant no capability to a spell or item.
Removing that column reproduces all 1,875 original rows byte for byte.
Keep the 339 spell verdicts and class-specific gaps independent.

## Findings and limits

* Background eligibility is a set constraint. Asking whether just one
  increase was allowed missed duplicate selections and illegal totals.
  Test both the split and uniform distributions. Selection and grant
  legality still belong to the population layer.
* A turn boundary and a movement segment differ. Preserve distance already
  spent across the intervening action, even if the next segment uses
  another speed. A visible voluntary exit can route to a Reaction. The
  host supplies space, visibility and permission. No map is inferred.
* A wake event must preserve independent Prone and cannot restore broken
  concentration. The next saved step pays the standing cost. For an
  attack, a miss differs from a hit dealing zero. The strike input is
  the observed qualifying dice count and total. Installed attack providers
  retain per-die checks. Gold configures conditions, thresholds and
  consequences. Host observations include applicable sets and source roles.
* [Native life replay](native.py) runs the installed policies on each
  ordered history prefix before the service run. The port joins the
  projected state to the prior saved prefix and checks policy and subject.
  It never trusts a client health patch. A melee knockout instead uses
  the one-HP choice and separate aid or short-rest exit. The control uses
  the explicit rest exit from knockout_recovery. The shorter glossary
  wording omits it. Keep unrelated causes active.
* Total elapsed time and uninterrupted segment time answer different
  questions. A long rest interrupted after an hour can pay short-rest
  benefits. Two resumed interruptions require ten hours. Past sleep does
  not establish current unconsciousness. Observe present activity separately.
* Ten probes fed the saved occurrence into the installed funding path
  for depleted Second Wind. Five restored one use, one restored two
  and four left the ledger untouched. Positive cases checked version,
  reload and refund. The projection and ledger tests use separate writes.
  A production command would need atomic coordination. A pin cannot be
  mutated. Create a distinct test pin and persist placement at encounter
  creation, since copying placement into memory loses it on reload.
* The installed level-one Fighter and Wizard control still resolves a
  Light Crossbow for seven damage and one bolt, and Fire Bolt for four.
  Substituting the Fighter for the caster fails. These are separate
  regressions, as are the ordinary economy and spell controls.

## Reproduce

Use the authorized Gold and SRD files with the hashes in [plan.json](plan.json).
Set GOLD and SRD to their absolute paths. Set R, M, E and U to absolute
checkouts of RulesIngestion (6eca8c72), DungeonOverMind (703e855a),
RulesEngine (cacd3353) and DungeonMindBuddy (3d6669af). Use an isolated
Buddy checkout with its own disposable app database, normal test dependencies
and Python 3.13. Keep generated data private. The gate writes receipts to
DungeonOverMind. A shared checkout must never run concurrent studies.

```bash
set -eu
export GOLD SRD U
export PATH="$U/.venv/bin:$PATH"
export PYTHONPATH="$R:$M/Research/preflight"
work=$(mktemp -d)
export BASELINE="$work/original.csv"
export CARGO_TARGET_DIR="$work/target"
h=evals/semantic_lifting/srd_effects
proof="$R/$h/composition/foundations/shared"
git -C "$R" show "b23fb6e:$h/catalog.csv" > "$BASELINE"
(cd "$E" && cargo build --locked --features controls --bin consequence-probe --bin life-replay --bin attacks)
export PATH="$CARGO_TARGET_DIR/debug:$PATH"
(cd "$U" && ./run app-db start)
for seed in 17 93
do
    PYTHONHASHSEED="$seed" python "$proof/study.py" "$work/$seed"
    (cd "$work/$seed" && sha256sum --check "$proof/expected.sha256")
done
diff -qr "$work/17" "$work/93"
(cd "$U" && ./run app-db down)
```

Read `trace.json` by clause number. Its checks link sources, terms and
per-example hashes. `cases.json` carries the observations only, while
`actual.json` holds the ordered service results. Compare `life.json`
for native timelines and `program.json` for the exact artifact.

This work includes material from the System Reference Document 5.2.1
by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd.
The SRD is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
