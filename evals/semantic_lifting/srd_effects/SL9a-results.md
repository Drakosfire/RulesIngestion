# SL9a · Five clean sweeps on three spells

**Advance Terra low, Luna high, Sonnet high and DeepSeek Pro high.**
Keep Flash without reasoning as a fifth historical control. These are
screening results. No production recommendation or full run authorization.

[Protocol and replay](SL9a.md) · [Route sheet](sl9a-routes.json) ·
[SL8 regression](SL8-results.md) · [Aggregate receipts](sl9a-summary.json)

## What we measured

Frozen public SRD packets from SL8 in order Animal Friendship, Darkvision,
Heroism, Animal Friendship again. Each trial used SL5's proposal and
replacement audit prompts. The model saw local evidence aliases, never
gold. Three independent Codex reviewers worked by spell, masked to model,
stage and cost. They checked attached citations against five, six and
eleven obligations. The repeat makes 27 opportunities. One reviewer per
spell. No second independent rating or fresh spell qualification here.

Safe means all required mechanics supported, no flagged invented
consequences and no invalid alias. This does not certify every extra
assertion. A failed audit counts against completion, even with a good
proposal. Missing budget slots are outside the denominator. Link scores
below include only usable outputs. The +/- column compares matched pairs.
Times sum request wall seconds, excluding review and local work.

| Requested profile | Proposal | Audit | Safe trials | +/- | USD | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Sonnet 5.6 high |27|27|4/4|0/0|0.6500|299|
| Gemini Helium high |27|27|4/4|0/0|0.8389|364|
| GLM 5.4 high |26|26|3/4|0/0|0.1897|306|
| Sol Pro 6.2 high |27|11/11|2/2 attempted|0/0|0.8712|467|
| Terra 6.1 low |25|27|4/4|2/0|0.0855|113|
| Terra 6.1 high |27|25|2/4|0/2|0.2298|627|
| DeepSeek V4.1 Flash none |22|23|1/4|2/1|0.0043|41|
| DeepSeek V4.1 Flash high |26|21/22|2/4|0/0|0.0842|1045|
| Luna 6 low |25|25|2/4|1/1|0.0093|66|
| Luna 6 high |26|27|4/4|1/0|0.0501|560|
| Grok 4.7 high |26|22/22|2/4|0/0|1.4315|3494|
| GLM 5.3 Flash low |23|25|2/4|2/0|0.0042|98|
| DeepSeek V4 Pro high |27|27|4/4|0/0|0.4687|1852|

## What changed our decision

- Terra low recovered caster damage and the underlying Frightened penalties.
  Terra high got both damage proposals right and dropped the caster in
  both audits. C8 contains two spans. The first ends with “If you” and
  the second supplies the ally and damage clause. Our first masked review
  also missed that join. Checking every span restored 24 obligation credits
  across the first 40 Animal Friendship answers. Keep a multi-span scorer
  regression before using automated judging.
- Luna high repaired omitted scaling on the repeat. Low gained the damage
  rule once and lost it once. The Flash control ended at 4/5 twice with
  different gaps. SL8's earlier 2/5 on this same packet was one draw.
- Darkvision had 26/26 complete requirement sets. A GLM Flash proposal
  still invented protection against obscuring effects. Heroism exposed
  missing Frightened mechanics, damage priority and concentration triggers.
  GLM Flash's audit retained class targets and unconditional slot spending.
  Grok's repeat disallowed self-targeting without support. All 4,410 alias
  references existed. That alone would have detected none of these issues.
- Luna high was the cheapest sweep and had the clearest paired improvement.
  Terra low was fastest among sweeps. Keep Sonnet and Pro as challengers
  with complete first passes. Helium also swept, but Sonnet was faster
  and cheaper on these packets. Sol Pro is incomplete. No exclusion here
  establishes general inferiority.

## Limits and accounting

DungeonOverMind #199 and RulesIngestion #85. The paid runner used direct
OpenRouter JSON requests for the route matrix, outside the two-profile
Buddy pilot client. Provider order pinned with fallback off. All 102
responses identified the requested model. Reasoning labels are requested
efforts, not equal compute across providers. GLM Flash used Pareto.
The SL7 comparison control remains held. No ingestion or runtime changes.

102/104 calls, 100 usable. No retries. 655,880 input tokens including
107,860 cached. 1,093,846 output including 883,132 reasoning. Summed
9,337.127 seconds. Provider usage $4.91718806414, ledger $4.917188072.
Grok's first Animal Friendship audit had no answer and a verified zero
bill. DeepSeek Flash high exhausted 131,072 tokens on reasoning in its
first audit. Both were retained as failures.

After the initial 82 calls, reservation accounting changed as described
in the replay guide. Fourteen later calls had financial output limits.
Sol Pro reported 10,934 completion tokens including 5,943 reasoning
against a 6,872 request on its repeat. Its bill stayed within the
reservation. This is a material confound. The last $0.0828 could not
fund the outstanding Heroism and repeat audits. No spend beyond $5.
Do not infer that all providers enforce the same output semantics.

Registration receipt e0cd25b8ebee7bc4633d6d6f and continuation
19e359aa86ae7b4101892c72. Offline replay 3e53da9bad2fb85459a69f62.
Keep both proposal and audit in the full comparison. Interleave profiles
by case and reserve a complete pair before starting. Verify spending
enforcement first. Use the twelve closed cases plus Darkvision with five
repeats, then fresh independent spells. At the smoke mix, 65 pairs for
each of the five shortlisted profiles would cost roughly $20.45 before
fresh qualification. That extrapolation assumes unchanged packet and
reasoning distributions. It is not a cap.
