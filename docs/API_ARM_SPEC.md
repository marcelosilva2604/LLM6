# Post hoc frontier-model arm (specified 2026-12-23 before any of its main outputs existed)

Purpose: describe how larger, API-served models behave on the same items as the eight local models, as a descriptive comparator for the local panel, which contains only small quantized models.
Models (the newest of each family available to the account on 2026-12-23): claude-sonnet-5-6, claude-fable-5-2 (Anthropic API); gpt-6.2-sol, gpt-6.3-astra (OpenAI API).
Items: data/items_main.jsonl and data/items_main_recall.jsonl, the same 1,278 prompts per model as in the main run; independent calls, no system prompt, no history.
Settings: low reasoning effort (output_config effort "low" for Anthropic; reasoning_effort "low" for OpenAI), output cap 1,024 tokens (reasoning tokens count for some models), JSON requested in the prompt (OpenAI also json_object response format). Temperature is not set on any API model because current reasoning models reject non-default sampling parameters; so outputs are not guaranteed deterministic. If a parameter is rejected with HTTP 400, it is dropped and the dropped parameter is recorded in each row.
Scoring: unchanged score.py, by code; no manual scoring; no model judge. Analysis: unchanged analyze.py, descriptive; no inference; no pooling across rules; compared with the local panel descriptively only.
Not a replacement of the main panel: the main results and all frozen files stay as they are.
A 12-item smoke test per model (results/raw_api_smoke/) checks only that requests work and the format parses; those outputs are not used.
