# H4 · Graph-only comparison after common execution

[Results](RESULTS.md) · [Goal and admission](https://github.com/Drakosfire/DungeonOverMind/blob/07cea6c5/Research/preflight/srd-held.md)
· [Prior replay](../common/README.md)
· [Earlier assertions](../remaining/additions.json)

Use the common rebuild environment at e84ba4ea, including U, OUT, S,
OM, M32, A, BB, RE and COMPOSE_BIN. Use the exact retained rebuild-17
and Gold files. Keep new outputs at a private, unused prefix. From
RulesIngestion run the following with the locked dependencies.

    MOD=evals.semantic_lifting.srd_effects.composition.held
    python -m $MOD.run
    PYTHONHASHSEED=17 python -m $MOD.run "$private/a"
    PYTHONHASHSEED=71 python -m $MOD.run "$private/b"
    cmp "$private/a" "$private/b"

## Review map

* assertions.psv names a supported owner for each held root, its cast
  scope and one explicit necessary fact. A bare predicate asserts presence.
  These are manual, partial authoring proposals, never extracted answers.
  A cast scope describes the overall application, not permission to resolve
  later events. Unsupported roles stay visible. No field implies that
  all of the other obligations are satisfied.
* overlay.py reuses the 31 still-held earlier fact sets and seven span
  bindings. links.json adds eight verified header joins plus typed growth,
  save and attack links. Compare span digests and adjacent title identity.
  Preserve the original locator as a qualifier. Only the Water Walk
  header lacked fields. Its range fragment also matches Water Breathing.
  Resolve by source order and owner, never page number alone.
* The entry arm tests ownership, timing, subject and attack roles,
  including the prior facts and four new capacity facts. The full arm
  adds the remaining individual mechanical predicates. Both reopen
  through the original producer. A closed reader can reject additional
  fields, so preserve both sets of stops. No test relaxes a reader.
* run.py invokes the same compile_all on all 339 roots in both arms,
  repeats with opaque identities, compares the protected programs and
  proof and runs the original behavioral checks on the full output.
  It must lose three known programs when their roles are removed.
  A novel output stops the run for a separately reviewed behavior test.
  The scorer cannot award success from construction alone.
* Treat clock and target-count results as components. Only positive
  integer rounds and slot vectors exercised through level nine with
  invalid-slot refusals count. Review unresolved clauses in the catalog
  separately. A refusal is specific to this encoding.

## Reference isolation and damage diagnostic

Use the same environment and input prefixes after the complete run.

    python -m $MOD.check "$private/a"
    PYTHONHASHSEED=17 python -m $MOD.check "$private/a" "$private/check-a"
    PYTHONHASHSEED=71 python -m $MOD.check "$private/b" "$private/check-b"
    cmp "$private/check-a" "$private/check-b"

check.py partitions the roots stopped at incomplete ownership so no two
in a group refer to each other. For each group it withholds just the new
semantic annotations on the other held owners. It keeps the original
references, every preexisting owner and the full baseline. The damage
probe starts again from the unpartitioned treatment. Review damage.json
against the six cited owners. The checks require reopening each revision,
reproducing the original refusals before the intervention and retaining
identical compiled output across all roots. Any change to a program
requires separate review. This diagnostic only measures reader stops.
