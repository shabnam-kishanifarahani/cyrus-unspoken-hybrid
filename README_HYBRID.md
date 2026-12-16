# CYRUS UNSPOKEN / HYBRID
### Ontology-guided narrative interpretation — research extension, November 2026

Collaboratively developed by Shabnam Kishanifarahani, Saman Abdolrashidi, and Mahboobeh Shafaei Darestani at the University of Bologna.

**Detailed technical guide.** This public-repository version retains the baseline implementation (`src/`, `data/excerpts.csv`, `ontology/cyrus_unspoken.ttl`, `queries/`, `output/`, `web/index.html`) and saves the original project README in `docs/README_ORIGINAL_KRKE.md`. It also contains the separately identified hybrid extension. The new version responds to Prof. Gangemi's feedback about flexible role formation, contextual reasoning, negation, uncertainty, and the limitations of hand-written phrase rules.

## What works immediately without an AI account

1. Open **`web/hybrid_index.html`** in your browser to explore the new, working evidence browser. It is a static local HTML file, not an AI API client.
2. Open **`ontology/cyrus_unspoken_hybrid.ttl`** in Protégé to inspect the updated OWL model; open **`output_hybrid/with_legacy.ttl`** to inspect both the original facts and new constructed examples. Use `output_hybrid/combined.ttl` for the extension alone.
3. Read **`output_hybrid/query_results.md`**, which contains real results from executing all six new SPARQL queries.
4. Run `python run_hybrid.py demo` to regenerate the demonstration (requires `rdflib`).
5. Run `python -m pytest -q tests/test_hybrid.py --disable-warnings` to check the implementation (requires `pytest`).

**Important honesty:** Demo passages are invented, controlled examples, not historical excerpts. Their labels were constructed to exercise the design, not predicted by an LLM or independently annotated for accuracy evaluation. A fully configured LLM pipeline is included, but live inference has not been executed in the build environment because no model endpoint or API credentials were available. A full external OWL reasoner/pySHACL run was also unavailable here. These tests still need to be run before any generalization claims.

## Quick start (Windows)

```powershell
cd path\to\Cyrus_Unspoken_Hybrid
py -m pip install -r requirements-hybrid.txt
py run_hybrid.py demo
py run_hybrid.py validate
py -m pytest -q tests/test_hybrid.py --disable-warnings
```

`pyshacl` is optional at runtime because the project contains a **clearly limited** fallback for the SHACL-Core features used in its shapes. Installing `pyshacl` enables full SHACL validation. The report says which one actually ran.

## Architecture

```text
Historical source excerpt (with provenance)
        |                             (optional LLM: Ollama or OpenAI-compatible)
        v
Ontology-conditioned extraction prompt <--- ontology/cyrus_unspoken_hybrid.ttl
        |
        v
Structured claims: actors, actions, evidence spans, polarity, epistemic status
        |
        v
Exact substring & schema checks --> Invalid results rejected
        |
        v
Role suggestions ---------> AIProposal / Pending (NOT accepted as historical fact)
        |
        v
Human review CSV --> Depiction / Approved (evidence + claim + rule attached)
        |
        v
RDF knowledge graph + OWL classes + SHACL checks
        |
        +----> SPARQL queries (queries_hybrid/)
        +----> Offline evidence browser (web/hybrid_index.html)
        +----> Independently annotated evaluation (ONLY with external gold labels)
```

**Key design decision:** The original role-specific `Depiction` remains. New `AIProposal` individuals are intentionally distinct and cannot be silently promoted to approved depictions. Claims that are negated, reported, uncertain or disputed are preserved but not automatically approved as roles. The model may propose new role names, while the ontology controls how those suggestions are represented.

## Using an actual AI model

### Option A: Local Ollama (no hosted API key)

Install Ollama independently and download a capable instruction model compatible with your system. The model must be running. Replace `YOUR_LOCAL_MODEL` with an installed model name:

```bash
python run_hybrid.py analyze --input data/historical_14_input.jsonl --backend ollama --model YOUR_LOCAL_MODEL
```

