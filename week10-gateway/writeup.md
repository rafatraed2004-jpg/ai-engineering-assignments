# Week 10 — Gateway routing and cost

A single LiteLLM entry point routes sentiment to Qwen2.5 0.5B Instruct and
Python bug explanation to Llama 3.1 8B Instruct. If the primary request fails,
the gateway tries Qwen2.5-Coder 1.5B Instruct once. The gateway skips retrying
an identical model endpoint. A run with the Llama endpoint unavailable
completed through the Coder fallback in 0.478 seconds. The four automated
tests also covered primary timeout, same-model retry prevention, and
an unavailable fallback.

## Results

The [CSV](benchmark-results.csv) records each request and its response.
All requests used local Q4_K_M models on CPU. Latency includes the full
gateway call. Local provider cost was zero under the assignment convention.

| Route | Model | Inputs | Mean latency | Median latency | Provider cost per request |
| --- | --- | ---: | ---: | ---: | ---: |
| Easy sentiment | Qwen2.5 0.5B | 10 | 0.189 s | 0.172 s | $0.00 |
| Hard bug explanation | Llama 3.1 8B | 10 | 21.670 s | 22.719 s | $0.00 |
| Strong-model sentiment baseline | Llama 3.1 8B | 10 | 2.201 s | 2.001 s | $0.00 |

The small route matched 10 of 10 sentiment labels and the strong baseline
matched 8 of 10. The sentiment inputs were used during prompt selection, so
this is a calibration result. On the hard route, Llama identified the
empty-list crash, off-by-one index, and XOR mistake, but missed the missing
return in the multiplication example.

## Routing policy

Use the small route for tightly scoped classification and require a valid
label. Keep the strong route for code explanations and review the answers
before applying fixes. Use the fallback for availability and identify its
answers in the gateway result. Confirm sentiment quality with a held-out
set before extending the policy to new traffic.

At the measured 50/50 traffic mix, routing reduced mean latency from
11.936 to 10.929 seconds, about 8.4%, versus always using the strong model.
Provider cost stayed $0.00 in both cases. For a hosted setup at the same
traffic mix, the per-request savings would be half the difference between
the two models' average request prices, before counting fallback costs.

## Reflection notes from the Codex run

The fastest model was enough for the easy examples after prompt tuning.
Collecting a strong-model baseline made the latency tradeoff measurable.
The failed code answer shows why route selection needs a task-specific
quality check. Recording the model that actually answered makes fallback
behavior auditable.
