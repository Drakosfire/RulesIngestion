# SL8 · Darkvision passed, Animal Friendship regressed

**Keep SL7 as the comparison control. No promotion.** SL8 recovered all ten
evidence requirements lost to repeated titles. On the original twelve,
five lifted links improved and five regressed. The Animal Friendship
regression fails the registered gate. [Runner and replay](SL8.md) ·
[SL7 findings](SL7-results.md) · [Role study](../../../Docs/Research/Docling-SRD/ROLES.md).

## How Darkvision works in the saved graph

One name identifies two occurrences. The goal was to connect them while
keeping the spell's casting range separate from the recipient's sense.
SL6 had pooled titles. SL7 withheld both. Earlier 2G work showed why a
single surviving name can be wrong. 2H showed why merely locating text
does not identify its role. Precision L has reviewed knowledge unavailable
to this automatic adapter. SL8 reuses the 3B claims and SL7 native index.

| Source witness | What it establishes |
|---|---|
| Physical 122, native heading 3251, proposal 122.17 | Spell classification under Spell Descriptions |
| 122.19 and 122.21 | Touch casting range and eight-hour duration |
| 122.22 | A willing creature touched gains the sense out to 150 feet for the duration |
| 011.47 | The special senses list directs the reader to the Rules Glossary |
| Physical 180, native heading 5188, proposals 180.30–32 | Within range, Dim Light appears bright, Darkness appears dim, colors in Darkness appear only in shades of gray |

Trace dev/15. The grant decision carries origin 3251, witness 122.22,
classification 011.47 and destination 5188. The packet contains six
spell rows and three sense rows with distinct roles. The model cited
C5 for duration, C6 for grant and C20–22 for vision behavior. Independent
review credited 6/6 requirements, 18/18 supported assertions and 20/20
valid alias references. No invented termination, concentration, slot
scaling or full-color vision. The source-backed join is a research
candidate. It is not an executable cast or a rule about combining
existing senses.

## What changed on the closed panels

| Evidence | SL7 | SL8 | Complete cases |
|---|---:|---:|---:|
| Development 24 | 165/176 | 173/176 | 20 → 23 |
| Comparison 12 | 68/74 | 70/74 | 9 → 10 |
| Total | 233/250 | 243/250 | 29 → 33 |

All 233 prior hits remained. Darkvision gained six requirements,
False Life one, Protection from Energy one and Heroism two. Only
Mending, Greater Invisibility and Hold Person still lacked evidence.
Resistance and Darkness resolved separately as spells and definitions.
Temporary Hit Points needed both a definition and a procedure. Explicit
references to the governing section led to the procedure. Its duration
and stacking claims cited both the parent and a child, so the adapter
retained both witnesses under the original provisional hold.

| Lifting on the original twelve only | SL7 | SL8 |
|---|---:|---:|
| Supported required links | 64/74 | 64/74 |
| Complete safe cases | 6/12 | 5/12 |
| Supported assertions including extras | 327/336 | 502/512 |
| Valid references | 370/370 | 543/543 |
| Invented consequences | 2 | 3 |

Darkvision was a separate development check and is excluded above.
Five byte-identical packets reused their original judgments. Seven
changed packets and Darkvision received one proposal and audit pair each.
Reviewers evaluated attached evidence using the SL5 criteria. The
twelve retained 59 lifted links, gained five, lost five and missed five
in both runs. Heroism became complete. Animal Friendship and Feather
Fall lost safe completion. Independent review flagged a reversed grant
on Greater Invisibility and an unsupported duration requirement on
Feather Fall. The Inflict Wounds error was inherited unchanged.

## Animal Friendship must remain a regression test

The standard packet shrank from 61 to 47 rows. Exactly the fourteen
Druid Beast Shapes rows disappeared. The stress packet fell from 72 to
58. Both excluded creature Actions and Animal Messenger. All five
premises remained present. Supported extraction dropped from 5/5 to 2/5.

- The target claim asserted 30 feet but only cited C6, which said within
  range. C3 held the number. This failed the composite requirement.
- Both Charmed restrictions and social Advantage were present in the
  packet but omitted from the final facts.
- The damage rule and scaling still earned credit. The audit expressed
  uncertainty about the split sentence even though C8 contained both halves.

This separates successful selection from unreliable extraction. One
sample per changed packet cannot establish that removing irrelevant rows
caused the loss. Keep the first failure. A useful next comparison would
hold packets fixed and measure citation completeness, dependency coverage
and variation across repeated lifting attempts before changing retrieval.

## Independent source checks and boundaries

A separate reviewer selected Light, Initiative, Reach, Hit Points,
Healing and Difficult Terrain after freeze. Twelve explicit role requests
selected the expected physical destinations. Each of the six bare names
remained ambiguous. Removing each expected destination gave 12/12
unresolved results with zero substitutions. The Darkvision grant also
abstained independently on withdrawal of origin, destination, spell proof,
grant or sense classification. Unsupported role requests stayed unresolved.

These checks cover English SRD conventions and supplied roles on the
same book. They do not demonstrate automatic intent inference, a new
corpus, all withdrawal combinations or end-to-end fresh spell lifting.
The adapter recognizes printed section conventions and English patterns.
A unique candidate can still be irrelevant. Do not publish ownership
or mechanically apply these results.

## Timing and receipts

A thousand warm in-memory grant lookups gave median 17.17 microseconds,
p95 17.37 microseconds, excluding build, packet assembly and model work.
Darkvision ingestion required 3.800 seconds for proposals and 4.574 for
audit. No Combat mutation, persistence or UI latency was measured.

DungeonOverMind #196, RulesIngestion #82. Freeze 7cf1077. DeepSeek
V4.1 Flash via DeepInfra FP8, reasoning disabled, 16 calls, no retries.
71,733 uncached input, 24,448 cached input, 28,906 output tokens.
Summed provider latency 105.112 s. Reported $0.01560007512, ledger
$0.015600082 against $3.

- Pack a3c5aa8b166f797483b4b6b5, inference 529eb9560abf7b5f3afea9fd
- Export be0a442f0208ad3e6d983195, fresh 3bfee75f231e3182901a0de3, report 758c0bf9f8247b2e11405256
- Replay 5cb286b33cd02c368671b94e, 30d9cebc13a6866989c9b413 and b7ca59288f71b75c509aa818 reproduced the six outputs in the replay guide byte for byte.
- Packets SHA256 `483e450061ae50170e38360f2085596bb5ff1bc9748fa8edea7b64cefc4617de`
- Calls SHA256 `0bfadcf52f6a3abadd7aab33470856a4fc8e840fb73f4723005bfd3bc19bbf45`
- Downstream SHA256 `b2f235b62f3df38405df5a89ff4b3068c60dd75cc7ebe43552dcf3188b128166`
