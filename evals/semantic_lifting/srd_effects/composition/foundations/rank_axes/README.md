# Independent progression coordinates

[Prior comparison](../graph_composition/README.md) · [Single catalog](../../../catalog.csv) · [Configuration](roles.json)

The [earlier rank control](../../../../../../mechanical_definitions/mixed_rank.md)
proved that a character with two classes can have a proficiency bonus
from one table and spell slots from a different progression. Its caller
specializes one caster paired with two noncasting ranks. Keep that
permission boundary unchanged.

The joined graph already has the source-class progression relationships,
aggregate XP and proficiency rules and the threshold comparison. Both
aggregate rules point at the same table. Neither identifies the output
column by a typed role. The reviewed mapping binds the columns once and
associates the seven witnesses with their roles. Each class is discovered
from the source index and must point to its own verified table.

The SRD adapter compiles these facts to the existing common schema.
The progression port contains an aggregate operator, ordered aggregate
rows and independently keyed local rows. Only the aggregate row supplies
the proficiency value. Local bonuses are checked against their single
class equivalents before removal. Absent cells remain null. A local
feature label describes a coordinate. It cannot activate an ability.

Changing the title, level count or track identities does not require
another lookup algorithm. The small synthetic test uses two opaque
tracks with three ranks and a different threshold and bonus schedule.
It tests the same aggregation policy, not a second game.

This is a compiler contract. Rank eligibility, subclass choice, feature
grants, effective caster level and remaining balances are separate.
The graph flags a rounding question when multiple half progressions
combine. Never use the sum of all levels to resolve that question.
