# SRD 3D · Preserve the source while testing retrieval

2026-12-15 · SRD 5.2.1 · [Buddy control](https://github.com/Drakosfire/DungeonMindBuddy/pull/7322) · [Knowledge substitution](https://github.com/Drakosfire/DungeonMindBuddy/pull/7324)

Keep the saved 3B source, accepted Terra proposals and physical anchors. Retrieval is below the adoption threshold. These results give no reason to regenerate the whole book.

## Source boundary

The comparison used 13,861 physical units including 243 native grids. All 26,514 accepted proposals matched their saved claim texts and physical bindings. Reuse Docling cell offsets, spans and header flags. Preserve physical anchors separately from the lexical and display representation. An accepted binding shows where a proposal came from. It does not prove the proposal is sufficient or true.

All 378 distinct historical evidence IDs in the frozen questions map to native units. Outside the required set, 23 historical IDs had empty mappings and one was absent. This left six reviewed claims without support in the mixed diagnostic. Unmapped material can still affect search paths. Two known same-page repetitions had different owners. Scoring the alternative locations changed no aggregate group count for the controlled automatic run.

## Where to investigate next

Replacing passages, bindings and the saved vector cache together cost 13 of 440 citation groups. The change in primary claim search and its shared neighbor weighting cost one further group. Swapping in automatic object walks cost seven net. Replacing the remaining reviewed graph lost 54 groups and gained one. There were 71 missing physical witness occurrences across that last transition. Of these, 68 had at least one accepted proposal attached. The rest need source inspection before attributing a failure to retrieval.

Audit the direction, predicate, scope and owning entity of failed dependencies. Reuse saved evidence first. Test recovery from existing subject, condition, exception, timing and reference fields before proposing new inference. A field match can nominate a retrieval candidate. Its presence does not authorize an executable relation.

The automatic result used no new extraction or Writer calls. Its 366/440 groups and 70/113 complete questions are retrieval measurements. The reference graph remains an imperfect diagnostic. No execution or cross-corpus claim follows.

## Table check

Compared by cell text and row and column boundaries, 243 of 244 table-shaped units matched the saved native grids. The page 2 contents index survives as text. All 62 tables required by the frozen benchmark matched. Two required tables had no automatic claim binding. They account for the three unbound witness occurrences above.

The Cleric and Wizard progression tables reached the saved page 36 and 77 extraction inputs. All 19 and 18 returned records respectively were accepted. They cite other material on those pages, leaving the progression grids without a bound claim. Preserve direct table lookup independently of proposal coverage. Reuse the existing table projector and audit the 10 unbound native grids before changing extraction.
