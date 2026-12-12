"""Optional, provider-independent JSON extraction using either Ollama or Chat Completions.

No remote AI call is made in demo mode. This module requires a user-supplied model
and available service when explicitly called in `analyze` mode.
"""
from __future__ import annotations
import json
import os
import urllib.error
import urllib.request

SYSTEM_PROMPT = """You are a careful historical narrative analyst, NOT a historian verifying facts.
Extract narrated actions and candidate interpretive roles from the given short text.
Return ONLY a JSON object of this exact structure:
{"claims": [{"actor":"entity mentioned in text", "action":"short verb phrase", "action_type":"short category string", "polarity":"positive|negative", "epistemic_status":"asserted|reported|uncertain|disputed", "evidence":"EXACT contiguous substring of original input", "roles":[{"label":"PascalCase role name", "evidence":"EXACT contiguous substring of original input", "rationale":"one-sentence interpretation"}]}]}
Rules:
- Include every distinguishable action or attributed characterization. Multiple actors/actions are allowed; claims may be empty.
- actor must refer to the correct grammatical actor, not automatically Cyrus.
- Evidence strings must appear verbatim in the passage; do not add external background facts.
- Preserve negation. If the action is negated, polarity=negative and roles MUST be [].
- Preserve modality, hearsay and contradiction (uncertain/reported/disputed); do not upgrade these to factual assertions.
- Proposed roles must be interpreted as a source-specific portrayal, NEVER an objective historical fact.
- Roles can be new rather than only Restorer, Conqueror, IdealRuler. No role is required for every claim.
- Output bare valid JSON only. No markdown, no explanations outside JSON.
"""

class ModelError(RuntimeError):
    pass


def _post_json(url: str, payload: dict, headers: dict) -> dict:
    request = urllib.request.Request(url,
        data=json.dumps(payload).encode('utf-8'),headers=headers,method='POST')
    try:
        with urllib.request.urlopen(request,timeout=100) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise ModelError(f'Model API HTTP {exc.code}: {exc.read(400).decode("utf-8", "replace")}') from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ModelError(f'Model API unreachable: {exc}') from exc


def extract_with_model(passage: dict, backend: str, model: str, base_url: str | None = None) -> dict:
    from .ontology_context import ontology_guide
    text = passage['text']
    if not model:
        raise ModelError('Select a model using --model (the tool does not choose an installed model)')
    messages=[{'role':'system','content':SYSTEM_PROMPT+'\n\n'+ontology_guide()}, {'role':'user','content':f"Excerpt ID: {passage['id']}\nTEXT: {text}"}]
    if backend == 'ollama':
        base=(base_url or 'http://127.0.0.1:11434').rstrip('/')
        raw=_post_json(base+'/api/chat',{'model':model,'messages':messages,'stream':False,'format':'json','options':{'temperature':0}}, {'Content-Type':'application/json'})
        content=raw.get('message',{}).get('content','')
    elif backend == 'openai':
        key=os.environ.get('OPENAI_API_KEY')
        if not key:raise ModelError('Set OPENAI_API_KEY in your environment; never put the key inside the project')
        base=(base_url or 'https://api.openai.com/v1').rstrip('/')
        raw=_post_json(base+'/chat/completions', {'model':model,'messages':messages,'temperature':0,'response_format':{'type':'json_object'}},
                       {'Content-Type':'application/json','Authorization':'Bearer '+key})
        content=raw['choices'][0]['message']['content']
    else:
        raise ModelError('Supported backends: ollama, openai')
    try:
        return json.loads(content)
    except (ValueError,TypeError) as exc:
        raise ModelError(f'Model returned non-JSON text: {str(content)[:300]}') from exc
