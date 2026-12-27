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
