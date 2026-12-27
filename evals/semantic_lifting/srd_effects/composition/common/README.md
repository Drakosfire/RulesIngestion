# H4 · Common execution

[Decision and parity contract](https://github.com/Drakosfire/DungeonOverMind/blob/eb0f4860/Research/preflight/srd-common.md).
Reproduce each research stage at its own commit. Use RulesIngestion
ee9f6f65, RulesEngine 3c52465 (controls builds of composition-probe
and attacks) and Buddy 33643e5e3c5 as the reference, storing both old
binaries under U as reference and attacks. OM points to DungeonOverMind,
M32 to the original Stage B edition, A to the native archive, OUT to
the prior attack report directory (attack17), BB to Buddy's attack_bundle.
Use an empty private output prefix. No text or graphs in Git.

Run PYTHONHASHSEED=17 python -m scripts.common_study h4-common-gold
with an output prefix as its last argument. Repeat with 71 and a new
prefix. Compare both the reports and the .gold files.

Both runs reproduced the report
`c0517d8be18fbedef5b8b8169772a4e836ad0104f830fee7040b5cecfd59f705`
and reopened revision
`2a53acc8fc726cbe9ae3b70019464b90581a302f7b1f27f4665d79d0984b921a`.
All 339 identities match. Nine complete linked programs, 46 outside.
Six linked actions also have runtime routes. The other nine outside
the runtime bundle include five earlier composition cases, two more
grants, and two later transfers. See baseline.offline and baseline.overlap
for the exact sets. This measures inputs only.

Retain located_by as a literal. Treating it as an entity creates a dangling
reference. Treating it as support would give a page pointer the same authority
as the verified units. The release, unit content and ordered overlay digests
survive the round trip. Repeated facts must agree including their types.

## Provider audit

Use #250's output as U/h4-common-gold-17.gold. The first diagnostic
(h4-common-scan) lost the cone condition from the runtime set and both
cone and sphere controls from the linked set. Explicit resolution,
distribution, save type, half damage and expiry facts added by later
revisions tripped the earlier closed relationship checks. Keep the
closed checks and verify each corroborating role.

h4-common-scan-v2 reproduced
`d0859f74901172f6edb8853ccdc8102a061b44ab0b8d6c9a7142690bf29ec14d`.
All 46 runtime terms matched excluding transport pins. All nine linked
digests matched. One component remains partial. The independent readers
also produced eleven composition claims including overlap. This is a
diagnostic of available providers. Behavioral replay is a separate gate.

## Compiler

h4-common-program-v4 with the same private inputs produced
`f117526ea6c51ea4f0e6543c02b2b3d2154f3a2de167bc91731db4519af0e9bc`
under seeds 17 and 71. 55 complete, Sunburst restricted, all other
roots held. Renaming all 339 identities and labels reproduced the
same operations for all 56 outputs. Attempt one exposed class lists
that key by display label. The second exposed a literal identity
check for a dispel example. Follow the role and check the referenced
entity kind. This does not authorize executing the outstanding dispel.
Attempt three passed. Four compares canonical bytes to catch type
changes such as true vs 1 and reproduced three's bytes exactly.

The compiler has no expected-spell input. An action has common funding,
availability, selection and clock terms. Its ports bind attack, save or
automatic entries to typed consequences. A dependent save can follow
an attack. Healing and removal are independent consumers.
Conflicting providers stop construction. Existing provider proof travels
beside the executable program. The comparison loads the prior catalog
only after projection. Execution parity is a separate decision.

## Existing actor solvers and staged effects

Use the controls binaries from RulesEngine #61. S/h4/lifecycle/done-sleep
provides the admitted base artifact, 14 encounters and expected traces.
The comparison replaces the executable attributes inside the original
signed envelopes and requires identical canonical input to every solver.
The bundle contributes proof, authorization and pins. It does not supply
any step operands. Rehydrate all eighteen damage definitions as well.
The real worker reads the result from an isolated temporary directory.

Run h4-common-worker-v6. Paired calls use the same request within each
test including encounter revisions and IDs. Across seeds compare the
stable proposal counts and hashes. Disposable request logs can contain
different fixture IDs. No real World, deployment or network is involved.
Both runs produced
`538249c594a6a843ee3ff13bc08604a3982646216ec92724e1dfcc9b2b64f304`.
202 Buddy tests passed and 1,715 responses matched per run. 45 actions
reached proposals under their own identities. The remaining route
reproduced all fourteen historical stage traces exactly. Count a
proposal only for its own cast, never an effect name in a snapshot.

Attempts 1–3 exposed missing pytest, source directory and sibling
checksum files in the isolated harness. Four verified all worker
responses. Five mistakenly counted later damage settlement as a new
cast and failed when looking for its grant. Six excludes later
settlements from cast counts while still comparing their responses.

## Adjudicated parity and deletion

Supply U/h4-common-scan-v2-17 and U/h4-common-program-v4-17 from the
stages above. Use RulesEngine 6d0f99b4 with controls and the reference
3c52465 binaries. Run h4-common-bind-all with each seed. Compare the
canonical reports, excluding the private worker request logs.

We froze the adjudicated comparison before deletion (h4-common-offline),
repeated after deletion (h4-common-retire), then passed all complete
programs to Rust before reading the released inventory (h4-common-bind-all).
All six reports match
`e20b5c4e824a67b6f0a508e888439db9cb06a04a880e61c5cebe833b48bf4698`.
The program comparison covers 15 complete identities. Six have independent
actor evidence too. The 197 requests include 79 settlements, 109 holds,
seven component responses without spend, one reaction prompt and one
decline. Two synthetic recombinations add zero coverage.

Compare all returned receipt fields for each historical interface. Check
program pins locally and compare their meaning across revisions. Each
reaction receives its own new context before acceptance. Keep stale
contexts stale. Earlier area and reaction inputs supplied adjudicated
totals. Preserve them and reconstruct only the earlier ordered trace
from actual hit, save and allocation receipts. The linked attack cases
independently verify the richer trace, repeated hits, recovery from
damage taken and later activation without a second spend.

The retired paths were the sequential action interpreter, the duplicate
save adapter and the old conditional dispatcher. The action factory,
resource and actor solvers, lifecycle kernel and H5 worker are required
consumers. Restoring an old interpreter to replay an obsolete envelope
would make new work depend on two execution contracts again.

## Current entry and reproduction

Start with semantic_lifting.common_program.compile_all on the reopened
graph and verified units. It takes no action names or release inventory.
The adjudicated probe reads the ports directly. For the snapshot solvers,
send the entire complete program set with bind=true. Rust identifies
the 46 applicable argument sets before the harness reads the H5 list.
Only the comparison adapter knows about the previous release envelopes.
Existing admission still enforces the original signatures.

For the final registered check, use the current revision of this file,
RulesEngine 6d0f99b4 and the local frozen inputs above. Use the exact
controls builds of composition-probe, attacks and effect-replay from
one directory. RE and OM point to the engine and research checkouts.
Set COMPOSE_BIN to composition-probe. Preserve fixture paths under S.
Review the hashes in h4-common-rebuild.json before running. A different
toolchain or source tree requires its own registration.

    python -m scripts.common_study h4-common-rebuild
    for seed in 17 71; do
        PYTHONHASHSEED=$seed python -m scripts.common_study h4-common-rebuild "$U/rebuild-$seed"
    done
    cmp "$U/rebuild-17" "$U/rebuild-71"
    cmp "$U/rebuild-17.compiled" "$U/rebuild-71.compiled"

The final harness reconstructs Gold from the archive, verifies the reopened
revision, then recompiles and executes the fresh result. Both runs produced
`053087433f00a023bdf75b09a9155e7dcaca6226d1deaae46f8b79f3256a5eb2`.
All program and proof rows matched the previous freeze. The diagnostics
file changed because each qualified owner is now read once. It stopped
reporting failures for irrelevant alternative readers. The entire parity
section still matches the pre-deletion digest.

The former save, linked and attack transfer drivers are available at
ee9f6f65. Their 18 choice, 21 linked and 17 attack omission or conflict
checks now run here, plus two isolated consumer removals. The older
35-candidate comparison and its dependencies remain as pinned evidence.
Only use their historical sources and old reference binary to reproduce
them. They cannot admit new actions.

## Where to look before adding another mechanic

[Current 339-root catalog](../../spell_coverage/results/common.csv).
Start with the failing obligation, then inspect the relationship reader,
the common port and the consuming solver in that order. The first
refusal can simply mean two readers know different ways to express
the same fact. That happened with Color Spray and Circle of Death.
Accepting every extra relationship would hide contradictions.

A common representation does not prove arbitrary combinations. The
same save can feed a grant and an allocation, or a later activation can
reuse a strike without charging again. A new order, actor scope or
timing boundary still needs its own evidence. Legacy solver bindings
reject terms that their signatures cannot express. Inputs such as
spatial membership and authoritative actor facts remain host supplied.
This study changed neither published content nor Buddy admission.
