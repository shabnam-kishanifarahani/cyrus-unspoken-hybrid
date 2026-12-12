import copy
import json
import subprocess
import sys
from pathlib import Path
import pytest
from rdflib import Graph, RDF, RDFS, Literal

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from hybrid.graph import CU, make_graph,slug
from hybrid.validation import ExtractionError,validate_dataset,graph_integrity
from hybrid.shacl_core import check_shacl_core
from hybrid.ontology_context import ontology_guide
from run_hybrid import read_passages,read_annotations,evaluate

@pytest.fixture(scope='module')
def samples():
    p=read_passages(ROOT/'data'/'hybrid_demo_passages.jsonl')
    a=read_annotations(ROOT/'data'/'hybrid_demo_curated.json')
    return p,a

@pytest.fixture(scope='module')
def built(samples):
    return make_graph(*samples,curated=True)

def test_ontology_parses_and_not_just_hardcoded_prompts():
    g=Graph().parse(ROOT/'ontology'/'cyrus_unspoken_hybrid.ttl',format='turtle')
    assert (CU.AIProposal,RDF.type,None) in g
    assert 'Depiction' in ontology_guide()
    assert 'Conqueror' in ontology_guide()

def test_data_and_two_graphs(built):
    x,a,p,info=built
    assert len(info['entries'])==12
    assert info['stats']=={'passages':12,'claims':18,'approved_roles':10,'pending_proposals':5}
    assert len(set(info['combined'].subjects(RDF.type,CU.Depiction)))==10
    assert len(set(info['combined'].subjects(RDF.type,CU.AIProposal)))==5
    assert not set(info['combined'].subjects(RDF.type,CU.Depiction)) & set(info['combined'].subjects(RDF.type,CU.AIProposal))

def test_multiple_actions_and_non_cyrus_actor(built):
    _,_,_,info=built
    rows={x['id']:x for x in info['entries']}
    assert len(rows['D01']['claims'])==2
    assert [c['actor'] for c in rows['D04']['claims']]==['Cyrus','Araspes']
    assert rows['D08']['claims'][0]['actor']=='The army'
    assert rows['D08']['claims'][1]['actor']=='Cyrus'

def test_negation_and_hedging_do_not_become_approved(built):
    _,_,_,info=built
    rows={x['id']:x for x in info['entries']}
    assert rows['D02']['claims'][0]['polarity']=='negative'
    assert not rows['D02']['claims'][0]['roles']
    assert rows['D03']['claims'][0]['epistemic_status']=='uncertain'
    assert rows['D03']['claims'][0]['roles'][0]['reviewed'] is False
    assert rows['D09']['claims'][1]['roles'][0]['reviewed'] is False

def test_new_role_vocabulary(built):
    _,_,_,info=built
    rows={x['id']:x for x in info['entries']}
    assert rows['D05']['claims'][0]['roles'][0]['label']=='DynasticLegitimizer'
    assert rows['D11']['claims'][0]['roles'][0]['label']=='Lawgiver'

def test_proposals_remain_pending_without_review(samples):
    _,_,_,info=make_graph(*samples,curated=False)
    assert info['stats'].get('approved_roles',0)==0
    assert info['stats'].get('pending_proposals',0)==15

def test_can_approve_an_asserted_positive_proposal(samples):
    _,_,_,info=make_graph(*samples,reviews={'D01':[[0,0]]},curated=False)
    assert info['stats']['approved_roles']==1
    assert info['stats']['pending_proposals']==14

def test_exact_substring_guard(samples):
    p,a=copy.deepcopy(samples)
    a['D01']['claims'][0]['evidence']='the passage that never existed'
    with pytest.raises(ExtractionError,match='exact substring'):
        validate_dataset(p,a)

def test_actor_must_be_grounded(samples):
    p,a=copy.deepcopy(samples)
    a['D01']['claims'][0]['actor']='Made Up Person'
    with pytest.raises(ExtractionError,match='actor not grounded'):
        validate_dataset(p,a)

def test_no_role_on_negative_claim(samples):
    p,a=copy.deepcopy(samples)
    a['D02']['claims'][0]['roles'].append({'label':'Restorer','evidence':'rebuild the sanctuary','rationale':'Incorrect'})
    with pytest.raises(ExtractionError,match='negated'):
        validate_dataset(p,a)

def test_shacl_subset_passes_and_catches_missing_property(built):
    _,_,_,info=built
    g=info['combined']
    shapes=Graph().parse(ROOT/'shapes'/'hybrid_shapes.ttl',format='turtle')
    assert check_shacl_core(g,shapes)==[]
    dep=next(g.subjects(RDF.type,CU.Depiction))
    bad=Graph()+g
    edge=next(bad.objects(dep,CU.hasEvidence))
    bad.remove((dep,CU.hasEvidence,edge))
    failures=check_shacl_core(bad,shapes)
    assert any('min' in p for p in failures)

def test_sparql_queries_execute_with_expected_counts(built):
    g=built[3]['combined']
    expectations=[8,5,7,10,2,1]
    for path,n in zip(sorted((ROOT/'queries_hybrid').glob('*.sparql')),expectations):
        assert len(list(g.query(path.read_text())))==n, path.name

def test_output_html_is_standalone_and_escapes_untrusted_text(tmp_path):
    from hybrid.browser import save_browser
    p=tmp_path/'index.html'
    save_browser(p,[{'text':'</script><script>alert(1)</script>','claims':[]}],{'passages':1},'user')
    raw=p.read_text()
    assert '</script><script>alert(1)' not in raw
    assert '\\u003c/script' in raw
    assert 'document.createElement' in raw

def test_evaluation_requires_independent_gold(built):
    graph=built[3]['combined']
    with pytest.raises(ValueError,match='not real annotation'):
        evaluate(graph,ROOT/'data'/'independent_gold_TEMPLATE.json')

def test_historical_input_preserves_original_corpus():
    p=read_passages(ROOT/'data'/'historical_14_input.jsonl')
    assert len(p)==14
    assert p[0]['id']=='E01'
    assert p[-1]['id']=='E14'


def test_ollama_request_uses_ontology_and_json_without_network(monkeypatch):
    from hybrid.llm import extract_with_model
    from hybrid import llm
    requests=[]
    def fake_post(url,payload,headers):
        requests.append((url,payload,headers))
        return {'message':{'content':'{"claims": []}'}}
    monkeypatch.setattr(llm,'_post_json',fake_post)
    result=extract_with_model({'id':'T1','text':'An empty historical description.'},'ollama','test-model')
    assert result=={'claims':[]}
    assert requests[0][0].endswith('/api/chat')
    assert 'Depiction' in requests[0][1]['messages'][0]['content']
    assert 'Restorer' in requests[0][1]['messages'][0]['content']
    assert requests[0][1]['stream'] is False


def test_openai_mode_requires_user_supplied_key(monkeypatch):
    from hybrid.llm import extract_with_model, ModelError
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    with pytest.raises(ModelError,match='OPENAI_API_KEY'):
        extract_with_model({'id':'T1','text':'A test passage.'},'openai','any-model')


def test_review_csv_export_load_roundtrip(tmp_path,samples):
    from run_hybrid import write_review_sheet,load_reviews
    p=tmp_path/'reviews.csv'
    write_review_sheet(*samples,p)
    import csv
    with p.open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    rows[0]['approve']='yes'
    with p.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    assert load_reviews(p)=={'D01':[[0,0]]}
