# H4 · Occurrence bindings

[Protocol](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-occurrences.md) · [Maintained catalog](../../catalog.csv)

Wall of Thorns, SRD 5.2.1 p. 173. Start from the area transfer Gold
308915b5. The previous diagnostic overlay is a comparison, never a base.
Apply thorns.json to three existing owners before publication and reopen.
Source IDs must already support each owner. Preserve existing fields,
including the two movement events and the slot scaling on movement.
The appearance rule points to that same scaling provider. The two saves
have different damage types and separate frequency domains. The later
limit applies per affected creature and per actual turn, including another
actor's turn. A pass also consumes that opportunity. The spell's shape
belongs to the cast. Sight blocking and the fourfold cost are continuous.

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Consumer boundary

Area owners with a declared occurrence keep a closed inventory of their
mechanical fields. Each exposure consumes a trigger set, an explicit
frequency, an amount and a local or linked growth provider. A simultaneous
save must reference the shared distribution rule. Automatic damage must
be explicit. The step key is the digest of the normalized consequence,
independent of spell ID, owner spelling and edge order. Identical duplicate
terms are ambiguous. The compiled proof retains the original source nodes
and used links. The area still consumes one activation and one interval.
Existing single-exposure programs retain their exact schema and hashes.

## Control result

RulesIngestion 9422d3a and RulesEngine cad05b9. The first registered
execution failed on case 0. Straight wall geometry supplied height_feet
but the engine asked for height. Ring-only synthetic tests missed it.
[Fix and regression](https://github.com/Drakosfire/RulesEngine/pull/69).
Rebuilt, registered the corrected pins and reran the full cohort before
transfer. No change to the expected outcomes.

Seeds 17 and 71 gave identical Gold, programs and report
3924c2bfc2aa9c2cf7730f9d07dd5dfa08b858b26fe1054e53e719d15d0ef9b4
(receipts 8a63484254050020165d5582 and a28cdfd0c692ababb3d6ba1d).
339 roots, 76 existing program records unchanged, one new program.
105 earlier area cases and 20 timing cases retained their traces.
31 missing or unknown mechanical field probes rejected. All six positive
and thirteen refused control requests also ran with renamed identities.

One 21-point roll yielded 10 after a pass. A different creature failed,
resisted Piercing and absorbed two temporary HP, losing eight HP. Reverse
order matched those assertions. On a new turn a creature entering and
passing its save took ten Slashing damage, paid nothing more at that
turn end, then took 21 at the next end. The same elapsed tick can contain
multiple turns. A slot-nine ring tested both ten-die pools, sight,
movement, zero HP and removal. The complete inputs and expected fields
are in controls.json. No case reads the catalog.
