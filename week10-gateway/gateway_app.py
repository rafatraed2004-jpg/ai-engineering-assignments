"""Task-aware LiteLLM gateway with one fallback attempt and request accounting."""

import os
from dataclasses import dataclass
from time import perf_counter

os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
import litellm


@dataclass(frozen=True)
class Model:
    name: str
    api_base: str | None
    local: bool


@dataclass(frozen=True)
class Result:
    text: str
    primary: str
    model: str
    seconds: float
    cost_usd: float | None
    primary_failure: str | None


def model_config(role: str, default: str, port: int) -> Model:
    local = os.getenv(f"{role}_LOCAL", "1") == "1"
    base = os.getenv(f"{role}_API_BASE") or (f"http://127.0.0.1:{port}/v1" if local else None)
    return Model(
        os.getenv(f"{role}_MODEL", default),
        base,
        local,
    )


EASY_MODEL = model_config("EASY", "openai/qwen2.5-0.5b", 3101)
HARD_MODEL = model_config("HARD", "openai/llama3.1:8b", 3104)
FALLBACK_MODEL = model_config("FALLBACK", "openai/qwen2.5-coder-1.5b", 3102)
TIMEOUT = float(os.getenv("GATEWAY_TIMEOUT", "60"))


def call_model(primary: Model, prompt: str, max_tokens: int) -> Result:
    started = perf_counter()
    primary_failure = None
    models = [primary]
    if (primary.name, primary.api_base) != (FALLBACK_MODEL.name, FALLBACK_MODEL.api_base):
        models.append(FALLBACK_MODEL)

    for index, model in enumerate(models):
        try:
            kwargs = {}
            if model.api_base:
                kwargs["api_base"] = model.api_base
            if model.local:
                kwargs["api_key"] = "local"
            response = litellm.completion(
                model=model.name,
                messages=[{"role": "user", "content": prompt}],
                timeout=TIMEOUT,
                max_tokens=max_tokens,
                temperature=0,
                num_retries=0,
                **kwargs,
            )
            content = response.choices[0].message.content
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Model returned no text")
        except Exception as exc:
            if index == len(models) - 1:
                raise
            primary_failure = type(exc).__name__
            continue

        elapsed = perf_counter() - started
        cost = None
        if model.local:
            cost = 0.0
        else:
            try:
                cost = litellm.completion_cost(completion_response=response)
            except (ValueError, KeyError, litellm.NotFoundError):
                pass
        # A failed hosted attempt might still have been billed.
        if primary_failure and not primary.local:
            cost = None
        return Result(content.strip(), primary.name, model.name, elapsed, cost, primary_failure)


def route(task: str, prompt: str) -> Result:
    model, max_tokens = {"easy": (EASY_MODEL, 8), "hard": (HARD_MODEL, 150)}[task]
    return call_model(model, prompt, max_tokens)


def sentiment_prompt(review: str) -> str:
    return (
        "Read the review below. Specify whether the review is neutral, negative "
        f"or positive. Return exactly one of those words.\nReview: {review}"
    )


def classify_sentiment(review: str) -> Result:
    return route("easy", sentiment_prompt(review))


def explain_bug(code: str) -> Result:
    return route(
        "hard",
        "Identify the input or operation that causes the Python bug. "
        f"Write one short sentence describing the bug and one short sentence giving the fix.\n{code}",
    )


if __name__ == "__main__":
    print(classify_sentiment("This product totally changed my morning routine for the better!"))
    print(explain_bug("def avg(xs): return sum(xs) / len(xs)  # crashes on []"))
