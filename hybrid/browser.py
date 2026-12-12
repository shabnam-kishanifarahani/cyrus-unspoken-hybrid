"""Create a standalone, escaped evidence explorer (no server needed)."""
from __future__ import annotations
import html
import json
from pathlib import Path

HTML='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cyrus Unspoken · Hybrid Evidence Explorer</title>
<style>
:root{color-scheme:dark;--bg:#0a0e16;--panel:#121a27;--line:#29364a;--text:#eef4ff;--muted:#a6b5c9;--gold:#e4b865;--blue:#97befe}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 86% 3%,#263750 0%,var(--bg) 46%);font:15px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--text)}
main{max-width:1140px;margin:auto;padding:30px 22px 70px}header{display:flex;justify-content:space-between;gap:16px;align-items:center;border-bottom:1px solid var(--line);padding-bottom:22px}
.eyebrow{font-size:11px;letter-spacing:.22em;color:var(--gold);text-transform:uppercase;font-weight:700}.tag{border:1px solid #706044;padding:5px 11px;border-radius:20px;color:#edd7a8;font-size:12px}
h1{font-size:clamp(30px,5vw,53px);letter-spacing:-.045em;margin:18px 0 5px}.lead{color:var(--muted);max-width:760px}
.stats{display:flex;gap:10px;flex-wrap:wrap;margin:26px 0}.stat{background:var(--panel);border:1px solid var(--line);border-radius:13px;padding:15px 18px;min-width:145px}.stat strong{display:block;font-size:25px;color:var(--gold)}.stat span{font-size:12px;color:var(--muted)}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:22px 0}.controls input,.controls select{border:1px solid #39485c;border-radius:9px;background:#141e2e;color:var(--text);padding:12px;font-size:14px;min-height:44px}.controls input{min-width:220px;flex:1}select{min-width:160px}.count{font-size:13px;color:var(--muted);margin-left:auto}
.items{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,350px),1fr));gap:16px}.entry{background:linear-gradient(140deg,#151f30,#111825);border:1px solid var(--line);border-radius:14px;padding:20px;box-shadow:0 10px 25px #0002}
.meta{display:flex;justify-content:space-between;gap:6px;font-size:11px;color:#a4b7ce;text-transform:uppercase;letter-spacing:.09em}.quote{font-size:17px;line-height:1.55;color:#f1eee3;margin:14px 0}.claim{border-top:1px solid var(--line);padding:12px 0 0;margin-top:12px}.claim p{margin:5px 0}.small{color:var(--muted);font-size:12px}.badge{border-radius:6px;padding:3px 7px;background:#24344a;font-size:11px;display:inline-block;margin:3px 5px 3px 0}.badge.approved{background:#1f513d;color:#b9efd3}.badge.pending{background:#4d3b20;color:#f5d5a0}.badge.negative{background:#5a3033;color:#ffd1d4}.trace{background:#101724;border-left:2px solid var(--gold);padding:8px 11px;margin:8px 0;font-size:12px}
details summary{cursor:pointer;color:var(--blue);font-weight:650}.hint{border-left:3px solid var(--gold);padding:10px 16px;background:#191d25;color:#d7cfbb;margin:18px 0;font-size:13px}
a{color:var(--blue)}footer{color:var(--muted);font-size:12px;padding:32px 0}.hidden{display:none!important}
</style></head><body><main><header><div><div class="eyebrow">University of Bologna · KRKE research extension</div><div style="font-weight:750;font-size:20px">CYRUS UNSPOKEN <span style="color:var(--gold)">/ HYBRID</span></div></div><span class="tag">Evidence first · Review required</span></header>
<h1>How is Cyrus portrayed?</h1><p class="lead">An evidence explorer for narrative claims, human-reviewed depictions, and unreviewed AI role proposals. Roles are interpretations of texts—not objective historical facts.</p>
<div class="hint" id="integrity"></div><section class="stats" id="stats"></section>
<div class="controls"><input id="search" placeholder="Search excerpt, role, actor, action..." aria-label="Search excerpts">
<select id="role" aria-label="Filter by role"><option value="">All roles</option></select>
<select id="status" aria-label="Filter by review status"><option value="">All interpretations</option><option value="approved">Reviewed roles</option><option value="pending">Pending proposals</option><option value="none">No role candidates</option></select>
<select id="modality" aria-label="Filter by claim modality"><option value="">All claim kinds</option><option value="negative">Negation</option><option value="uncertain">Uncertain</option><option value="reported">Reported</option><option value="disputed">Disputed</option></select><span class="count" id="count"></span></div>
<div class="items" id="items"></div><footer>Original KRKE material retained separately. This view uses generated, local JSON; it neither calls an AI model nor runs SPARQL in your browser. Open the Turtle graph with Protégé and use the bundled SPARQL runner for live queries.</footer>
</main><script type="application/json" id="payload">__DATA__</script><script>
const payload=JSON.parse(document.getElementById('payload').textContent), entries=payload.entries;
const $=id=>document.getElementById(id), make=(tag,cl,txt)=>{const n=document.createElement(tag);if(cl)n.className=cl;if(txt!==undefined)n.textContent=txt;return n};
$('integrity').textContent=payload.mode==='demo'?'CONSTRUCTED DEMONSTRATION DATA — Not additional historical evidence. Reviewed role labels are illustrative editorial examples, not independent evaluation.':'USER DATA — Unreviewed AI role proposals remain pending and are not asserted as approved depictions.';
const totals=payload.stats;for(const [key,label] of [['passages','Passages'],['claims','Narrative claims'],['approved_roles','Reviewed roles'],['pending_proposals','Pending proposals']]){const x=make('div','stat');x.append(make('strong','',String(totals[key]||0)),make('span','',label));$('stats').append(x)}
const roles=new Set();entries.forEach(e=>e.claims.forEach(c=>c.roles.forEach(r=>roles.add(r.label))));[...roles].sort().forEach(r=>{const o=make('option','',r);o.value=r;$('role').append(o)});
function render(){const filters={text:$('search').value.trim().toLowerCase(),role:$('role').value,status:$('status').value,mod:$('modality').value};$('items').replaceChildren();let shown=0;
for(const e of entries){const allRoles=e.claims.flatMap(c=>c.roles);const hasApproved=allRoles.some(r=>r.reviewed),hasPending=allRoles.some(r=>!r.reviewed);
const searchStr=[e.id,e.text,e.source,...e.claims.flatMap(c=>[c.actor,c.action,c.action_type,...c.roles.map(r=>r.label)])].join(' ').toLowerCase();
if(filters.text&&!searchStr.includes(filters.text))continue;
if(filters.role&&!allRoles.some(r=>r.label===filters.role))continue;
if(filters.status==='approved'&&!hasApproved)continue;if(filters.status==='pending'&&!hasPending)continue;if(filters.status==='none'&&allRoles.length)continue;
if(filters.mod&&!e.claims.some(c=>c.polarity===filters.mod||c.epistemic_status===filters.mod))continue;
shown++;const card=make('article','entry');const m=make('div','meta');m.append(make('span','',e.id),make('span','',e.locator));card.append(m,make('p','quote','“'+e.text+'”'));
const src=make('div','small',e.source);card.append(src);if(e.source_url){const a=make('a','', 'Source reference');a.href=e.source_url;a.target='_blank';a.rel='noopener noreferrer';card.append(a)}
if(!e.claims.length)card.append(make('div','badge','No narrated action identified'));
for(const c of e.claims){const box=make('section','claim');box.append(make('strong','',c.actor+' · '+c.action_type));box.append(make('p','small','Action: '+c.action+' | Polarity: '+c.polarity+' | Status: '+c.epistemic_status));const t=make('div','trace','Evidence: “'+c.evidence+'”');box.append(t);
if(!c.roles.length)box.append(make('span',c.polarity==='negative'?'badge negative':'badge','No positive role assigned'));
for(const r of c.roles){box.append(make('span',r.reviewed?'badge approved':'badge pending',(r.reviewed?'Reviewed: ':'Pending: ')+r.label));const det=make('details','');const sum=make('summary','', 'Evidence / reasoning for '+r.label);det.append(sum,make('p','small','“'+r.evidence+'” — '+r.rationale));box.append(det)}card.append(box)}
const context=make('details','');context.append(make('summary','','Narrator and event context'),make('p','small','Narrated: '+e.narrated_period+' · Narrator: '+e.narrator_period));card.append(context);$('items').append(card)}$('count').textContent=shown+' / '+entries.length+' excerpts';if(!shown)$('items').append(make('p','lead','No matches. Try clearing some filters.'))}
['search','role','status','modality'].forEach(i=>$(i).addEventListener(i==='search'?'input':'change',render));render();
</script></body></html>'''

def save_browser(path:Path,entries:list[dict],stats:dict,mode:str)->None:
    data=json.dumps({'entries':entries,'stats':stats,'mode':mode},ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(HTML.replace('__DATA__',data),encoding='utf-8')
