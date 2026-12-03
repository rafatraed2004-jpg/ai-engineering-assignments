# Prompting techniques

AI-assisted implementation. Run each script using Ollama and llama3.1:8b before submission.

## k_shot_prompting.py
Final prompt: Classify the ticket as billing, shipping, returns, technical, or other. Output only the lowercase label. Examples: "Charged an extra fee" -> billing; "Parcel has not arrived" -> shipping; "Send back a shirt" -> returns; "Website freezes" -> technical; "What are your hours?" -> other.

Actual sample output and observation: pending local run.

## chain_of_thought.py
Final prompt: Check each refund policy condition: purchase age, item condition, final-sale status. Give a short reason and reject if any required condition fails. End with exactly DECISION: YES or DECISION: NO.

Actual sample output and observation: pending local run.

## tool_calling.py
Final prompt: Extract the order ID and call get_order_status before answering. Do not guess the status. If the ID is missing, ask for it.

Actual sample output and observation: pending local run.

## rag.py
Final prompt: Use only the supplied context. If the answer is not directly supported, say 'I do not know from the help center.' Keep the answer short and include the policy wording.

Actual sample output and observation: pending local run.

The techniques constrain output format, break a decision into policy checks, connect the model to order data, and ground answers in retrieved text. Compare these expectations with actual results.
