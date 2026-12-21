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
