# What the catalog means

Use [review.md](review.md) for all 35 requirements and [catalog.csv](catalog.csv)
for the earlier stop, each new stop, changed fields, header, component costs,
duration, source pages and owner keys. Join owners to [source records](../../spell_coverage/results/sources.csv)
and [reviewed additions](additions.json). The graph changes and the target
counts are observed. The assessment of what still needs building comes
from the source and the following contracts. No held spell ran in Rust.

## Where the boundaries are

| Existing capability | What the reviewed path still needs |
|---|---|
| [Eligibility and cost](../../../../../semantic_lifting/action_factory.py) and [composition](../../../../../semantic_lifting/compose.py) | One legal payment is reusable. Self range, after-hit Bonus Actions, the pending hit or missile interrupt, sustained casting and tracking priced or worn components each require explicit handling. A generic eligibility boolean cannot stand in for an interrupt or ongoing cost. |
| [Grant clauses](../../../../../semantic_lifting/grant_clauses.py) and [event replay](https://github.com/Drakosfire/RulesEngine/blob/3bdddea/src/lifecycle/subscriptions/life/composition/grant.rs) | Touch, one grant owner, a source, duration and selected recipients work. The effect still requires Invisible's benefits. Its after-event release covers outgoing attack rolls, damage dealt and spells cast. Distinguish harm received, who dealt it, actions by others, recast, and per-target ending. |
| [Recipient saves](../../../../../semantic_lifting/recipient.py) | Repeated saves can already release one creature. This contract requires concentration and paralysis consequences. A choice of condition and a fixed-duration save effect need different semantics. Area membership is supplied. Split saving creatures, automatic objects and selected recipients. |
| [Roll contributions](../../../../../semantic_lifting/roll_grants.py) and [derived AC](../../../../../semantic_lifting/derived_ac.py) | Modifiers and AC calculation exist. Binding predicates to the right participant, sense, source type, roll category and time is separate. A roll bonus cannot implement condition immunity, suppression or a retroactive hit decision. |
| [Mitigation](../../../../../semantic_lifting/mitigation.py) and [damage allocation](https://github.com/Drakosfire/RulesEngine/blob/3bdddea/src/damage/allocation.rs) | Allocation consumes defenses. A spell must create and revoke its own entries with a chosen or fixed type set. Sharing actual damage, conditional retaliation and routing damage into healing each need result bindings and safeguards against duplicate processing. |
| [Temporary HP](../../../../../semantic_lifting/temporary.py), [healing](../../../../../semantic_lifting/restoration.py) and [cleanse](../../../../../semantic_lifting/cleanse.py) | A single application does not schedule later ones. Missing cases include turn-based renewal, rest eligibility, budget allocation, maximizing incoming heals, and conditional follow-up actions. The generic transition in composition currently sets Stable. |
| [Damage and wards](https://github.com/Drakosfire/RulesEngine/blob/3bdddea/src/lifecycle/subscriptions/life/composition.rs) | Attack and save damage and lethal interception work on specific programs. Emitting direct death differs from intercepting it. Mixed object paths, delayed actions, conditional thresholds, destructive world effects and post-damage revival rules need independent decisions. |

## Shared consequences behind individual rows

These apply only when a spell actually grants the named condition. A link
can instead indicate prevention, suppression, removal or a save context.

* **Charmed** binds the charmer. Block attacks and harmful targeting of
  that actor and grant the charmer advantage on social interaction checks.
  Friendly attitude and later knowledge are separate spell consequences.
* **Blinded** removes sight and fails sight-dependent ability checks.
  Attack rolls against the subject gain advantage and its own have
  disadvantage. **Deafened** removes hearing and fails hearing-dependent
  ability checks. Neither grants paralysis.
* **Incapacitated** blocks actions, Bonus Actions, Reactions and speech,
  ends concentration and imposes disadvantage when rolling Initiative.
  Stunned also fails Strength and Dexterity saves and grants incoming
  attack advantage. Track source-specific cleanup.
* **Frightened** penalizes attacks and ability checks when the source is
  in sight and prevents voluntarily moving closer. Require supplied facts
  about sight and movement rather than solving geometry.
* **Invisible suppression** leaves the original grant intact. Determine
  effective benefits using all active blockers before restoring anything.
  The Faerie Fire sight clause and Shining Smite wording differ.

## Counting discipline

Labels record explicit review topics, not a mutually exclusive partition
or a complete count of every transitive condition consequence. For example,
rolls counts explicit roll interventions and omits indirect effects of fear.
Save-grant covers a save that applies ongoing behavior, including a triggered
save. Retry covers subsequent saves. Repeat covers recurring quantities.
Scale means recipient growth, not extra damage dice. Self marks primary
Self range on Action casts. Other timings are classified by their trigger.
Harm covers receipt or observation of damage ending an effect. Choice means
an explicit effect selection. Each pair is a co-occurrence, not proof that
a single implementation can satisfy both. The full text of each row,
including its header and every linked condition, is the acceptance boundary.
