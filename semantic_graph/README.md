# Semantic graph v1

Install this directory independently. The standard-library envelope carries a
space, domain descriptor, profile revision, optional parent digest, entities,
individually identified assertions and source evidence. The revision key is
SHA-256 of compact sorted UTF-8 JSON. It is distinct from a DungeonMind
revision ID and a RulesEngine program pin.

The records follow [DungeonMind vNext](https://github.com/Drakosfire/DungeonMind/tree/9f7a488/src/dungeonmind/contracts/vnext).
Use the optional dungeonmind.verify_records adapter for structural conformance.
The World fixture uses v1 assertions and rules use v2. Domain payloads,
evidence alternatives, temporal scope and visibility travel intact.
The envelope validates references. Each domain owns admissible vocabulary,
source authorization, completeness and meaning. Reopen requires an external pin
and a caller admission predicate. Use only with already authorized exports.
Do not expose this trusted offline transport as a World read API.
