"""Record ten examples per route and a strong-model baseline for the easy task."""
import csv
from dataclasses import asdict
from pathlib import Path

from gateway_app import HARD_MODEL, call_model, classify_sentiment, explain_bug, sentiment_prompt

REVIEWS = [
    ("The product exceeded every expectation.", "positive"),
    ("It broke immediately and support refused to help.", "negative"),
    ("The item weighs three kilograms.", "neutral"),
    ("I loved the clear instructions and fast delivery.", "positive"),
    ("Worst purchase I have made this year.", "negative"),
    ("It is available in black and gray.", "neutral"),
    ("I would buy this again without hesitation.", "positive"),
    ("It arrived damaged and unusable.", "negative"),
    ("The box contains one cable and a manual.", "neutral"),
    ("This works perfectly and feels great.", "positive"),
]
BUGS = [
    ("def avg(xs): return sum(xs) / len(xs)", "Handle empty input before dividing."),
    ("def add(x, items=[]):\n    items.append(x)\n    return items", "Avoid the shared mutable default."),
    ("for i in range(len(xs) + 1): print(xs[i])", "Avoid the index equal to the length."),
    ("a, b = 1, 2\na = b\nb = a", "Swap with simultaneous assignment."),
    ("def lookup(data, key): return data[key]", "Handle absent keys explicitly."),
    ("def squares(n): return [x ^ 2 for x in range(n)]", "Use exponentiation, not XOR."),
    ("xs = [1, 2, 2, 3]\nfor x in xs:\n    if x == 2: xs.remove(x)", "Do not remove from the list being iterated."),
    ("def multiply(a, b):\n    result = a * b", "Return the result."),
    ("def joined(xs): return ','.join(xs)\njoined([1, 2])", "Convert integers to strings."),
    ("def total(raw): return int(raw)\ntotal('n/a')", "Handle invalid integer input."),
]


def main() -> None:
    path = Path(__file__).with_name("benchmark-results.csv")
    with path.open("w", newline="") as output:
        writer = None
        batches = [
            ("easy", REVIEWS, classify_sentiment),
            ("hard", BUGS, explain_bug),
            ("strong-baseline", REVIEWS, lambda review: call_model(HARD_MODEL, sentiment_prompt(review), 8)),
        ]
        for task, inputs, run in batches:
            for index, (value, expected) in enumerate(inputs, 1):
                result = run(value)
                row = {"task": task, "index": index, "input": value, "expected": expected, **asdict(result)}
                row["text"] = "\n".join(line.rstrip() for line in result.text.splitlines())
                if writer is None:
                    writer = csv.DictWriter(output, fieldnames=row.keys(), lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
                output.flush()
                print(f"{task} {index}: {result.seconds:.2f}s", flush=True)


if __name__ == "__main__":
    main()
