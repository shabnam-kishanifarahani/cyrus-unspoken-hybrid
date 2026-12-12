# Study guide for our next sessions — Cyrus Unspoken Hybrid

We can study the extended project in **seven structured lessons**, focusing on what each component does and why it exists.

1. **The professor's critique:** why the original phrase-driven system fails on negation, uncertainty and new expressions; what "hybrid" really means.
2. **Ontology in Protégé:** classes vs individuals, `Depiction` versus `AIProposal`, `Agent`, `NarrativeClaim`, `EvidenceSpan`, property domains/ranges, OWL restrictions, open-world semantics.
3. **How the model is guided:** `hybrid/ontology_context.py`, `hybrid/llm.py`, ontology-derived vocabulary and JSON prompts, actors and open-vocabulary roles.
4. **Why review and validation matter:** `hybrid/validation.py`, `shapes/hybrid_shapes.ttl`, `hybrid/shacl_core.py`, exact evidence spans, cardinality and polarity checks.
5. **Building RDF:** `hybrid/graph.py`; walk through D01 (two actions), D02 (negation), D04 (two actors), D05 (novel role), and D09 (contradictory reports).
6. **SPARQL and browser:** explain each query's graph pattern, compare reviewed with pending, inspect a trace in `web/hybrid_index.html`.
7. **Research defense:** distinguish a working demonstration from independent evaluation; explain HermiT versus SHACL versus Python versus a language model. Prepare a 5-minute demonstration and take difficult questions.

## Five sentences to memorize only after understanding

- "We represent roles as source-specific depictions, not historically verified properties of Cyrus."
- "An AI model proposes claims and roles; our validation and review system determines which representations enter the approved graph."
- "Negation, reported speech and uncertainty are recorded as claim properties instead of silently converted into affirmative roles."
- "OWL provides vocabulary and logical meaning; SHACL checks whether explicit RDF links and values satisfy structural requirements."
- "We have demonstrated the architecture, but its generalization requires an independent, held-out evaluation."

## Oral-defense practice questions

- Why is `Restorer` an individual rather than an OWL class?
- Why is `Depiction` distinct from `AIProposal`?
- What does OWL's open-world assumption mean when evidence is missing?
- Why is SHACL useful when OWL already has restrictions?
- Can an LLM propose a new role without creating a new OWL class?
- How do you avoid assuming the actor is always Cyrus?
- Why does a negated action not automatically imply an anti-role?
- What do you gain by separating `asserted`, `reported`, `uncertain`, and `disputed` claims?
- Why can't you claim that passing 15 tests proves model accuracy?
- What would a convincing generalization benchmark look like?

**Study starting point:** open `web/hybrid_index.html`, then trace D01 through `output_hybrid/combined.ttl` and Query 04. We'll do this step by step when you're ready.
