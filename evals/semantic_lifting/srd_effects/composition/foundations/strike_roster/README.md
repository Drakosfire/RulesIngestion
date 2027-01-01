# From owned attacks to selectable creatures

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/950) ·
[Worker](../strike_worker/README.md) · [Catalog](../../../catalog.csv)

### Goal

Bind each independently resolved attack to a selectable creature
with a verified title, AC, HP and component witness. Prove both
Skeleton attacks before transferring to the other owners. Hold any
conflict and retain the earlier proof of every action. Reject name
matching, replacement of custom statblocks and whole-monster credit.

### Result

The 152 monster roots behind 169 resolved attacks have verified starting
values. Eight already supplied AC in either of two fields, four had HP,
and only two had both. Each [reviewed pair](values.json) is keyed by
the physical owner heading. The verifier checks the frozen PDF, the
exact heading's column, both numeric cells and all prior typed values.
The starting values and cell positions qualify a source locator in
the existing graph. Putting them directly into an attack's signed
inputs would have invalidated proofs for an unrelated change.

The first check incorrectly assumed every number was 12 or 13 points
to the right of its label. Seven AC and eight HP cells failed. All
304 cells sit 12 to 15 points to the right. Seven blocks need one
point of vertical tolerance. A second match fails even if equal.
Nothing in Buddy reads text or estimates a starting value.

The same Skeleton owner on page 325 binds the two page 326 attacks,
with 14 AC and 13 HP. Frozen projection transferred to 167 further
attacks, including 12 dual deliveries in the combined 181 modes.
Replacing the actor and recomputing the program digest failed in all
169 attempts. Reopening the graph retained all 178 earlier programs,
all owned programs and the same holds. Receipts db7d8f1f375e1e3181aa4df3
and f2c2887132c198b1b1ae2b3e match byte for byte on the three products.

The runtime projection includes no source prose. Each action has a
page, position, title, executable body and digest. Select an exact
reviewed definition. A similarly named manual combatant has no claim
on it. Starting AC and HP do not prove traits, defenses, recharge,
variants or any of the 260 held attacks. Require host decisions for
unknowns. Keep live persistence and complete monster credit separate.

### Reproduce

Use [the replay environment](../strike_worker/README.md) and its
compiler results. Use DungeonOverMind 5af9156b, keep RulesEngine at
97544693 and select unused output names on Projects.

```sh
export NJENG=9754469347044cd7e2b198400d255449db1cf6f9
export NJI="$ZZ/pre-strike-roster.csv"
git show f00de556:evals/semantic_lifting/srd_effects/catalog.csv > "$NJI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.strike_roster.study "$ZZ/strikeRosterB$seed" || exit 1
  cmp "$ZZ/strikeRosterB$seed/summary.json" "$F/strike_roster/summary.json" || exit 1
done
for name in projection.gold owned_attacks.json
do
  cmp "$ZZ/strikeRosterB17/$name" "$ZZ/strikeRosterB93/$name" || exit 1
done
```

Only the compact derived roster and program set are for installation.
The full graph stays in private research storage. See the
[summary](summary.json) for independent graph, bundle and body pins.

This work includes material from the System Reference Document 5.2.1 (“SRD 5.2.1”) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.

### Installed worker parity

Build [RulesEngine #153](https://github.com/Drakosfire/RulesEngine/pull/153)
with the same dependencies. Use a new disposable installation. Both the
release and its checksum are reviewed local inputs. The checksum detects
drift and does not authenticate an untrusted directory.

```sh
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --locked --offline --features controls --bin attacks) || exit 1
install="$ZZ/strike-test-install"
mkdir "$install" || exit 1
cp -a "$FCR/apps/live_control_server/services/attack_bundle/." "$install"
cp "$ZZ/strikeRosterB17/owned_attacks.json" "$install/"
sha256sum "$install/owned_attacks.json" | cut -d' ' -f1 > "$install/owned_attacks.sha256"
python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.strike_roster.verify_install "$NWTARGET/debug/attacks" "$install"
```

The two controls settled 23 and refused 32. Remaining profiles settled
1,988 and refused 2,864. Every outcome replayed exactly and both trace
digests matched the offline baseline. A foreign release, inline
programs, surplus envelope field and unknown action all failed. This
comparison changes only the transport. No Buddy save or live credit.

### Combat service and selection

[Buddy #10592](https://github.com/Drakosfire/DungeonMindBuddy/pull/10592)
used the reviewed bundle with the installed worker. The harness exercised
both Skeleton attacks and every additional delivery against the same host.
Each of the 181 modes hit, allocated damage, spent an action, refused a
second use and restored the target and allowance through Undo in memory.
The Skeleton boundary cases also cover a miss, resistance, critical dice,
temporary HP, stale input, invalid direction, actor conditions and retry.
The separate authenticated database test uses a worker double. It covers
explicit selection, counterfeit definitions and releases, immutable source,
prompt cancellation, save, lost-response retry, reopen and Undo.

[Buddy #10593](https://github.com/Drakosfire/DungeonMindBuddy/pull/10593)
adds selection and action controls. Loading a menu does not prove that any
one action executed. The catalog records the service result for the 169
action lines. The 260 remaining attack lines and all owner completion
statuses stay unchanged. The 167 transfers measure changes to Gold after
the compiler freeze. The installed worker and Combat integrations required
their own software changes.

To reproduce, use the Buddy merge of #10593 and the installed worker
above. Compare the bundle to this directory’s summary digest before
running the focused worker suite. Use the disposable application database
for the saved roster test. In RulesIngestion run the printed attack,
owned strike, strike roster and catalog tests under tests/semantic_lifting.
The catalog replay compares the frozen input and regenerates the service
annotation. No generated roster or separate catalog is maintained here.
