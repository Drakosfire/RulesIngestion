# Semantic lifting contributor guide

Start at the [H4 bridge](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#h4--rulesengine-bridge)
for the cross-repository decision and [Compilation for H4](../Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md#compilation-for-h4)
for the RulesIngestion work record.

- [derive.py](derive.py) derives the bounded program from reviewed graph
  semantics. [action_factory.py](action_factory.py) builds action interactions
  and [attacks.py](attacks.py) compiles the ranged attack relationships.
- [H4 results](../evals/semantic_lifting/srd_effects/H4.md#native-graph-transfer)
  give the original derivation proof. The [attack replay](../evals/semantic_lifting/srd_effects/attacks/README.md)
  gives the pinned inputs, reproduction and scope for independent hits and
  scaling. These are offline results against reviewed occurrences and frozen
  Combat facts.
- [Buddy's H5 resume record](https://github.com/Drakosfire/DungeonMindBuddy/blob/main/Docs/Roadmaps/ROADMAP-combat.md#h5-resume)
  owns live acceptance. Buddy supplies encounter facts and owns authorization,
  persistence and undo.
