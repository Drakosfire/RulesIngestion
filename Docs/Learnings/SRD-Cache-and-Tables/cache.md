# GLM prompt-layout decision

Keep the existing request layout for the table experiment. Both experimental layouts add the same shared page block to preserve the existing stage-specific evidence representations and response schemas. The existing runner is the unchanged control. The added source block and one trial per page limit causal claims from timing or output differences.

| Layout | Completed | Cached input tokens | Billed USD | p50 / p95 seconds |
| --- | ---: | ---: | ---: | ---: |
| Existing | 6/6 | 0 | 0.0052788627 | 48.92 / 54.91 |
| Instructions first | 6/6 | 0 | 0.0050976220 | 32.75 / 40.21 |
| Page first | 6/6 | 2,112 | 0.0057246601 | 41.73 / 46.68 |

Page-first reads occurred on two mechanics requests. The gross input credit at the pinned tariff was $0.0000118272, less than the increase in billed spend. Instructions-first reports zero cache reads. Some source-backed mechanics and links differ across arms, including retained stat evidence and a page-first result with zero edges. All bound citations map to the physical source packet.

On synthetic controls, exact repeat cached 6,016/6,059 tokens. A separate cold first request reported zero. Changing only the task suffix, then changing the response schema with the same long source prefix, each reported 6,016 reads. Schema variation alone therefore does not explain the sparse hits on the real page-first extraction.
