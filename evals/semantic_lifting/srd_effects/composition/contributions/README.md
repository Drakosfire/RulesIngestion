# H4 contribution replay

This is an offline extension of the [held comparison](../held/README.md).
Use the same private archives, original worker, old probe, dependency
locks and environment as that comparison. OM points to DungeonOverMind,
U to the original common rebuild, T to the held comparison (third17,
third17.full.gold and check17), P to a new private output directory.
Build the additional RulesEngine probe with CARGO_TARGET_DIR=$P/target
and cargo build --locked --offline --features controls --bin composition-probe.
Use the pinned builds. Never replace the old probe.

The development overlay copies only the eight selected owners and roots
into the prior graph. Review the added fields on their supported owners
against the existing source spans for willingness and Charmed. The latter
defines the target restriction and social advantage once. No live reads.
Study reopens the graph, checks evidence and preserves the old programs.
Adversarial cases change ownership partition and reverse edge order, then
remove or pollute facts. Expected outcomes in examples are outside both
the compiler and the Rust request. Each observed case is repeated with
renamed roots. Unreviewed programs stop qualification.

From RulesIngestion with the private environment exported, preflight
each stage without an output argument. Use fresh paths on replay.

    MOD=evals.semantic_lifting.srd_effects.composition.contributions
    for stage in terms proof; do
        python -m $MOD.study "$stage" || exit 1
        for seed in 17 71; do
            PYTHONHASHSEED=$seed python -m $MOD.study "$stage" "$P/$stage-$seed" || exit 1
        done
        cmp "$P/$stage-17" "$P/$stage-71" || exit 1
    done

## Freeze

Compiler 5683a07 and evaluator a3beb77. Verified manifests supersede
earlier pilot runs that lacked the partition and deletion tests. Compare
the exact inputs in terms.json and proof.json with the verified entries
in DungeonOverMind cbb459a8. The two seeds produced identical bytes.

| Stage | SHA-256 |
| --- | --- |
| Terms | 90835254e646a5c3a20d2b62f642218a03a0a7c19455a330b53e6219a743cdae |
| Proof (final17) | f8fe2fef69704accdafcb7fcafd4604b6a6b102c27d343ebd26706d9381ce8a8 |

Both passed 27 invalid graph checks and preserved all 55 complete
programs and two partial boundaries. The proof matched earlier behavior
and 202 frozen worker tests, with 20 new settlements and 62 refusals
plus their renamed equivalents. The 64 emitted programs include one
partial. The eight controls measure development only. Any additional
transfer requires a separate, post-freeze comparison.
