# First-level character construction

[Goal](../../../../../../Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md) · [Single catalog](../../../catalog.csv) · [Prior grant replay](../capabilities/README.md)

`semantic_lifting.selections` owns finite subsets, point budgets, score
observations and adjustments. Its independent fixture uses two scores,
three dice and a different cost function. `semantic_lifting.first_level`
binds these operations to the pinned SRD Gold nodes. The SRD-specific
join reads the class overview, first progression row, core traits, skill
identities, background and species tables, spell lists, feats and equipment.
It retains the package and the purchase ledger separately. Prices are
copper per printed unit or bundle, including ammunition.

Call `Space(graph.nodes).build(job,kind,bg,method,base,delta,choices,basket)`.
Base and delta use STR DEX CON INT WIS CHA order. Methods are array,
budget or roll. The optional rolls argument checks six groups of four
dice before assignment. A score alone cannot prove a die was rolled.
The SRD does not require spending all 27 points. Background adjustment
allows seven assignments including one point to all three. Increases
cannot raise a score above 20.

The result contains the validated selection and the source, options and
cardinality for each applicable question. A missing answer, unknown key,
duplicate within a subset or overdraw raises Illegal. Only the research
generator passes witness=True to fill unanswered questions. Never default
a player's decisions from a witness. Revalidate every generated witness
without that flag. The source does not prescribe a replacement procedure
for all overlapping proficiencies. Keep both sources, apply proficiency
once and surface the overlap. An evil alignment requires a GM check.

The ruleset still supplies reviewed names and constraints for prose-only
choices, including the available origin and fighting style feats, giant
ancestry and first-level invocations. A prepared spell and a book entry
are different. A conjured Tome is conditional, a list never grants its
entire contents, and a second Magic Initiate requires another list. Adventuring
gear variants, class kit descriptions and shopping units retain their
Gold identities. Ownership alone does not imply that armor is worn, a
weapon is wielded, a scroll can be used or a focus is accessible.

[Boundary cases](boundaries.py) run in the population comparison. No
complete-character credit follows from domain validation. The population
is restricted to the published SRD without optional non-SRD backgrounds,
GM custom grants or later advancement.

This work includes material from the System Reference Document 5.2.1 (“SRD 5.2.1”) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.

## Composition checks

`Projection(space).actor(validated_input)` revalidates without filling
missing choices. It returns actor facts and per-occurrence access paths.
A list member, book-only entry, prepared spell and conditional Tome grant
are distinct. A free use belongs to one grant. A slot belongs to its
progression. Pact and ordinary recovery are different. Do not deduct
costs here. Only an admitted runtime and a fresh Combat turn can do that.
The projection does not treat possession as proof of an equipped state.

[Prior comparison](prior.py) adapts the original choices and compares
the twelve sets of scores, HP, possible selected AC, initiative, speed,
sight, purchase balances, saves, skills and spell occurrences including
book-only entries, effective ability, attack and DC. Exact equipment
identities matter. A suffix search for Leather Armor also matched Studded
Leather Armor. Match the full slug under its equipment category and
require one result. Keep arrow bundles distinct from their contents.

[Composition checks](boundaries.py) include the same spell from two
sources, two feat instances with no slots, two with a shared Pact slot,
Tome access, conditional ritual access, order-specific training and
lineage overrides. Reviewed configuration still supplies some prose
qualifiers. These are research projections, not an accepted sheet.

## Outcome

