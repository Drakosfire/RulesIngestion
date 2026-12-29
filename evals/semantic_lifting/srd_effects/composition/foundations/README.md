# Standard actions from the existing menu

Use the same IT, BU, PYTHONPATH and DUNGEON_RESEARCH_ROOT as the sibling
activated/projection study. Pin the input bundles to the plan, including
the pre-existing equipment and economy programs. From RulesIngestion run

    for seed in 17 71; do
      PYTHONHASHSEED=$seed python evals/semantic_lifting/srd_effects/composition/foundations/study.py "$IT/standard$seed"
    done
    cmp "$IT/standard17" "$IT/standard71"
    cmp "$IT/standard17.proof" "$IT/standard71.proof"

The registered input is the earlier frozen feature transfer. The added
relationships attach providers to an existing Gold menu. The compiler
reopens the published graph and resolves the same actions for ordinary
and granted use. Alternative keys point back to the existing verified
sheet witness. A repeated word on a sheet gives no permission. A paid
activation keeps all its additional terms in the original grant.

The first reconstruction lost Attack by filtering out qualified edges.
Gold already labels all twelve choices with listed_action. Use that role.
715922e4f7200f34654e5580 and d930b93c1bc7755810fd87b0 recovered the menu.
After moving the cost links into Gold and checking for lost forms,
81cbce0a406f2d3cfa8b2534 and bfcef8ca84925a0a11d62cf9 agreed byte for
byte on twelve action roots, three grant references and 63 provider links.
The count includes shared providers and does not measure execution.
This projection includes the synthetic transfer reference. Buddy must
restrict it to installed, verified grant keys. No training or inference.

## What the twelve choices buy

The final two runs, 53ecc671a60457cca8bc5640 and 67807a7210832adfb678f9cf,
produced the same graph and program in [control-proof.json](control-proof.json).
The installed program has 24 forms across the twelve choices and incidental
operations. The standard program chooses a cost, observations, consequence
and clock. Equipped weapons, spell eligibility and item consequences still
belong to their existing providers. Passing a name, a class or a spell menu
alone never supplies those facts.

The [single catalog](../../catalog.csv) records the scope of the ordinary
action, with one row per existing Gold root. Six have a constructed standard
form and six retain explicit limits. All twelve have a path through Combat.
Attack still has equipment and mastery limits. A concentrating target holds
an unsupported unarmed damage transition for table resolution. Magic needs
an admitted and granted provider. Ready supports an action-time spell with
the ordinary target protocol. Specialized paths such as recovery, timed grants,
Sleep and summoning retain their existing casting flows. Utilize supports
table rulings and independent admitted providers. The GM reports unobserved
reveals and clears the Influence wait after fictional hours pass. No path
infers geometry or social intent. The comparison changed only the twelve
roots and Cunning Action. All 339 spell decisions and 38 weapon rows agree
with the previous catalog.

## Reproduce the consumer proofs

With RulesEngine 17865c9f3f1b61c5feb993a20b4cf95f042a7901 run the library
suite and build the attacks binary. In Buddy set BUDDY_ATTACK_WORKER to that
absolute path, compare services/attack_bundle/standard.json under
apps/live_control_server with the result above, and run

    python -m pytest -q tests/test_standard_actions.py tests/test_activated.py tests/test_action_economy.py tests/test_live_attack.py tests/test_item_actions.py
    cd apps/live-control-ui
    npm run typecheck
    npm run test -- src/players/StandardActions.test.tsx src/players/Inventory.test.tsx src/combat/AttackCast.test.tsx

The level 1 controls have the same menu and one attack. The Fighter hits
AC 14 with 9 + 5, deals 7 and spends one bolt. The Wizard hits AC 15
with 10 + 5 and deals 4 with Fire Bolt. Substituting the Fighter facts
for the verified spellcaster fails. Test natural rolls, movement after
speed changes, prone cost, escapes, one-use aid and concealment, area
save isolation and GM choices separately. Check the same persisted
effects after reload and Undo. A prepaid last slot stays spent after Undo
of release. Undo of preparation follows the slot writer. Back and unlock
must never borrow a future hold. The processed time boundary matters even
after a retcon is unlocked.

For Bonogo compare the ordinary and verified grant receipts for Dash,
Disengage and Hide. Each pair produces the same term. Only the allowance
differs. The paid maneuver still owns both its movement protection and
its independent armor interval. Verify its cost separately. For the
[synthetic Monk](../activated/projection/README.md#repeat-in-an-isolated-buddy-checkout)
repeat the three-file data substitution with the same Rust binary,
standard program and Buddy code. Use the key from immediate._features
in standard_actions.inspect and settle the ward form. In the sheet open
Standard actions, then Patient Defense and Disengage. The observed result
was one Bonus Action spent, one attack available, AC unchanged at 19,
and Disengaged. Monk 1 / Fighter 1 failed the source check. Only the
free Monk option was tested. The production data does not install it.

## Things the integration probes caught

* Filtering all automatic effects out of the manual modifier list also
  hid concentration for a held spell. Ask about maintenance separately.
  Damage can end a held spell even though it never modifies an attack.
* A granted choice can disappear from the available operations after
  spending. Look up the underlying budget to explain why. The first
  transfer displayed an unknown activation cost after valid payment.
* Keep roll observations at the target step. Dodge needs the observer's
  sight, Prone needs distance. A retry cannot repair missing observations
  if the wizard already discarded the editable target step.

Repeat the [catalog refresh](../linked/README.md#refresh-the-shared-catalog)
and run tests/semantic_lifting/test_h4_catalog.py and test_ordinary.py.
The projection checks the relationship and program proof digests. The
catalog remains an assessment output and supplies no runtime decisions.
