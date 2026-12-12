"""Construct reviewed RDF depictions separately from unreviewed AI proposals."""
from __future__ import annotations
import hashlib
import re
from collections import Counter
from pathlib import Path
from rdflib import Graph,Literal,Namespace,RDF,RDFS,URIRef
from rdflib.namespace import DCTERMS, XSD
from .validation import validate_dataset,review_approved,graph_integrity

ROOT=Path(__file__).resolve().parents[1]
CU=Namespace('https://example.org/cyrus-unspoken/')

def slug(s: str) -> str:
    value=re.sub('[^a-zA-Z0-9]+','_',s).strip('_')[:44] or 'unnamed'
    return value+'_'+hashlib.sha1(s.encode('utf-8')).hexdigest()[:8]

def make_graph(passages: list[dict], results: dict, reviews: dict | None = None, curated: bool = False) -> tuple[Graph,Graph,Graph,dict]:
    """Return explicit, approved, pending-proposals graphs and browser data.

    All model-generated roles remain PENDING until a separate review file approves
    a positive, asserted claim. Curated demo annotations are pre-reviewed *examples*.
    """
    validate_dataset(passages,results)
    reviews=reviews or {}
    exg,approved,proposed=Graph(),Graph(),Graph()
    for g in (exg,approved,proposed):
        g.bind('cu',CU);g.bind('dcterms',DCTERMS)
    dataset=CU.demo_synthetic_dataset if curated else CU.user_text_dataset
    exg.add((dataset,RDF.type,CU.Dataset))
    exg.add((dataset,RDFS.label,Literal('Constructed demonstration passages' if curated else 'User-supplied passages')))
    web=[]
    summaries=Counter()
    for p in passages:
        pid=p['id']; text=p['text']
        ex=CU['hybrid_excerpt_'+slug(pid)]
        source=CU['hybrid_source_'+slug(p['source_id'])]
        exg.add((source,RDF.type,CU.Source))
        exg.add((source,DCTERMS.title,Literal(p['source_title'])))
        exg.add((ex,RDF.type,CU.Excerpt))
        exg.add((ex,CU.paraphrase,Literal(text)))
        exg.add((ex,CU.fromSource,source))
        exg.add((ex,CU.sourceLocator,Literal(p.get('locator',pid))))
        exg.add((ex,CU.inDataset,dataset))
        exg.add((ex,CU.isSynthetic,Literal(bool(p.get('synthetic',False)),datatype=XSD.boolean)))
        if p.get('source_url','').startswith(('https://','http://')):
            exg.add((ex,DCTERMS.source,URIRef(p['source_url'])))
        narr=CU['hybrid_narrator_'+slug(p['source_id'])]
        exg.add((narr,RDF.type,CU.NarratorContext))
        exg.add((narr,CU.narratorPeriod,Literal(p.get('narrator_period','Unknown'))))
        exg.add((narr,CU.narratorViewpoint,Literal(p.get('viewpoint','Unspecified'))))
        exg.add((source,CU.hasNarratorContext,narr))
        hist=CU['hybrid_historical_'+slug(pid)]
        exg.add((hist,RDF.type,CU.HistoricalContext))
        exg.add((hist,CU.narratedPeriod,Literal(p.get('narrated_period','Unknown'))))
        exg.add((ex,CU.hasHistoricalContext,hist))
        w={'id':pid,'text':text,'source':p['source_title'],'locator':p.get('locator',pid),
           'source_url':p.get('source_url',''),'narrated_period':p.get('narrated_period','Unknown'),
           'narrator_period':p.get('narrator_period','Unknown'),'synthetic':bool(p.get('synthetic',False)),'claims':[]}
        for ci,claim in enumerate(results[pid]['claims']):
            cid=CU[f'hybrid_claim_{slug(pid)}_{ci}']
            act=CU[f'hybrid_action_{slug(pid)}_{ci}']
            actor=CU['hybrid_actor_'+slug(claim['actor'])] if claim['actor']!='Cyrus' else CU.Cyrus
            exg.add((actor,RDF.type,CU.CollectiveAgent if 'army' in claim['actor'].lower() else CU.Person))
            if actor != CU.Cyrus:
                exg.add((actor,RDFS.label,Literal(claim['actor'])))
            exg.add((act,RDF.type,CU.Action))
            if claim['action_type'] in ('Restoration','Conquest','GoodGovernance'):
                exg.add((act,RDF.type,CU[claim['action_type']]))
            exg.add((act,CU.actionLabel,Literal(claim['action'])))
            exg.add((act,CU.actionCategory,Literal(claim['action_type'])))
            exg.add((act,CU.hasAgent,actor))
            exg.add((ex,CU.depictsAction,act))
            exg.add((cid,RDF.type,CU.NarrativeClaim))
            for predicate,object_ in [(CU.claimAgent,actor),(CU.claimAction,act),(CU.claimPolarity,CU.Positive if claim['polarity']=='positive' else CU.Negative),
                    (CU.claimStatus,CU[claim['epistemic_status'].capitalize()])]:
                exg.add((cid,predicate,object_))
            exg.add((ex,CU.hasNarrativeClaim,cid))
            span=CU[f'hybrid_span_{slug(pid)}_{ci}']
            exg.add((span,RDF.type,CU.EvidenceSpan))
            exg.add((span,CU.spanText,Literal(claim['evidence'])))
            exg.add((span,CU.evidenceInExcerpt,ex))
            exg.add((cid,CU.claimEvidence,span))
            wc={'actor':claim['actor'],'action':claim['action'],'action_type':claim['action_type'],
               'polarity':claim['polarity'],'epistemic_status':claim['epistemic_status'],
               'evidence':claim['evidence'],'roles':[]}
            summaries['claims']+=1
            for ri,role in enumerate(claim['roles']):
                role_uri=CU[role['label']] if role['label'] in ('Restorer','Conqueror','IdealRuler') else CU['hybrid_role_'+slug(role['label'])]
                exg.add((role_uri,RDF.type,CU.TacitRole))
                if role['label'] not in ('Restorer','Conqueror','IdealRuler'):
                    exg.add((role_uri,RDFS.label,Literal(role['label'])))
                rs=CU[f'hybrid_span_role_{slug(pid)}_{ci}_{ri}']
                exg.add((rs,RDF.type,CU.EvidenceSpan))
                exg.add((rs,CU.spanText,Literal(role['evidence'])))
                exg.add((rs,CU.evidenceInExcerpt,ex))
                approved_flag=(claim['polarity']=='positive' and claim['epistemic_status']=='asserted' and review_approved(reviews,pid,ci,ri,curated))
                if approved_flag:
                    dep=CU[f'hybrid_depiction_{slug(pid)}_{ci}_{ri}']
                    rule=CU.CuratedReviewRule if curated else CU.HumanApprovalRule
                    approved.add((rule,RDF.type,CU.Rule))
                    approved.add((rule,RDFS.label,Literal('Curated demonstration annotation' if curated else 'Human approval of an AI role proposal')))
                    for pred,obj in [(RDF.type,CU.Depiction),(CU.hasSubject,actor),(CU.hasEvidence,ex),(CU.hasEvidenceSpan,rs),
                                     (CU.triggeredBy,act),(CU.portraysAs,role_uri),(CU.derivedBy,rule),
                                     (CU.derivedFromClaim,cid),(CU.hasReviewStatus,CU.Approved),
                                     (CU.interpretationMethod,CU.CuratedDemoMethod if curated else CU.LLMMethod)]:
                        approved.add((dep,pred,obj))
                    summaries['approved_roles']+=1
                else:
                    proposal=CU[f'hybrid_proposal_{slug(pid)}_{ci}_{ri}']
                    for pred,obj in [(RDF.type,CU.AIProposal),(CU.proposalForClaim,cid),(CU.proposedRole,role_uri),
                                     (CU.proposalEvidence,rs),(CU.proposalExplanation,Literal(role['rationale'])),
                                     (CU.hasReviewStatus,CU.Pending),(CU.interpretationMethod,CU.LLMMethod)]:
                        proposed.add((proposal,pred,obj))
                    summaries['pending_proposals']+=1
                wc['roles'].append({**role,'reviewed':approved_flag})
            w['claims'].append(wc)
        web.append(w)
        summaries['passages']+=1
    combined=Graph()
    combined+=Graph().parse(ROOT/'ontology'/'cyrus_unspoken_hybrid.ttl',format='turtle')
    combined+=exg;combined+=approved;combined+=proposed
    problems=graph_integrity(combined,CU)
    if problems:
        raise ValueError('RDF integrity failure:\n'+'\n'.join(problems))
    return exg,approved,proposed,{'entries':web,'stats':dict(summaries),'combined':combined}
