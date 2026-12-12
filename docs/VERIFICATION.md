# Verification and research status

This file describes checks performed on the complete working version, with the public repository containing the same implementation and generated demonstration data (private transcripts and presentation files were excluded for publication).

- A run of `python -m pytest tests/test_hybrid.py -q --disable-warnings` returned **18 passed**.
- A run of `python run_hybrid.py validate` returned structural check passed (851 triples) and **SHACL-Core subset PASS**.
- All six new SPARQL queries were previously run, with result row counts 8, 5, 7, 10, 2, and 1 respectively.
- The shipped browser is static, generated from data and previously tested in Chromium. It does **not** invoke SPARQL or an AI model itself.
- The demo corpus consists of **12 constructed examples**, 18 manually curated claims, 10 illustrative accepted depictions, and 5 pending role proposals.
- **Not run:** live LLM extraction against an external or local model, Protégé/HermiT reasoner, full `pyshacl` in the previous build environment, or accuracy assessment on independently annotated historical text.

To reproduce locally, install `requirements-hybrid.txt` and run the test and validation commands in `README.md`. Results for live model performance are deliberately **not** asserted. A positive structural check and good-looking demonstration cannot establish semantic correctness or historical truth.
