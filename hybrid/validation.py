"""Validate exact textual evidence and structural invariants before RDF is emitted."""
from __future__ import annotations
from typing import Any

STATUSES = {'asserted', 'reported', 'uncertain', 'disputed'}
POLARITIES = {'positive', 'negative'}

class ExtractionError(ValueError):
    pass


def validate_extraction(passage: dict, result: dict) -> None:
    if not isinstance(result, dict) or not isinstance(result.get('claims'), list):
        raise ExtractionError(f"{passage['id']}: expected {{'claims': [...]}}")
    text = passage['text']
    for ci, claim in enumerate(result['claims']):
        where = f"{passage['id']} claim[{ci}]"
        if not isinstance(claim, dict):
            raise ExtractionError(f'{where}: not an object')
        for key in ('actor', 'action', 'action_type', 'polarity', 'epistemic_status', 'evidence'):
            if not isinstance(claim.get(key), str) or not claim[key].strip():
                raise ExtractionError(f'{where}: missing/non-string {key}')
        if claim['actor'].casefold() not in text.casefold():
            raise ExtractionError(f'{where}: actor not grounded in excerpt: {claim["actor"]!r}')
        if claim['polarity'] not in POLARITIES:
            raise ExtractionError(f'{where}: unrecognized polarity')
        if claim['epistemic_status'] not in STATUSES:
            raise ExtractionError(f'{where}: unrecognized epistemic status')
        if claim['evidence'].casefold() not in text.casefold():
            raise ExtractionError(f'{where}: evidence not an exact substring of the passage: {claim["evidence"]!r}')
        if not isinstance(claim.get('roles'), list):
            raise ExtractionError(f'{where}: roles must be a list (can be empty)')
        for ri, role in enumerate(claim['roles']):
            for key in ('label', 'evidence', 'rationale'):
                if not isinstance(role.get(key), str) or not role[key].strip():
                    raise ExtractionError(f'{where} role[{ri}]: missing {key}')
            if role['evidence'].casefold() not in text.casefold():
                raise ExtractionError(f'{where} role[{ri}]: role evidence not in the passage')
            if claim['polarity'] == 'negative':
                raise ExtractionError(f'{where} role[{ri}]: positive role inferred from a negated claim')


def validate_dataset(passages: list[dict], results: dict[str, Any]):
    ids = [p['id'] for p in passages]
    if len(set(ids)) != len(ids):
        raise ExtractionError('Duplicate input excerpt IDs')
    if set(ids) != set(results):
        raise ExtractionError(f'Input/result ID mismatch: {set(ids)^set(results)}')
    for p in passages:
        for key in ('id','text','source_id','source_title'):
            if not isinstance(p.get(key),str) or not p[key].strip():
                raise ExtractionError(f'Passage missing {key}')
        validate_extraction(p, results[p['id']])


def review_approved(reviews: dict, excerpt_id: str, claim_index: int, role_index: int, curated: bool) -> bool:
    if curated:
        return True
    return [claim_index, role_index] in reviews.get(excerpt_id, [])


def graph_integrity(graph, namespace, subset_only: bool = False) -> list[str]:
    """Checks explicit cardinality even without optional pySHACL installation.

    For legacy depictions, checks original five links; for new depictions checks
    review/status, claim/evidence span and positive asserted claim.
    """
    from rdflib import RDF
    cu=namespace
    problems=[]
    preds=[cu.hasEvidence,cu.hasSubject,cu.portraysAs,cu.triggeredBy,cu.derivedBy]
    for depiction in set(graph.subjects(RDF.type,cu.Depiction)):
        isnew=bool(list(graph.objects(depiction,cu.derivedFromClaim)))
        if subset_only and not isnew:continue
        for pred in preds:
            if len(list(graph.objects(depiction,pred))) != 1:
                problems.append(f'{depiction} should have exactly one {pred}')
        if isnew:
            for pred in [cu.derivedFromClaim,cu.hasEvidenceSpan,cu.hasReviewStatus]:
                if len(list(graph.objects(depiction,pred))) != 1:
                    problems.append(f'{depiction} should have exactly one {pred}')
            claim=next(graph.objects(depiction,cu.derivedFromClaim),None)
            if claim:
                if (claim,cu.claimPolarity,cu.Positive) not in graph or (claim,cu.claimStatus,cu.Asserted) not in graph:
                    problems.append(f'{depiction} backed by non-positive/non-asserted claim')
    for claim in set(graph.subjects(RDF.type,cu.NarrativeClaim)):
        for pred in [cu.claimAgent,cu.claimAction,cu.claimPolarity,cu.claimStatus,cu.claimEvidence]:
            if len(list(graph.objects(claim,pred))) != 1:
                problems.append(f'{claim} should have exactly one {pred}')
    for proposal in set(graph.subjects(RDF.type,cu.AIProposal)):
        for pred in [cu.proposalForClaim,cu.proposedRole,cu.proposalEvidence,cu.hasReviewStatus]:
            if len(list(graph.objects(proposal,pred))) != 1:
                problems.append(f'{proposal} should have exactly one {pred}')
        if (proposal,cu.hasReviewStatus,cu.Pending) not in graph:
            problems.append(f'{proposal} is not pending review')
    for span in set(graph.subjects(RDF.type,cu.EvidenceSpan)):
        excerpts=list(graph.objects(span,cu.evidenceInExcerpt))
        values=list(graph.objects(span,cu.spanText))
        if len(excerpts)!=1 or len(values)!=1:
            problems.append(f'{span}: bad evidence span cardinality')
        elif (excerpts[0],cu.paraphrase,None) not in graph:
            problems.append(f'{span}: excerpt has no text')
        else:
            excerpt_text=str(next(graph.objects(excerpts[0],cu.paraphrase)))
            if str(values[0]).casefold() not in excerpt_text.casefold():
                problems.append(f'{span}: evidence not found in excerpt')
    return problems
