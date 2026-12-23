# H4 · Same granted sense compiler, two revisions

DungeonOverMind #352 (4742740c) supplies the comparison and offline
revision 35. Use the revision 5 native zip, OM checkout, M32, REF and U
as in ../touch_action. K must point to the **old** attack_bundle from
Buddy #8782 to reproduce #198. Set B to Buddy #8785 (23d984a5fcc).
Keep inputs, receipts and output private. Run from RulesIngestion.

    export DUNGEON_RESEARCH_ROOT="$OM"
    PYTHONHASHSEED=71 python -m scripts.sense_grants "$A" FRESH_FILE

Receipts bc9c45f2d39c9457337654eb (55 negatives, seed 17) and
3f744d2fd2ebe496686b0f1f (65, seed 71) produced identical bytes
cd2229fd7396a00b7e06d577866c07b228a565efb5b64d80b19e3ea8ee3bc310.
The second also recompiled the 37 earlier routes and paid timed action
on both enriched graphs. Zero drift. 339 roots, 38 retained, two new
constructed (40), one partial, 298 held. No new live count from this PR.

The unchanged compiler reads the same granted_sense edge on each graph.
Before enrichment only Darkvision resolves. Gold already supplies the
willing creature, range and lighting consequences. The revision adds
missing True Seeing recipient facts, consumable cost and Truesight rules.
Neither name chooses an operation. Both are known controls. Identifier
permutation proves identifier independence only. Typed sensory consequences
are reviewed facts. The compiler cannot detect a fact never recorded.
An evidence digest detects changed text, not misinterpretation.

The first run held on a cross-page class-list relation. Three role names
mean list membership only. Treat them as such and keep the reciprocal
Wizard join separate from an accepted sheet. Original PDF p190 agrees
with joined unit e5f858cfa995. Older physical OCR misspells the plane.
SL8 studied title identity. Follow the reviewed edge instead of inferring
the sense from the spell title or conflating touch with sight range.

Release sibling digest 545448d5c0c8df49eabd54e07bf3ef92fd0d55f9bbd80f6bfcd22cb2ab9dacc9 uses the same added facts over revision 33 without offline reactions.
Do not select a branch by revision number alone. Gate export on its digest.
Require explicit material consumption, willingness and GM scene inputs
before live admission. Nothing here simulates sight lines or movement.

For the release comparison use the same archive, OM and M32 with K now
pointing to Buddy #8785. The optional final argument selects the approved
sibling without adding the offline reaction patch. Omit it to replay #198.

    python -m mechanical_definitions.combat_export "$A" "$OM/Docs/Plans/RulesGraph/srd-poison-spray.json" "$REF" "$U/spells/index.json" FRESH_DIR "$OM/Docs/Plans/RulesGraph/srd-sense-grants.json"
    python -m scripts.check_sense_export "$K" FRESH_DIR FRESH_FILE

Factory 0b8387a4c0065b41614b81c4cbe00ece834aad74473a055d2527c5a9c52874c1.
Only factory.json and saves.json changed. No new spell identifiers in
export or presentation code. Live admission requires separate review.
