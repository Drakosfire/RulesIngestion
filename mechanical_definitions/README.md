# Offline companion definitions

Use Python 3.13, Pydantic 2.12.5 and pytest. Run
`python -m pytest mechanical_definitions` from the repository root.
Source checks additionally use PyMuPDF 1.26.7.

Version companion.v1 describes one ability and one companion type on a single
book page. The directed link identifies both owners. Each fact group, choice,
input and relationship cites a region owned by the relevant entry. PDF pages
are one-based. Boxes use top-left page points. Region pins hash RGB samples
at 72 dpi. Use verify_source with a trusted local PDF to check the pins.

Use read with a separately reviewed SHA-256 digest of the definition bytes.
A digest made from an incoming file provides no review assurance. Shape checks
cannot establish semantic truth or completeness. Review each field, the link,
input bounds and all variants against the source before changing a pin.

Preview accepts exact integer inputs and one mandatory branch key. Formulas
compute floor((input × scale + offset) / divisor) within ±100000. Dice remain
symbolic. Field names and symbolic values are inert identifiers. The link
records control, initiative, relative turn, duration, sustain and stop conditions.
There is no interpreter for game vocabulary, sheet access, graph write, time
conversion, encounter mutation or model call. Retain the definition and inputs
with any preview to trace fields back through their group citations.

## RB2 · Summon Fey

The hand-curated [definition](fey.json) covers the 2024 Player’s Handbook,
printed page 326 (PDF page 325). [Acceptance tests](test_fey.py) pin its bytes.
Run locally with LOCAL_PHB set to the licensed file path to check the file
and all twelve regions, including a deliberately incorrect region digest.
Without it, only that source test skips. No page images or sheet data are needed
for the calculation tests.

The independent source-only reading checked both entries and their directed
link. Visual inspection resolved ambiguous currency OCR as 300 GP and
confirmed the charm involves both caster and spirit. The expanded bond crop includes the casting details and
also supports sustain and duration on the link. The bond region supports
the turn, commands, mood choice and disappearance. A shared count with
after_initiator means a separate turn immediately following the initiator.
The hour is a maximum. HP uses the equivalent 10 × slot formula.

Use slot 3, attack +7, DC 15 and proficiency +3 for the anonymous level-five
case. Expect AC 15, 30 HP, one +7 attack and 2d6+6 Force. Slot 4 gives AC 16,
40 HP and two attacks for 2d6+7 each. All variants follow the teleport.
Only the selected branch appears. Slots 3–9 and caster value bounds are
preview limits. The tests vary slot independently of caster eligibility.
No inventory, legal casting, availability, live movement, damage or expiry
is inferred. This manually reviewed case provides no evidence of automatic
extraction accuracy or portability to a second game.

## RB3 · Sheet binding v1

The reviewed [profile](fey.binding.json) is an inert projection pinned to
the definition bytes. Consumers pin the profile bytes independently. Join
one indexed name and reference on the same page and decimal suffix. Require
the row context to equal the page context. Read only known integer facts
within bounds and within the declared scope. Require every literal in the
support table on that page and the specified context before offering its
value. The example supports one printed Pact capacity layout only. Other
layouts need review. The value denotes supported capacity, never remaining
uses. Return choice options without a default. Carry source span IDs,
revision and accepted reading version. No private sheet identifiers, PDF,
arbitrary expressions or invocation are part of the profile.
