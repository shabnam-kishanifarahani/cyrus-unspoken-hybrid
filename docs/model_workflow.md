# Reproducible model-assisted workflow

The live model is a configurable dependency, not bundled in this repository. Choose either a local Ollama model or an OpenAI-compatible Chat Completions service. No AI is run by the offline `demo` command.

## Inputs

`data/historical_14_input.jsonl` contains the 14 original English paraphrases with original source and context metadata. It is ready for optional model analysis. Other inputs can be JSONL or CSV with at least `id`, `text` (or `paraphrase`), `source_id`, and `source_title`.

## 1. Run an extraction

```bash
python run_hybrid.py analyze --input data/historical_14_input.jsonl --backend ollama --model YOUR_INSTALLED_MODEL
```

Or set your `OPENAI_API_KEY` in the shell and use `--backend openai --model YOUR_AVAILABLE_MODEL`.

For local Ollama the program expects a running `http://127.0.0.1:11434/api/chat` service. For the OpenAI-compatible adapter it expects `/chat/completions` with JSON response mode. Use `--base-url` if your provider uses a different compatible base URL. The selected provider may send extracted passage text to a remote machine, so review privacy implications.

The ontology's class, property and role vocabulary is extracted from `ontology/cyrus_unspoken_hybrid.ttl` and inserted into the model instruction. The JSON output must contain `claims`, and each claim has `actor`, `action`, `action_type`, `polarity`, `epistemic_status`, `evidence`, and `roles`. Every role has `label`, `evidence`, `rationale`.

Input and output are validated, including exact span grounding and matching actor strings. An invalid model output raises an error rather than silently creating graph data. The program saves successful extractions incrementally so completed passage outputs can be inspected if a later call fails.

## 2. Review the extracted proposals

Open `output_hybrid/model_extractions.json` alongside `output_hybrid/review_sheet.csv`.

Each sheet row identifies the excerpt, claim index, role index, action, actor, evidence, polarity, epistemic status, and whether the row is eligible for approval. Do not approve rows with negation, reported speech, uncertainty or explicit dispute; the program also blocks this automatically. Mark the `approve` column `yes` only after independently checking that the role is a defensible source-specific interpretation.

## 3. Build reviewed and pending graphs

```bash
python run_hybrid.py build --input data/historical_14_input.jsonl --extractions output_hybrid/model_extractions.json --reviews output_hybrid/review_sheet.csv
python run_hybrid.py validate
```

The graph preserves all claims. Approved roles become `cu:Depiction`. Pending candidates remain `cu:AIProposal`. Both are linked to evidence and never mean historical proof. The combined graph includes the ontology and every reviewed/pending record.

## 4. Explore and query

Open `web/hybrid_index.html`, filter by role and review status, and examine original evidence. Use the SPARQL queries under `queries_hybrid/` and `output_hybrid/query_results.md` to investigate graph relationships.

## 5. Evaluate only with independent annotation

Prepare `gold.json` like:

```json
{"labels":{"X01":[["Cyrus","Restorer"]],"X02":[]}}
```

The exact passage IDs must match your input. Do NOT copy the system's own predicted labels to make this file: that would produce circular evaluation. Run:

```bash
python run_hybrid.py evaluate --graph output_hybrid/combined.ttl --gold gold.json
```

The resulting precision/recall/F1 assesses only approved `(actor, role)` pairs for the explicitly supplied passages. Other evaluation dimensions (action spans, modality, context correctness) should be scored separately in a proper study.

## Operational notes

- The model may reject a JSON-mode request if the provider does not support that response format. Adapt the adapter and document the provider/version before making claims.
- LLM outputs are **proposals**, not facts. No model can remove the need for source criticism and human review.
- Ollama/API inference has not been executed in the delivered environment; working integration is implemented but externally unverified.
- Do not commit API keys or private inputs to this repository.
