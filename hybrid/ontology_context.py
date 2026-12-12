"""Derive the extraction system's ontology guide from the actual OWL graph."""
from pathlib import Path
from rdflib import Graph,RDF,RDFS,OWL
from .graph import CU, ROOT

def ontology_guide(path:Path|None=None)->str:
    """Source terminology comes from the ontology instead of a duplicate Python enum."""
    g=Graph().parse(path or ROOT/'ontology'/'cyrus_unspoken_hybrid.ttl',format='turtle')
    concept_names=['Source','Excerpt','Agent','Action','NarrativeClaim','EvidenceSpan','TacitRole','Depiction','AIProposal','Polarity','EpistemicStatus']
    lines=['Ontology: Cyrus Unspoken; interpretations are attached to source passages, not historical truth.','Classes:']
    for name in concept_names:
        node=CU[name]
        label=next(g.objects(node,RDFS.label),name)
        lines.append(f'- {name} ({label})')
    object_property_names=['hasEvidence','hasSubject','portraysAs','triggeredBy','derivedBy','claimAgent','claimAction','claimPolarity','claimStatus','claimEvidence','proposalForClaim','proposedRole','evidenceInExcerpt']
    lines.append('Relevant object properties: '+', '.join(object_property_names))
    existing=sorted(str(next(g.objects(role,RDFS.label),role.split('/')[-1])) for role in g.subjects(RDF.type,CU.TacitRole))
    lines.append('Existing TacitRole individuals (open vocabulary; propose new ones when justified): '+', '.join(existing))
    lines.append('DO NOT model Restorer as an OWL class of Cyrus. Depiction represents a passage-specific role that requires provenance.')
    lines.append('Polarity individuals: Positive, Negative. EpistemicStatus individuals: Asserted, Reported, Uncertain, Disputed.')
    return '\n'.join(lines)
