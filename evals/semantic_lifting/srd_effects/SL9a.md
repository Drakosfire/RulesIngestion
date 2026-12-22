# SL9a · Replaying the extraction screen

DungeonOverMind #199 registers srd-sl9a. Use the saved SL8 environment
from SL8.md, the Buddy pilot interpreter with the repository on PYTHONPATH,
and NINE pointing to the task-owned sl9a directory. Run
`python -m scripts.sl9a report` from RulesIngestion. The gate verifies
source, prompts, route matrix and local SHA256 seal of holds, receipts and
blind votes before scoring. The first output line identifies the receipt
and reserved spend in nanodollars. Compare the second JSON line across
runs. Raw answers and scoring inputs stay local. Aggregate data travels
with the results. Tests use `python -m pytest tests/semantic_lifting`.

Read the requested route sheet in insertion order. Each array contains
provider tag, input window, output maximum, input and output price ceilings
in nanodollars per token and efforts in order. Cases are Animal Friendship,
Darkvision, Heroism and a separate Animal Friendship repeat. The audit
adds only the proposal to its original packet. Reviewers saw anonymous
answer hashes and the evidence with frozen requirements. Number each
requirement from 1. Votes map each hash to supported IDs, invented
consequences and gap notes. Keep all quote spans. A failed or missing
response has no vote. Count gains and losses on completed pairs only.

Paid dispatch is closed. The historical runner used a single process,
pinned OpenRouter routes and exclusive attempt holds. The first 82 calls
reserved the full input window and output maximum. Only untouched requests
were eligible for the next pass. The final 20 reserved four tokens per
serialized byte plus 4096 for framing, bounded by provider context, then
priced output against remaining dollars. These are accounting estimates.
The provider can report more completion tokens than requested. Do not
reuse this as a guaranteed hard cap. Preserve independent provider-side
spend enforcement before a larger run. No general extraction policy change.
