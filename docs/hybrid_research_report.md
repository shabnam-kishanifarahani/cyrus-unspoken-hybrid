# Cyrus Unspoken: A Review-First Neuro-Symbolic Research Extension

Collaboratively developed by Shabnam Kishanifarahani, Saman Abdolrashidi, and Mahboobeh Shafaei Darestani at the University of Bologna.

## Summary

The original project represented selected actions described in three works about Cyrus the Great as a collection of source-linked RDF depictions. It used 14 curated English paraphrases and a small set of Python phrase patterns and role rules. Its perfect internal agreement score was not an external accuracy estimate. The extension does not discard that original work. Instead, it makes ontology-guided AI interpretation possible on new passages and introduces separate claim, evidence, and reviewer-state entities.

## Research question

**Can ontology-guided extraction propose context-sensitive, source-grounded narrative roles on unfamiliar historical texts while distinguishing claim polarity, uncertainty, and narrator attribution, and without presenting interpretations as established historical facts?**

This question is not answered yet by an actual model evaluation. The package offers a reproducible system and methodological test bed for answering it.

## Relationship to the professor's feedback

The feedback transcript identified the limits of writing more rules for every variation: negation, longer passages, connected or emergent roles, analogy, and contextual sensitivity. It suggested combining semantic representation with AI rather than relying entirely on fixed symbolic string patterns. The professor explicitly did not require the group to restart the project. This extension uses that feedback as research direction, not as a claim that any particular new implementation was mandated.

## Architecture and modeling

### 1. Source and time layers

The original 14 paraphrases retain source references, historical event time, and narrator context. The extension adds an input JSONL format that can store new texts and source metadata. Newly invented test examples are marked synthetic and never treated as historical records.

### 2. Ontology

`ontology/cyrus_unspoken_hybrid.ttl` preserves `Source`, `Excerpt`, `Action`, `TacitRole`, `Depiction`, `Rule`, `HistoricalContext` and `NarratorContext`, and extends them with:

- `Agent` and `CollectiveAgent`: distinguish Cyrus from a collective actor such as an army; `Person` is a subclass of `Agent`.
- `NarrativeClaim`: a passage-attributed statement about an action or characterization.
- `EvidenceSpan`: contiguous original text used to ground the claim or suggested role.
- `Polarity`: positive versus negated claims.
- `EpistemicStatus`: asserted, reported, uncertain, and disputed claims.
- `AIProposal`: a candidate role **not yet** approved as a `Depiction`.
- `ReviewStatus` and `InterpretationMethod`: preserve the provenance of editorial decisions.

`Restorer` is an individual of `TacitRole`, never an OWL class asserted directly of Cyrus. Newly proposed roles are dynamically created as **individuals** of that class. Arbitrary new action categories remain descriptive strings attached to `Action` instances, preventing uncontrolled generation of OWL classes.

A refined actor-property range uses `Agent` rather than `Person`, so a collective actor does not become a person merely through a property-range axiom. The original ontology and its outputs remain intact; the combined legacy view excludes the superseded original TBox axioms when merging with the extension.

### 3. Extraction and evidence checking

In actual model mode the program reads vocabulary descriptions from the ontology and sends a structured instruction plus a source passage to a user-selected model. It requires a JSON object with a list of claims and candidate role labels. Each claim records actor, action, type, polarity, epistemic status, and an exact textual span. The validator rejects unknown statuses, missing fields, unsupported actor names and text that cannot be found verbatim in the excerpt. It disallows positive roles on negated claims.

These checks help catch some hallucinations. They cannot establish semantic correctness. A model can make an incorrect inference even while quoting a real substring.

### 4. Review separation

A non-negated, asserted candidate may be approved using an editable CSV review sheet. Only approved candidates become `Depiction` instances. All other candidate roles become `AIProposal` instances with `Pending` status. Reported, disputed, uncertain and negated claims remain inspectable. The system does not mistake "a chronicle said X" for a verified historical fact.

The `demo` mode uses 12 constructed texts and **curated illustrative decisions** to demonstrate the approved graph path without a model. Its 10 reviewed roles and 5 pending proposals are counts of examples, not accuracy results.

### 5. RDF, OWL and SHACL

The RDF pipeline writes explicit claims, approved depictions, pending proposals, the combined hybrid graph, and a merged legacy view. OWL defines classes and property meanings. Existential restrictions for depictions formalize assumptions under open-world semantics but do not detect incomplete records by themselves.

`shapes/hybrid_shapes.ttl` defines explicit SHACL cardinalities and type constraints for the five classic depiction relationships and new claim, evidence-span, proposal and review relationships. A minimal local SHACL-Core subset validator checks the supported features. With an installed `pyshacl`, the same pipeline additionally runs full SHACL validation. In the current prepared package, the subset validator was executed and passed; **full pySHACL was not available**.

### 6. SPARQL and browser

The six new queries count reviewed roles, list pending candidates, inspect negative/uncertain claims, trace reviewed roles to evidence, detect passages with multiple actors, and identify cases with no actions. Results were executed against the generated hybrid graph. The offline browser embeds the generated view as JSON; it does not execute LLM extraction, validation, or SPARQL internally. Review status is visible in each result.

## Constructed challenge examples

| Challenge | Example ID | Expected architectural behavior |
|---|---|---|
| Multiple actions | D01 | Two separate actions, two roles |
| Negation | D02 | Negative claim, no approved Restorer |
| Uncertainty | D03 | Proposed Restorer remains pending |
| Distinct actors | D04 / D08 | Distinguish Cyrus, Araspes and army |
| A novel role from titles | D05 | DynasticLegitimizer as an *illustrative new role* |
| Conflicting claims | D06 | Two disputed proposals, no historical verdict |
| Role plurality | D07 / D11 | Separate action-linked portrayals |
| Conflicting attributed statements | D09 | No positive role from the negated claim; report is pending |
| Reported unsupported act | D10 | No automatic approved Conqueror |
| No actionable claim | D12 | Empty claims permitted |

D05 deliberately responds to a professor's question about whether royal titles might imply a narrative role, but its invented modern example is **not** new evidence from the Cyrus Cylinder. No role should be attached to a historical excerpt without a documented source and argument.

## Limitations and risks

1. The program has not yet run a live language model. A model service, model choice and provider authorization are required.
2. A model might be wrong about co-reference, multiple actions, negation scope, source attributions, or a role's appropriateness.
3. Exact-string checking fails if a model paraphrases evidence rather than quoting it. This is deliberate for auditability.
4. Two conflicting historical sources need per-source provenance and potentially different narrator contexts. The extension supports that structure but does not adjudicate historical truth.
5. A reviewer-approved role is not an assertion of a real-world fact.
6. A SHACL-compliant RDF graph can still contain poor or historically inaccurate interpretations.
7. The local test examples were built together with the system, so their success is not external generalization.
8. A full OWL DL consistency run in Protégé/HermiT and full pySHACL run remain independent verification steps.

## Next real scientific experiment

Obtain a fresh set of source-linked historical excerpts **not used for pattern/prompt design**. Have at least two independent annotators mark actor, actions, negation, modality, exact evidence spans and candidate portrayals. Reconcile disagreements into a held-out reference set. Freeze model selection and instructions. Run the original and hybrid pipelines on the same held-out passages, report failures and abstentions, quantify evidence-span validity and precision/recall of approved role pairs, then provide qualitative error analysis. Do not treat the curated 12 demonstration cases as an external benchmark.