[Research registration](https://github.com/Drakosfire/DungeonOverMind/pull/660)
· [Preflight](plan.json) · [Output checksums](expected.sha256)

All twelve controls round-tripped. No whole character is certified. The
shared rules alone contain 45 obligations for which this comparison has
component evidence without an end-to-end proof. No inference about failure
of an existing implementation follows from missing proof.

| Measurement | Result | Meaning |
| --- | ---: | --- |
| Class × species × background | 432 | 12 × 9 × 4 |
| Standard array | 2,177,280 | 720 assignments × 7 increases for every base |
| Point buy | 191,587 | Legal ordered vectors of 262,144 tested, including unspent points |
| Rolled score | 1,296 | All four-die outcomes checked, then low and high six-score witnesses |
| Distinct reconstructed configurations | 10,571 | Strict revalidation of each generated choice set |
| Observed option identities | 1,049 | Every encountered source, input field and option exercised |
| Rejected mutations | 956 | Includes illegal dependent choices |
| Gold requirements | 2,582 | All referenced keys have evidence links |
| Combat projections | 10,931 | Configurations plus 36 installed selections and 324 species cross-checks |

[Score checks](witnesses.py) evaluate every adjusted standard vector and
its modifiers once per background, then evaluate HP across every class
and species. They do not call Combat two million times. The larger space
uses dependent domains. We exercised each encountered option with valid
parents, rotating subsets, varying ancestry, orders, selections, resources,
books, equipment, budget and score boundaries. This does not exhaust the
Cartesian product of every subset, assignment and purchase. Coverage can
only detect missing choices inside the reviewed domains. Fourteen of
207 priced entries exceeded the largest initial purse of 205 GP.
Equipment review includes them regardless of affordability.

### What transfers

The [obligation trace](obligations.py) has 53 shared or conditional
clauses, 60 dependencies, 12 standard actions, 120 equipment reviews,
207 purchasing units, 211 list memberships, 239 sources, 161 mastery
pairings, 80 training facts, 25 account variants and 1,414 grant variants.
A key can participate in multiple obligations. Counts describe distinct
questions, not independent rules. Use the source, condition and payment
when reading a grant. The trace keeps graph references, catalog verdict,
common program digest if present, the existing Rust and host ports, limits
and the strongest projection observed. See [the original clause map](../party/clauses.txt)
for clause numbers. Reused operations do not impose the sample's choices.

* All 84 distinct list spells and cantrips had witnesses. Exactly the 60
  constructed catalog entries produced common programs. One partial and
  23 held entries stayed outside. No change to the 339-spell verdicts.
* Of 211 class memberships, 24 matched a direct class row and the real
  worker qualified 18 more. It held 10. The other 159 were outside the
  inspected attack and save lists. Other casting paths were not assessed
  by that screen. Eligibility does not prove targeting or resolution.
* All projections exposed 12 roots, 24 forms, one initial attack and the
  correct Dash distance. The [host probe](projection.py) verified all eight
  source predicates, 18 payment alternatives and 21 distinct source,
  action and cost combinations across 12 action identities. A route can
  have several owners. Rage in this count is entry only.
* All 36 installed Magic Initiate combinations retained their four routes
  for each species, including Humans with a second independently chosen
  feat. Acolyte covers Bard, Sorcerer and Warlock. Sage covers Cleric.
  These are restrictions in the installed selection profile. Legal choices
  extend well beyond it. Of 1,414 grant variants, 46 matched an observed
  source, action and price. That match does not certify every ability,
  class or condition variant. The other 1,368 lack that match on this
  funding path, including ordinary class spells served by other readers.

### What to preserve

Checking only the first legal subset missed five Rogue Expertise options.
Vary the proficiency parent before varying Expertise. An absent resource
pool can also mean a ritual. The first adapter misread the Forest Gnome
ritual as an ordinary free cast. Keep time and price independent. Rebuild
the funding profile and compare canonical bytes since JSON normalizes
sequence types. The first in-memory comparison rejected an identical file.

The largest practical separation is between a legal grant and its host
binding. Feed the complete selected set, source, casting ability and
available account routes to the reader. Do not grant a list by membership
alone. Preserve separate training, equipment possession, loadout and
mastery. The existing weapon path still needs evidence of an eligible
loadout and does not execute every mastery. Additional gaps include
resource recovery in context, triggered traits and conditional actions.

These are isolated service projections using synthetic field evidence,
the existing sheet and encounter fixtures and the installed worker.
No persisted character, UI, PDF ingestion, live World or release was
changed. The prior commit and undo controls remain separate execution
proofs. Neither a matching menu nor a linked component certifies play.

### Reproduce

From RulesIngestion use Python 3.13, the Buddy test dependencies and
the pinned private inputs. Set `GOLD` and `SRD` to the files in the
[plan](plan.json), `F` to the [party outputs](../party/expected.sha256),
`E` to RulesEngine ca566eb, `U` to Buddy d9333cf0, `M` to DungeonOverMind
53f6655a and `OUT` to a private scratch directory. Build the worker with
the controls feature. The catalog used for comparison predates this report.

```sh
export AB="$U/apps/live_control_server/services/attack_bundle"
export PYTHONPATH="$U:$U/src:$PWD:$M/Research/preflight"
export BUDDY_ATTACK_WORKER="$E/target/debug/attacks"
export BASELINE="$OUT/baseline.csv"
git show 936636d:evals/semantic_lifting/srd_effects/catalog.csv > "$BASELINE"
here=evals/semantic_lifting/srd_effects/composition/foundations/population
for seed in 17 93; do
  PYTHONHASHSEED=$seed python "$here/study.py" "$OUT/$seed"
  (cd "$OUT/$seed" && sha256sum -c "$OLDPWD/$here/expected.sha256")
done
diff -qr "$OUT/17" "$OUT/93"
python "$here/../capabilities/replay.py" "$BUDDY_ATTACK_WORKER" "$AB" "$AB/funding.json"
python "$here/../capabilities/host_replay.py" "$AB/funding.json" "$F/characters.json"
```

Both scored runs produced identical files. Gate receipts were
`26f9d8e6c0fd0f4ad52836c6` and `a77723bab65556f9e9c62e2d`.
Keep generated evidence private. To investigate an individual case, feed
its `config` in `cases.jsonl` to `Projection(space).actor(config)` and
the resulting actor to `Combat(projection).project(actor)`. Use
`combat.json` for class permissions and `obligations.json` for joins.
The single catalog remains the maintained inventory.

### Read the maintained catalog

In [catalog.csv](../../../catalog.csv), filter on `first_level_scope`.
For spells the pipe-separated names index class lists only. Look up
acquisition through a lineage, invocation or feat in the grant trace.
For features the column names the relevant source family. Standard
actions and the equipment review keep their whole denominators. This
includes unaffordable equipment. An empty cell means no direct index
entry. Use `status` and `remaining` for the actual reviewed verdict.
The [existing renderer](../../reconcile/catalog.py) derives this column
from Gold and the choice domains. Removing it preserves every prior cell.
