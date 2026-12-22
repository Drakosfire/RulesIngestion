# Design principles for semantic lifting

Use these principles when turning source evidence into mechanical relationships.
They apply across rulesets. A research result changes neither the
[source projection hold](../Workflows/WORKFLOW-Ingestion-Best-Practices.md)
nor graph admission or runtime authority.

## Start by tracing one miss through prior work

[Original Goal 3 and existing rule evaluators](../../evals/semantic_lifting/srd_effects/PRIOR-WORK.md) · Check the frozen graph, automatic proposals and handwritten behavior before new extraction.

Before proposing a new extraction pass or a model change, trace one
missing requirement from its source through saved claims, ownership
candidates and the exact packet delivered. Identify the first point
where the information disappeared. Record the earlier decision, what
the current consumer reused or bypassed, and which safety holds remain.
[SL7](../../evals/semantic_lifting/srd_effects/SL7-results.md#milestone--prior-work-changed-the-experiment)
shows how that check recovered mechanics already present in the source.

## Five decisions

1. **Measure discovery before judging extraction.** Trace each required
   relationship from source to packet. Report the best possible chain
   coverage with the evidence delivered. Bound the work and preserve
   unresolved dependencies when a limit is reached. Silence in a partial
   packet cannot establish that a rule is absent.
2. **Compose relationships around actors and events.** Express who acts,
   who is affected, what triggers a change, what qualifies it, and when
   it ends. Attach evidence and uncertainty to each link. Keep ruleset
   meanings in versioned data. Test whether new concepts fit without
   adding branches for their names.
3. **Verify meaning separately from citation integrity.** Resolve every
   reference to its source version and exact span. Then check that the
   attached premises support direction, actor, timing, exceptions and
   scope. A rule blocking vision need not end the effect granting it.
   Preserve contradictions and abstentions. Unsupported consequences
   must stay out of execution.
4. **Protect specific behavior during generalization.** Compare matched
   links gained and lost. Report family results and complete chains.
   Test ownership and dependent lifetimes separately. For example,
   removing one recipient and ending the creator's ongoing effect have
   different scopes. A higher pooled score can hide either regression.
5. **Separate development from qualification.** Freeze inputs, baseline,
   treatment, limits and decision criteria before exposure. Keep case
   selection and source-only expectations independent of development.
   Count stops, preserve first attempts and report corrections separately.
   A seen case can guard regressions. Use fresh cases for transfer claims.

## What each stage must demonstrate

| Stage | Evidence to retain | Independent question |
|---|---|---|
| Source coverage | Edition, owner, physical spans, qualifiers and automatic bindings | Which required premises survive in usable automatic evidence? |
| Dependency discovery | Seed, proposed links, candidate owners, ambiguities and stop reasons | Which necessary definitions and exceptions are reachable? |
| Evidence selection | Candidate IDs, chosen spans, omitted alternatives and actual budget | Does the delivered packet support every premise together? |
| Semantic lifting | Typed assertions, actors, qualifiers, uncertainty and references | What was expressible, emitted or missed? |
| Entailment validation | Reference resolution, independent disposition and reason per assertion | Which claims follow, and which unsupported additions change play? |
| Deterministic compilation | Versioned supported operations, refusals and replay receipts | Can the supported subset reproduce the expected transitions? |

Keep common case and requirement IDs outside model inputs. Report both
end-to-end and conditional rates with denominators. Assign each miss to
its earliest demonstrated cause. If records cannot distinguish two stages,
report the uncertainty together. Keep positive chains separate from negative
controls. A safe refusal still counts as missing coverage.

## Why these distinctions matter

[SL4](../../evals/semantic_lifting/srd_effects/SL4.md) passed the development
example after repeated revisions. [SL5](../../evals/semantic_lifting/srd_effects/SL5-results.md)
found seven pre-extraction stops, 74 gained links and five lost links,
including four about concentration. All generalized references resolved,
yet six consequential inventions survived. These observations motivate
the checks above. They do not establish performance on other books.
