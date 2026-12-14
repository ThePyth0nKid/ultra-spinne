"""Statische Seite der Bauanleitung (Artefakt / offline) aus docs/bauanleitung erzeugen.

Aufruf: python werkzeug/bauanleitung/artefakt.py <ziel-ordner> [pfad/zu/model-viewer.min.js]
Ergebnis: <ziel>/index.html + anleitung.js (Daten) + bilder/ + 3d/ + vendor/. Dieselbe JSON wie Werkstatt und README.
"""
import json
import shutil
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parents[2]
BASIS = HIER / "docs/bauanleitung"
MV = Path.home() / "projects/igoultra-werkstatt/werkstatt/oberflaeche/vendor/model-viewer.min.js"

SEITE = r"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ultra-Spinne – Bauanleitung</title>
<style>
:root{--g:#14161a;--f:#1d2026;--l:#2a2e36;--t:#e9ebef;--m:#9aa1ad;--o:#ff5a0a;--gr:#3fbf7f;--ge:#e5b53a}
*{box-sizing:border-box}body{margin:0;background:var(--g);color:var(--t);font:15px/1.5 -apple-system,system-ui,sans-serif}
header{padding:20px 24px 8px;max-width:1180px;margin:auto}h1{margin:0;font-size:26px}h1 b{color:var(--o)}
.sub{color:var(--m);margin:4px 0 12px}
nav{position:sticky;top:0;z-index:5;background:var(--g);border-bottom:1px solid var(--l)}
nav div{max-width:1180px;margin:auto;display:flex;gap:6px;padding:8px 24px;overflow-x:auto}
nav button{background:var(--f);color:var(--t);border:1px solid var(--l);border-radius:8px;padding:6px 12px;cursor:pointer;white-space:nowrap}
nav button.an{border-color:var(--o);color:var(--o)}
main{max-width:1180px;margin:auto;padding:16px 24px 60px}
.chip{display:inline-block;font-size:12px;padding:1px 8px;border-radius:99px;border:1px solid var(--l);color:var(--m)}
.chip.jetzt,.chip.gedruckt,.chip.gekauft{border-color:var(--gr);color:var(--gr)}.chip.druckt,.chip.bereit{border-color:var(--ge);color:var(--ge)}
.chip.fehlt{border-color:#e05555;color:#e05555}
.kacheln{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}
.kachel{background:var(--f);border:1px solid var(--l);border-radius:10px;overflow:hidden}
.kachel img{width:100%;aspect-ratio:4/3;object-fit:cover;background:#0e1013;display:block}
.kachel div{padding:8px 10px}.kachel h4{margin:0 0 4px;font-size:14px}.klein{font-size:12px;color:var(--m)}
table{border-collapse:collapse;width:100%;margin:8px 0 20px}td,th{border-bottom:1px solid var(--l);padding:6px 8px;text-align:left;font-size:14px}
th{color:var(--m);font-weight:500}
.leiste{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:14px}
.leiste button{background:var(--f);border:1px solid var(--l);color:var(--t);border-radius:6px;padding:3px 8px;cursor:pointer;font-size:13px}
.leiste button.an{background:var(--o);border-color:var(--o);color:#111}
.schritt{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:20px}
@media(max-width:860px){.schritt{grid-template-columns:1fr}}
.buehne{background:#0e1013;border:1px solid var(--l);border-radius:10px;overflow:hidden;position:relative}
.buehne img,.buehne model-viewer{width:100%;aspect-ratio:16/9;display:block;background:#0e1013}
.knoepfe{display:flex;gap:6px;padding:8px;flex-wrap:wrap}
.knoepfe button{background:var(--f);border:1px solid var(--l);color:var(--t);border-radius:8px;padding:5px 10px;cursor:pointer}
.knoepfe button.an{border-color:var(--o);color:var(--o)}.knoepfe button:disabled{opacity:.4}
.nah{display:flex;gap:8px;margin-top:8px}.nah img{width:48%;border-radius:8px;border:1px solid var(--l)}
.block{background:var(--f);border:1px solid var(--l);border-radius:10px;padding:10px 14px;margin-bottom:10px}
.block h3{margin:0 0 6px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--m)}
.block ul,.block ol{margin:0;padding-left:20px}.falle{border-color:#7a4a1d}.falle h3{color:var(--o)}
.titel{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-bottom:10px}.titel h2{margin:0}
.blaettern{display:flex;justify-content:space-between;margin-top:14px}
.blaettern button{background:var(--f);border:1px solid var(--l);color:var(--t);border-radius:8px;padding:6px 14px;cursor:pointer}
.ab{margin:18px 0 6px;color:var(--o);font-weight:600}
a{color:var(--o)}
</style>
<script type="module" src="vendor/model-viewer.min.js"></script>
<script src="anleitung.js"></script></head>
<body><header><h1><b>Ultra-Spinne</b> · Bauanleitung</h1><div class="sub" id="sub"></div></header>
<nav><div id="nav"></div></nav><main id="haupt"></main>
<script>
const A=window.ANLEITUNG,S=window.SCHRAUBEN||[],M=window.MEDIEN;
const el=(t,a={},...k)=>{const e=document.createElement(t);for(const[x,y]of Object.entries(a)){if(x==='text')e.textContent=y;else if(x.startsWith('on'))e.addEventListener(x.slice(2),y);else e.setAttribute(x,y)}for(const c of k)if(c!=null)e.append(c);return e};
const teil=Object.fromEntries(A.teile.map(t=>[t.id,t])),klein=Object.fromEntries(A.kleinteile.map(t=>[t.id,t])),werk=Object.fromEntries(A.werkzeug.map(t=>[t.id,t]));
const alle=A.abschnitte.flatMap(a=>a.schritte.map(s=>({...s,ab:a})));
const stat=x=>x.wartet_auf?(x.status==='wartet'?'wartet auf ':(A.status_legende[x.status]||x.status)+' – wartet auf ')+x.wartet_auf:(A.status_legende[x.status]||x.status);
const chip=x=>el('span',{class:'chip '+x.status,text:stat(x)});
function glob(s,m){return new RegExp('^'+m.replace(/[.+^${}()|[\]\\]/g,'\\$&').replace(/\*/g,'.*').replace(/\?/g,'.')+'$').test(s)}
function trifft(v,m){const[mu,r='']=m.split('>');const[ke,ohne]=r.split('!');if(!glob(v.mutter_in,mu))return false;
 if(ohne&&v.kette.some(k=>glob(k,ohne)))return false;if(!m.includes('>'))return true;return ke===''?v.kette.length===0:v.kette.some(k=>glob(k,ke))}
document.getElementById('sub').textContent=`Stand ${A.stand} · ${alle.length} Schritte · ${A.untertitel}`;
const reiter={'Überblick':ueberblick,'Teile':teile,'Schritte':()=>schritt(0)};
const nav=document.getElementById('nav'),haupt=document.getElementById('haupt');
for(const n of Object.keys(reiter))nav.append(el('button',{text:n,onclick:e=>{nav.querySelectorAll('button').forEach(b=>b.classList.remove('an'));e.target.classList.add('an');reiter[n]()}}));
nav.firstChild.classList.add('an');
function summen(){const s={};for(const x of alle)for(const[k,n]of x.kleinteile||[])s[k]=(s[k]||0)+n*(x.mal||1);return s}
function ueberblick(){haupt.replaceChildren();
 const jetzt=alle.filter(s=>s.status==='jetzt');
 haupt.append(el('h2',{text:'Was jetzt geht'}));
 const ul=el('ul');for(const s of jetzt)ul.append(el('li',{},el('a',{href:'#',text:`${s.id} ${s.titel}`,onclick:e=>{e.preventDefault();zeigeSchritt(s.id)}})));haupt.append(ul);
 haupt.append(el('h2',{text:'Ablauf'}));
 for(const a of A.abschnitte){haupt.append(el('div',{class:'ab',text:`${a.id} ${a.titel} – ${a.kurz}`}));
  const t=el('table');for(const s of a.schritte)t.append(el('tr',{},el('td',{},el('a',{href:'#',text:s.id,onclick:e=>{e.preventDefault();zeigeSchritt(s.id)}})),el('td',{text:s.titel+((s.mal||1)>1?` (${s.mal}×)`:'')}),el('td',{},chip(s))));haupt.append(t)}
 const fehlt=[...A.kleinteile,...A.teile].filter(x=>x.status==='fehlt');
 haupt.append(el('h2',{text:'Einkaufsliste'}));const u2=el('ul');for(const f of fehlt)u2.append(el('li',{text:f.name+(f.hinweis?' – '+f.hinweis:'')}));haupt.append(u2);
 haupt.append(el('p',{class:'klein',text:A.lizenz}))}
function teile(){haupt.replaceChildren(el('h2',{text:'Druckteile'}));
 const k=el('div',{class:'kacheln'});
 for(const t of A.teile.filter(t=>t.quelle!=='kauf'))k.append(el('div',{class:'kachel'},M.bilder.includes(t.bild)?el('img',{src:t.bild,alt:t.name,loading:'lazy'}):el('img',{alt:''}),
  el('div',{},el('h4',{text:t.name}),el('div',{class:'klein',text:`${t.gedruckt} von ${t.anzahl} gedruckt`}),chip(t),t.muttern?el('div',{class:'klein',text:'Muttern: '+t.muttern}):null,t.hinweis?el('div',{class:'klein',text:t.hinweis}):null)));
 haupt.append(k);
 const s=summen();const tb=el('table',{},el('tr',{},el('th',{text:'Kleinteil'}),el('th',{text:'Stück gesamt'}),el('th',{text:'Status'})));
 for(const x of A.kleinteile)tb.append(el('tr',{},el('td',{text:x.name+(x.hinweis?' – '+x.hinweis:'')}),el('td',{text:s[x.id]??'–'}),el('td',{},chip(x))));
 haupt.append(el('h2',{text:'Kleinteile (Summe über alle Schritte)'}),tb);
 const kt=el('table');for(const t of A.teile.filter(t=>t.quelle==='kauf'))kt.append(el('tr',{},el('td',{text:t.name}),el('td',{text:t.anzahl}),el('td',{},chip(t))));
 haupt.append(el('h2',{text:'Kaufteile'}),kt,el('h2',{text:'Werkzeug'}),el('ul',{},...A.werkzeug.map(w=>el('li',{text:w.name}))))}
let akt=0;
function zeigeSchritt(id){nav.querySelectorAll('button').forEach(b=>b.classList.toggle('an',b.textContent==='Schritte'));schritt(alle.findIndex(s=>s.id===id))}
function block(t,inhalt,kl=''){return el('div',{class:'block '+kl},el('h3',{text:t}),inhalt)}
function schritt(i){akt=Math.max(0,Math.min(alle.length-1,i));const s=alle[akt];haupt.replaceChildren();
 const lst=el('div',{class:'leiste'});for(const[j,x]of alle.entries())lst.append(el('button',{class:j===akt?'an':'',text:x.id,title:x.titel,onclick:()=>schritt(j)}));haupt.append(lst);
 haupt.append(el('div',{class:'titel'},el('h2',{text:`${s.id} ${s.titel}`}),(s.mal||1)>1?el('span',{class:'chip',text:`${s.mal}× bauen`}):null,chip(s)));
 const bild=s.bild||`bilder/schritte/${s.id}.jpg`,glb=`3d/${s.id}.glb`,hatGlb=M.glb.includes(glb);
 const buehne=el('div',{class:'buehne'}),knoepfe=el('div',{class:'knoepfe'});
 const zeigeBild=()=>{buehne.replaceChildren(M.bilder.includes(bild)?el('img',{src:bild,alt:s.titel}):el('div',{class:'klein',style:'padding:60px;text-align:center',text:'noch kein Bild'}),knoepfe)};
 const zeige3d=()=>{const mv=el('model-viewer',{src:(window.GLB_URL||{})[glb]||glb,'camera-controls':'','shadow-intensity':'1',exposure:'1.1','interaction-prompt':'none'});buehne.replaceChildren(mv,knoepfe);return mv};
 let mv=null;
 const bB=el('button',{class:'an',text:'Bild',onclick:()=>{bB.classList.add('an');b3.classList.remove('an');mv=null;zeigeBild()}});
 const b3=el('button',{text:'3D drehen',onclick:()=>{b3.classList.add('an');bB.classList.remove('an');mv=zeige3d()}});
 const bA=el('button',{text:'▶ Zusammenbau',onclick:async()=>{if(!mv){b3.click()}await mv.updateComplete;await new Promise(r=>mv.loaded?r():mv.addEventListener('load',r,{once:true}));
  mv.animationName='Zusammenbau';await mv.updateComplete;mv.currentTime=0;mv.play({repetitions:1})}});
 if(!hatGlb){b3.disabled=true;bA.disabled=true}
 knoepfe.append(bB,b3,bA);zeigeBild();
 const links=el('div',{},buehne);
 const nah=M.nah.filter(n=>n.startsWith(`bilder/nah/${s.id}_`));if(nah.length)links.append(el('div',{class:'nah'},...nah.map(n=>el('img',{src:n,alt:'Nahaufnahme',loading:'lazy'}))));
 const rechts=el('div');
 const br=[...(s.teile||[]).filter(([k])=>teil[k]).map(([k,n])=>`${n} × ${teil[k].name}`),...(s.kleinteile||[]).filter(([k])=>klein[k]).map(([k,n])=>`${n} × ${klein[k].name}`)];
 if(br.length||s.werkzeug)rechts.append(block('Du brauchst'+((s.mal||1)>1?` (je Durchgang)`:''),el('ul',{},...br.map(b=>el('li',{text:b})),...(s.werkzeug||[]).filter(w=>werk[w]).map(w=>el('li',{class:'klein',text:'Werkzeug: '+werk[w].name})))));
 rechts.append(block('Was du tust',el('ol',{},...s.tun.map(t=>el('li',{text:t})))));
 rechts.append(block('Warum',el('div',{text:s.warum})));
 if(s.fallen?.length)rechts.append(block('Fallen',el('ul',{},...s.fallen.map(t=>el('li',{text:t}))),'falle'));
 if(s.pruefen?.length)rechts.append(block('Prüfen',el('ul',{},...s.pruefen.map(t=>el('li',{text:'☐ '+t})))));
 const sch=S.filter(v=>(s.schrauben||[]).some(m=>trifft(v,m)));
 if(sch.length)rechts.append(block('Schrauben (aus dem CAD berechnet)',el('ul',{},...sch.map(v=>el('li',{text:`${v.anzahl} × ${v.laenge_mm?'M3×'+v.laenge_mm:'M3×? am Bau prüfen'} ${v.kopf.split(' ')[0]} – Klemmlänge ${v.klemm_mm??'–'} mm`})))));
 haupt.append(el('div',{class:'schritt'},links,rechts));
 haupt.append(el('div',{class:'blaettern'},el('button',{text:'← zurück',onclick:()=>schritt(akt-1)}),el('span',{class:'klein',text:`${akt+1} / ${alle.length}`}),el('button',{text:'weiter →',onclick:()=>schritt(akt+1)})))}
document.addEventListener('keydown',e=>{if(!haupt.querySelector('.schritt')||e.target.closest('model-viewer,textarea,input'))return;if(e.key==='ArrowRight')schritt(akt+1);if(e.key==='ArrowLeft')schritt(akt-1)});
ueberblick();
</script></body></html>
"""


def main(ziel, mv=MV, glb_urls=None):
    ziel = Path(ziel)
    if ziel.exists():
        shutil.rmtree(ziel)
    (ziel / "vendor").mkdir(parents=True)
    shutil.copytree(BASIS / "bilder", ziel / "bilder")
    urls = json.loads(Path(glb_urls).read_text()) if glb_urls else None
    if urls is None:                                  # offline: GLBs neben der Seite; Artefakt: als Assets (URL-Karte)
        shutil.copytree(BASIS / "3d", ziel / "3d")
    shutil.copy(mv, ziel / "vendor/model-viewer.min.js")
    anl = json.loads((BASIS / "anleitung.json").read_text(encoding="utf-8"))
    schr = json.loads((BASIS / "schrauben.json").read_text(encoding="utf-8"))["verbindungen"]
    for v in schr:                                    # Einzellagen braucht die Seite nicht
        v.pop("einzeln", None)
    medien = {"bilder": sorted(str(p.relative_to(ziel)) for p in (ziel / "bilder").rglob("*.jpg")),
              "glb": sorted(urls) if urls else sorted(str(p.relative_to(ziel)) for p in (ziel / "3d").glob("*.glb"))}
    medien["nah"] = [b for b in medien["bilder"] if b.startswith("bilder/nah/")]
    daten = "window.ANLEITUNG=" + json.dumps(anl, ensure_ascii=False) + ";\nwindow.SCHRAUBEN=" + \
            json.dumps(schr, ensure_ascii=False) + ";\nwindow.MEDIEN=" + json.dumps(medien) + ";\nwindow.GLB_URL=" + json.dumps(urls or {}) + ";\n"
    (ziel / "anleitung.js").write_text(daten.replace("</", "<\\/"), encoding="utf-8")
    (ziel / "index.html").write_text(SEITE, encoding="utf-8")
    print("ARTEFAKT", ziel, sum(1 for _ in ziel.rglob("*") if _.is_file()), "Dateien")


if __name__ == "__main__":
    # python artefakt.py <ziel> [model-viewer.min.js|-] [glb_urls.json]
    main(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "-" else MV,
         sys.argv[3] if len(sys.argv) > 3 else None)
