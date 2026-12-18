# Task-aware model gateway

From this directory, use Python 3.10 or newer and run `python -m pip install -r requirements.txt`. If your environment uses a SOCKS proxy, also run `python -m pip install "httpx[socks]"`.

## Check the routing logic

Run `python -m unittest -v`. The four tests use simulated model responses, so they work without model downloads or API keys.

## Reproduce the benchmark

With llama.cpp, run these OpenAI-compatible endpoints. The benchmark used
Q4_K_M weights with two CPU threads.

| Model | llama-server arguments |
| --- | --- |
| Qwen2.5 0.5B Instruct | `--alias qwen2.5-0.5b --port 3101` |
| Llama 3.1 8B Instruct | `--alias llama3.1:8b --port 3104 --jinja` |
| Qwen2.5-Coder 1.5B Instruct | `--alias qwen2.5-coder-1.5b --port 3102` |

Add `-m /path/to/model.gguf -t 2 -c 4096` to the commands. Configure the
gateway endpoints:

```sh
export EASY_API_BASE=http://127.0.0.1:3101/v1
export HARD_API_BASE=http://127.0.0.1:3104/v1
export FALLBACK_API_BASE=http://127.0.0.1:3102/v1
export GATEWAY_TIMEOUT=140
python gateway_app.py
python benchmark.py
```

The benchmark writes 10 sentiment results, 10 bug explanations and 10 strong-model baseline results to `benchmark-results.csv`. Save a copy of the original CSV before rerunning if you want to compare measurements.

Set `EASY_MODEL`, `HARD_MODEL`, or `FALLBACK_MODEL` to override the
LiteLLM model IDs. For hosted models, set the corresponding `*_LOCAL=0`
and the provider's API-key environment variable. `GATEWAY_TIMEOUT` is the
timeout for each attempt in seconds. Hosted costs come from LiteLLM when
pricing is available. The CSV leaves cost blank when it cannot be established.
