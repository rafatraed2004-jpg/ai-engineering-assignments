# Prompting techniques

The original scripts passed the [course Ollama CI checks](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/47053659452/job/144071568447).
Codex also ran the checked-in exercises locally using the verified Ollama
Llama 3.1 8B model weights with llama.cpp and a local API adapter.
[Recorded outputs](model-results.txt) show all four checks passed.

## Few-shot classification

**Final prompt:** Classify the ticket as billing, shipping, returns, technical,
or other. Output only the lowercase label. Examples: "Charged an extra fee"
→ billing; "Parcel has not arrived" → shipping; "Send back a shirt" → returns;
"Website freezes" → technical; "What are your hours?" → other.

**Sample:** “My card was charged twice for order 4412.” → `billing`.
The labeled examples and single-label instruction produced a parseable
classification on all four test messages.

## Structured refund decisions

**Final prompt:** Check each refund policy condition: purchase age, item
condition, final-sale status. Give a short reason and reject if any required
condition fails. End with exactly DECISION: YES or DECISION: NO.

**Sample:** “Bought 5 days ago but it was a final-sale item.” → `NO` as
parsed by the exercise. Naming the checks made the otherwise eligible date
and the final-sale exclusion distinct. All three expected decisions passed.

## Tool calling

**Final prompt:** Extract the order ID and call get_order_status before
answering. Do not guess the status. If the ID is missing, ask for it.

**Sample:** “Hi, can you check on order 4412 for me?” →
`get_order_status(order_id="4412")`. The local tool returned
“shipped, arriving Friday.” The order's current state came from the tool
response.

## Retrieval-augmented generation

**Final prompt:** Use only the supplied context. If the answer is not directly
supported, say 'I do not know from the help center.' Keep the answer short and
include the policy wording.

**Sample:** “How long do I have to return an item?” → “you may return most
items within 30 days of delivery for a full refund.” The unsupported question
produced the instructed no-answer response. All three checks passed.

## Reflection notes from the Codex run

Prompt examples and output formats helped on bounded tasks where answers
were easy to validate. Refund criteria separated classification from a policy
decision. Tool calls and retrieval supplied records and policy language that
the model could not reliably infer from its weights. The quality of the
surrounding lookup and validation still determined what could be trusted.
