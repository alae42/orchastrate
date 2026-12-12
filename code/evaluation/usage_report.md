# Token usage and cost report

Run: `20261212T153629Z-nollm-scored` (no-llm mode), 500 requests, the run that wrote the submitted `output.csv`.
Prices (USD per 1M tokens) from the providers' official pricing pages, checked not yet checked:

- deepseek: input 0.0, cached input 0.0, output 0.0
- gemini: input 0.0, cached input 0.0, output 0.0

## Agent run (per-request roles: spec, creative gate, narrative)

No model calls: this run used `--no-llm` (deterministic safety-net mode).


## One-time creative description pass (vision, cached in `cache/creatives.json`)

Not run yet.

## Evaluator LLM judge (not part of producing output.csv)

Not run, or rule checks only (`--no-judge`).

## Overall

No model calls recorded.

