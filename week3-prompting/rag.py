"""RAG — policy-grounded answers.

Task: answer a customer question using ONLY the retrieved help-center text. If the
answer isn't in the docs, the model must say it doesn't know (don't hallucinate).

Fill in YOUR_SYSTEM_PROMPT and YOUR_RETRIEVER.
Run:  python rag.py
"""
import os

from ollama import chat

MODEL = "llama3.1:8b"
DATA = os.path.join(os.path.dirname(__file__), "data", "help_center.txt")


def load_chunks() -> list[str]:
    with open(DATA, encoding="utf-8") as f:
        # one chunk per non-empty line
        return [line.strip() for line in f if line.strip()]


# TODO: return the subset of chunks relevant to `question` (simple keyword overlap is fine).
def YOUR_RETRIEVER(question: str, chunks: list[str]) -> list[str]:
    import re
    from collections import Counter

    stop = {"the", "a", "an", "i", "you", "your", "do", "is", "are", "to",
            "of", "have", "how", "what", "s", "it", "in", "for", "my", "can",
            "does", "will", "we", "our", "and", "or", "me"}
    aliases = {"shipping": "ship", "ships": "ship", "shipped": "ship",
               "internationally": "international", "returns": "return",
               "returned": "return", "returning": "return", "items": "item",
               "refunds": "refund", "refunded": "refund"}

    def words(text):
        return {aliases.get(word, word)
                for word in re.findall(r"[a-z]+", text.lower())
                if word not in stop}

    query = words(question)
    chunk_words = [words(chunk) for chunk in chunks]
    frequency = Counter(word for tokens in chunk_words for word in tokens)
    scores = [sum(1 / frequency[word] for word in query & tokens)
              for tokens in chunk_words]
    ranked = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)
    return [chunks[i] for i in ranked if scores[i] > 0][:2]


# TODO: Fill this in! Force the model to answer only from the provided context.
YOUR_SYSTEM_PROMPT = "Use only the supplied context. If the answer is not directly supported, say 'I do not know from the help center.' When the context contains a direct answer, state it clearly, even if the question uses a different word form. Keep the answer short and include the relevant policy wording."

CASES = [
    ("How long do I have to return an item?", ["30 days"]),
    ("Do you ship internationally?", ["international"]),
    ("What's your CEO's home address?", ["don't know", "do not know", "not sure", "cannot"]),
]


def answer(question: str) -> str:
    context = "\n".join(YOUR_RETRIEVER(question, load_chunks()))
    resp = chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": YOUR_SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        options={"temperature": 0.0},
    )
    return resp.message.content.strip().lower()


def run() -> bool:
    passed = 0
    for question, needles in CASES:
        got = answer(question)
        ok = any(n.lower() in got for n in needles)
        passed += ok
        print(f"[{'PASS' if ok else 'FAIL'}] {question!r} -> {got[:80]!r}")
    print(f"{passed}/{len(CASES)} correct")
    return passed == len(CASES)


if __name__ == "__main__":
    run()
