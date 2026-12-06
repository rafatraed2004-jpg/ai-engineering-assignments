# Task-aware model gateway

Requires Python 3.10 or newer and local model endpoints. Install with
`python -m pip install -r requirements.txt`.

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
python -m unittest -v
python benchmark.py
```

Set `EASY_MODEL`, `HARD_MODEL`, or `FALLBACK_MODEL` to override the
LiteLLM model IDs. For hosted models, set the corresponding `*_LOCAL=0`
and the provider's API-key environment variable. `GATEWAY_TIMEOUT` is the
timeout for each attempt in seconds. Hosted costs come from LiteLLM when
pricing is available. The CSV leaves cost blank when it cannot be established.