### Option B: OpenAI-compatible Chat Completions service

The included OpenAI adapter uses `OPENAI_API_KEY` from your environment (it is never written to your files). In PowerShell:

```powershell
$env:OPENAI_API_KEY="your_key_here"
py run_hybrid.py analyze --input data/historical_14_input.jsonl --backend openai --model MODEL_NAME
```

This *sends the selected passages to your chosen provider*. Make sure you have permission and are comfortable doing so. No model is bundled, no paid account is created, and no inference is claimed to have run. The adapter assumes an endpoint compatible with the documented JSON-mode Chat Completions response. Provider-specific differences may require adjustment. See `docs/model_workflow.md`.

### Human approval and graph generation

An `analyze` run creates `output_hybrid/model_extractions.json` and `output_hybrid/review_sheet.csv`. Inspect the evidence and edit **only the `approve` column** from `no` to `yes` for eligible candidate roles you actually accept. A candidate is eligible for approval only when the attributed action is positive and `epistemic_status=asserted`.

Then run:

```bash
python run_hybrid.py build --input data/historical_14_input.jsonl --extractions output_hybrid/model_extractions.json --reviews output_hybrid/review_sheet.csv
python run_hybrid.py validate
```

The generated `output_hybrid/approved.ttl` contains only reviewed depictions. `output_hybrid/proposals.ttl` contains still-unapproved model suggestions. `combined.ttl` contains both, with distinguishable types. **Human acceptance confirms a model interpretation is suitable for this analysis, not that the historical claim is true.**

## File map

| Location | Content |
|---|---|
| `ontology/cyrus_unspoken_hybrid.ttl` | OWL classes/properties, expanded Actor/Claim/Evidence/Proposal terminology, OWL restrictions |
| `shapes/hybrid_shapes.ttl` | SHACL checks for depiction provenance, claim evidence, polarity and proposal status |
| `hybrid/` | Model adapter, schema/grounding checks, RDF builder, subset SHACL checker, offline browser generator, ontology-derived prompt guide |
| `run_hybrid.py` | Reproducible CLI: demo / analyze / review-sheet / build / validate / evaluate |
| `data/hybrid_demo_passages.jsonl` | Twelve constructed limitation-testing passages, explicitly NOT historical evidence |
| `data/hybrid_demo_curated.json` | Illustrative curated annotations (not machine predictions or independent ground truth) |
| `data/historical_14_input.jsonl` | The original 14 paraphrases prepared as optional AI input, with their original contexts |
| `data/example_review_sheet.csv` | Editable example of a human review spreadsheet |
| `data/independent_gold_TEMPLATE.json` | Blank evaluation format; deliberately not filled with pretend gold labels |
| `queries_hybrid/*.sparql` | Six genuine SPARQL queries on the hybrid model |
| `output_hybrid/*.ttl` | Materialized demonstration graphs, including `with_legacy.ttl` |
| `output_hybrid/query_results.md` | Query results executed locally; counted, not invented |
| `output_hybrid/validation.json` | Structural and partial/full SHACL validation result, honestly labeled |
| `web/hybrid_index.html` | Self-contained interactive evidence browser, verified in Chromium |
| `docs/hybrid_*.md`, `docs/protege_workflow.md` | Architecture, research limitations, study notes, Protégé steps |
| `tests/test_hybrid.py` | Automated tests, including negative and multi-actor cases |


## Main research limitations

- The new code is an **implementation of a hybrid workflow**, not a scientific demonstration of improved accuracy. Full generalization requires an actually run model, unseen independent test passages, and reviewers not involved in designing the extractor.
- `IdealRuler` and other candidate roles are narrative interpretations and may be contested. Negative claims are not converted into an automatic “anti-role” without positive evidence.
- Claims, actors and spans undergo deterministic checks, but these checks cannot prove that a role is historically correct or that an LLM extracted every action.
- OWL uses open-world semantics. SHACL is for explicit data integrity. Neither replaces historical source criticism.

See `docs/hybrid_research_report.md` for the academic rationale and `docs/study_guide.md` for how we can study the project section by section.
