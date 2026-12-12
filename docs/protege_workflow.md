# Protégé and logical-validation walkthrough

This is a step-by-step inspection guide, not evidence that an external OWL reasoner already ran.

**Official software:** https://protege.stanford.edu/software/
**Official getting started:** https://protegeproject.github.io/protege/getting-started/
**pySHACL implementation:** https://github.com/RDFLib/pySHACL

## Part A — Ontology in Protégé Desktop

1. Install Protégé Desktop from the official website.
2. Choose **File → Open** and open `ontology/cyrus_unspoken_hybrid.ttl` for the TBox, **or** `output_hybrid/with_legacy.ttl` for TBox + old historical instance data + new constructed demonstration data.
3. Look under **Entities → Classes** for `Agent`, `Person`, `CollectiveAgent`, `NarrativeClaim`, `EvidenceSpan`, `AIProposal`, `Depiction`, `TacitRole`.
4. Inspect **Object properties** for `hasEvidence`, `hasSubject`, `portraysAs`, `claimAgent`, `claimEvidence`, `claimPolarity`, `claimStatus`, `proposedRole`, `proposalForClaim`.
5. Under **Individuals**, inspect `cu:Cyrus`, `cu:Restorer`, `cu:Positive`, `cu:Negative`, `cu:Reported`, as well as selected `hybrid_*` individuals when viewing `with_legacy.ttl`.
6. Check that `Restorer` is a **TacitRole individual**, not a class asserted on Cyrus.
7. Use **Reasoner → HermiT → Start reasoner** (exact UI labels may vary) to classify and inspect consistency. This reasoner will not apply the project's Python or language-model extraction logic.

## Part B — SHACL validation

From the project root:

```bash
python -m pip install -r requirements-hybrid.txt
python run_hybrid.py demo
python run_hybrid.py validate
```

If pySHACL is installed, the `validate` command runs full SHACL validation on `output_hybrid/combined.ttl` using `shapes/hybrid_shapes.ttl` with RDFS entailment. If pySHACL is unavailable, a bundled limited SHACL-Core checker runs and prints an explicit limitation. It supports only the actual shape constraints used in this project and is not a general-purpose substitute for pySHACL.

The OWL ontology is open-world: a reasoner can assume that some unnamed required evidence exists. SHACL explicitly checks whether a linked evidence node is present in the submitted data.

## Part C — Querying

Open `output_hybrid/combined.ttl` in a SPARQL workbench, or run `python run_hybrid.py demo` and examine the automatically written `output_hybrid/query_results.md`.

Six hybrid queries under `queries_hybrid/` cover approved roles, pending proposals, polarity and epistemic state, evidence traces, multiple actors, and abstention.

## What to report to a professor

- *Verified locally:* RDF/Turtle parsing, project-specific structural checking, limited SHACL-Core checking, generated SPARQL results, model-independent browser interactions, and automated Python tests.
- *Not verified locally in this deliverable:* an external OWL DL reasoner execution in Protégé and full pySHACL, because the relevant software/dependency was unavailable in the build environment.
- *Not experimentally established:* that an LLM or the hybrid architecture outperforms the earlier hard-coded system on unseen historical texts.
