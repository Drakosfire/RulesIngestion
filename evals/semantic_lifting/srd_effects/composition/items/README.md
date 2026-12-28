# H4 inventory replay

Use the paired equipment transfer directory as EQ. IT is a private output
directory. Point BU at Buddy, CARGO_TARGET_DIR at the frozen RulesEngine
debug build (cargo build --locked --features controls --bin attacks), and
PYTHONPATH at this checkout and DungeonOverMind/Research/preflight. Run
from the RulesIngestion root in the same pinned build environment.

    for stage in control transfer; do
      for seed in 17 71; do
        PYTHONHASHSEED=$seed python evals/semantic_lifting/srd_effects/composition/items/study.py "$stage" "$IT/$stage$seed"
      done
    done

Only graph roles vary. The comparison arm adds four linked light definitions.
The weapon and quality variants are already present in the control graph.
Their later tests prove reuse, not new graph coverage. Both seeds returned
identical control and transfer digests. 169 executable rows, proofs and the
entire hold map match the equipment release. Comparing Python tuples to
deserialized arrays initially suggested drift. Canonical byte comparison
resolved that false difference without discarding evidence.

The 40 checks cover 22 accepted outcomes and 18 refusals. Coverage includes
ammo on misses, loading per activation, thrown stock, refused hands, a
same-kind extra critical damage pool, fixed potion dice by grade, capping
and resetting a living zero-HP actor. All 14 single role removals refused.
The light checks cover observed lit state, both hood settings and explicit
cone membership. The host owns exposure, spatial observation and whether
fuel remains. Torch melee, lighting, changing the hood and elapsed fuel
are still held. A custom item can also carry an independent reviewed light
observation. That is exercised by Buddy, outside this frozen comparison.

The audit uses equipment identity and reviewed rule ownership, never the
incidental contents of a pack or an oil dependency. See the [maintained
catalog](../../catalog.csv) for every gear decision. The runtime bundle is
a projection of independently admitted ports, never input to the audit.
