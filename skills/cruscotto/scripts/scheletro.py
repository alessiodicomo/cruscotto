#!/usr/bin/env python3
"""Cruscotto · scheletro: da una descrizione dei dati (JSON) a un prototipo navigabile di gestionale.

Uso:
    python3 scheletro.py esempi/magazzino.json > magazzino.html
    python3 scheletro.py esempi/ordini.json --scuro > ordini.html

Il prototipo è un solo file HTML senza dipendenze: numeri chiave, ricerca (tasto /), filtri, ordinamento,
etichette di stato coerenti con dati/stati.csv, pannello di dettaglio (Esc per chiudere), esportazione CSV
per Excel italiano (separatore ; e BOM). Formati italiani con Intl. Serve a far vedere al cliente come
lavorerà, prima di scrivere il gestionale vero.

Specifica JSON:
{
  "titolo": "Magazzino", "sottotitolo": "...", "entita": "articolo",
  "campi": [{"nome": "codice", "etichetta": "Codice", "tipo": "testo|intero|decimale|euro|data|scelta|stato",
             "identita": true, "filtro": true, "flusso": "Ordine cliente", "nascosto_in_tabella": false}],
  "evidenza": {"campo": "giacenza", "minore_o_uguale": "scorta_min", "etichetta": "Sotto scorta"},
     oppure {"campo": "consegna", "prima_di_oggi": true, "solo_se": {"campo": "stato", "in": [...]}, "etichetta": "In ritardo"},
  "oggi": "2026-12-08" (facoltativo: data di riferimento fissa per le demo),
  "kpi": [{"etichetta": "...", "tipo": "conta|conta_evidenza|somma|somma_prodotto", "campi": ["a", "b"],
           "formato": "intero|euro", "filtro": {"campo": "stato", "in": ["Confermato"]}}],
  "righe": [{...}]
}
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import sys
from pathlib import Path

DATI = Path(__file__).resolve().parent.parent / "dati"
TIPI = {"testo", "intero", "decimale", "euro", "data", "scelta", "stato"}


def toni_stati() -> dict[str, dict[str, str]]:
    toni: dict[str, dict[str, str]] = {}
    with open(DATI / "stati.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            toni.setdefault(r["flusso"], {})[r["stato"]] = r["tono"]
    return toni


def valida(spec: dict) -> list[str]:
    errori = []
    for chiave in ("titolo", "entita", "campi", "righe"):
        if chiave not in spec:
            errori.append(f"manca «{chiave}»")
    nomi = {c.get("nome") for c in spec.get("campi", [])}
    for c in spec.get("campi", []):
        if c.get("tipo", "testo") not in TIPI:
            errori.append(f"campo {c.get('nome')}: tipo «{c.get('tipo')}» non previsto ({', '.join(sorted(TIPI))})")
        if c.get("tipo") == "stato" and c.get("flusso") not in toni_stati():
            errori.append(f"campo {c.get('nome')}: flusso «{c.get('flusso')}» non presente in dati/stati.csv")
    if not any(c.get("identita") for c in spec.get("campi", [])):
        errori.append("serve un campo con \"identita\": true (il nome o codice che identifica la riga)")
    ev = spec.get("evidenza")
    if ev:
        servono = {ev.get("campo")} | (set() if ev.get("prima_di_oggi") else {ev.get("minore_o_uguale")})
        if not servono <= nomi:
            errori.append("evidenza: campi inesistenti")
    for i, r in enumerate(spec.get("righe", [])[:5]):
        mancanti = nomi - set(r)
        if mancanti:
            errori.append(f"riga {i + 1}: mancano {', '.join(sorted(mancanti))}")
    return errori


PAGINA = r"""<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITOLO__ · prototipo</title>
<style>
:root{--sfondo:#F6F7F8;--superficie:#FFFFFF;--superficie-2:#EEF0F2;--bordo:#1A1F2414;--bordo-forte:#1A1F2429;--testo:#1A1F24;--testo-2:#545D66;--accento:#1D5FA8;--su-accento:#FFFFFF;
--neutro:#EEF0F2;--neutro-t:#3F4850;--informazione:#E6EFFA;--informazione-t:#1D4F8A;--successo:#E5F3EA;--successo-t:#1F6B3A;--attenzione:#FBF0DC;--attenzione-t:#8A5A0B;--errore:#FBE7E5;--errore-t:#A12A1D}
.scuro{--sfondo:#121416;--superficie:#1A1D20;--superficie-2:#23272B;--bordo:#FFFFFF14;--bordo-forte:#FFFFFF24;--testo:#E8EAEC;--testo-2:#9AA3AB;--accento:#7DB3F0;--su-accento:#0E1A27;
--neutro:#2A2F34;--neutro-t:#C4CBD1;--informazione:#1B2C40;--informazione-t:#9CC4F2;--successo:#183223;--successo-t:#8FD3A6;--attenzione:#3A2C12;--attenzione-t:#EBC17A;--errore:#3D1D19;--errore-t:#F1A197}
*{box-sizing:border-box}body{margin:0;background:var(--sfondo);color:var(--testo);font:400 14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
button,input,select{font:inherit;color:inherit}
:focus-visible{outline:2px solid var(--accento);outline-offset:2px}
header{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;padding:24px 32px 16px}
h1{font-size:22px;font-weight:600;margin:0;letter-spacing:-.01em}.sotto{color:var(--testo-2);margin:4px 0 0}
.btn{height:36px;padding:0 14px;border-radius:6px;border:1px solid var(--bordo-forte);background:var(--superficie);cursor:pointer;font-weight:500}
.btn.primario{background:var(--accento);color:var(--su-accento);border-color:transparent}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;padding:0 32px 16px}
.kpi button{all:unset;cursor:pointer;background:var(--superficie);border:1px solid var(--bordo);border-radius:8px;padding:14px 16px;display:block}
.kpi button:focus-visible{outline:2px solid var(--accento)}
.kpi .e{color:var(--testo-2);font-size:13px}.kpi .v{font-size:24px;font-weight:500;margin-top:4px;font-variant-numeric:tabular-nums}
.barra{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:0 32px 12px}
.barra input[type=search]{height:36px;width:280px;max-width:100%;padding:0 12px;border-radius:6px;border:1px solid var(--bordo-forte);background:var(--superficie)}
.barra select{height:36px;padding:0 8px;border-radius:6px;border:1px solid var(--bordo-forte);background:var(--superficie)}
.conta{color:var(--testo-2);margin-left:auto;font-variant-numeric:tabular-nums}
.attivo{display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 6px 0 10px;border-radius:999px;background:var(--superficie-2);font-size:13px}
.attivo button{all:unset;cursor:pointer;width:20px;height:20px;display:grid;place-items:center;border-radius:999px}
.contenitore{margin:0 32px 32px;background:var(--superficie);border:1px solid var(--bordo);border-radius:8px;overflow:auto;max-height:calc(100vh - 260px)}
table{border-collapse:collapse;width:100%}th,td{padding:0 12px;height:40px;text-align:left;border-bottom:1px solid var(--bordo);white-space:nowrap}
th{position:sticky;top:0;background:var(--superficie);font-weight:500;color:var(--testo-2);font-size:13px;z-index:1}
th button{all:unset;cursor:pointer;display:inline-flex;gap:4px;align-items:center}th button:focus-visible{outline:2px solid var(--accento)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
tbody tr{cursor:pointer}tbody tr:hover{background:var(--superficie-2)}tbody tr[aria-selected=true]{background:var(--informazione)}
td a{color:var(--testo);font-weight:500;text-decoration:none}
.st{display:inline-block;padding:2px 8px;border-radius:999px;font-size:12px;font-weight:500}
.ev{color:var(--errore-t);font-weight:600}
.vuoto{padding:48px;text-align:center;color:var(--testo-2)}
aside{position:fixed;top:0;right:0;height:100%;width:min(480px,100%);background:var(--superficie);border-left:1px solid var(--bordo-forte);box-shadow:0 8px 32px #0000001f;transform:translateX(100%);transition:transform .2s cubic-bezier(.2,.8,.2,1);display:flex;flex-direction:column;z-index:5}
aside.aperto{transform:none}
aside header{padding:20px 24px;border-bottom:1px solid var(--bordo);align-items:center}
aside dl{margin:0;padding:16px 24px;overflow:auto;display:grid;grid-template-columns:140px 1fr;gap:12px 16px}
aside dt{color:var(--testo-2)}aside dd{margin:0;font-variant-numeric:tabular-nums}
aside footer{margin-top:auto;padding:16px 24px;border-top:1px solid var(--bordo);display:flex;gap:8px;justify-content:flex-end}
.nota{color:var(--testo-2);font-size:12px;padding:0 32px 24px}
@media (max-width:720px){header,.barra,.kpi{padding-left:16px;padding-right:16px}.contenitore{margin:0 16px 24px}}
@media (prefers-reduced-motion:reduce){aside{transition:none}}
</style></head>
<body class="__TEMA__">
<header><div><h1>__TITOLO__</h1><p class="sotto">__SOTTOTITOLO__</p></div>
<div style="display:flex;gap:8px"><button class="btn" id="esporta" type="button">Esporta CSV</button><button class="btn primario" type="button" id="nuovo">Nuovo __ENTITA__</button></div></header>
<section class="kpi" id="kpi" aria-label="Numeri chiave"></section>
<div class="barra" role="search"><input type="search" id="cerca" placeholder="Cerca" aria-label="Cerca (tasto /)"><span id="filtri"></span><span id="attivi"></span><span class="conta" id="conta" aria-live="polite"></span></div>
<div class="contenitore"><table><thead><tr id="intestazione"></tr></thead><tbody id="corpo"></tbody></table><div class="vuoto" id="vuoto" hidden></div></div>
<p class="nota">Prototipo con dati di esempio · tasti: / cerca · J/K scorri · Invio apre · Esc chiude</p>
<aside id="pannello" aria-label="Dettaglio" aria-hidden="true"><header><h2 id="ptitolo" style="font-size:18px;margin:0;font-weight:600"></h2><button class="btn" id="chiudi" type="button">Chiudi</button></header><dl id="pdati"></dl><footer><button class="btn" type="button">Modifica</button><button class="btn primario" type="button" id="pazione"></button></footer></aside>
<script>
const SPEC = __SPEC__;
const TONI = __TONI__;
const euro = new Intl.NumberFormat('it-IT',{style:'currency',currency:'EUR',useGrouping:'always'});
const intero = new Intl.NumberFormat('it-IT',{useGrouping:'always'});
const OGGI = SPEC.oggi ? new Date(SPEC.oggi) : new Date();
const dec = new Intl.NumberFormat('it-IT',{maximumFractionDigits:2});
const data = new Intl.DateTimeFormat('it-IT',{day:'numeric',month:'short',year:'numeric'});
const campi = SPEC.campi, idc = campi.find(c=>c.identita);
const numerico = t => ['intero','decimale','euro'].includes(t);
let stato = {q:'', filtri:{}, ord:null, verso:1, sel:-1, evid:false};

function fmt(c, v){ if(v===null||v===undefined||v==='') return '—';
  if(c.tipo==='euro') return euro.format(v); if(c.tipo==='intero') return intero.format(v);
  if(c.tipo==='decimale') return dec.format(v); if(c.tipo==='data') return data.format(new Date(v)); return String(v); }
function cella(c, r, semplice){ const v=r[c.nome];
  if(c.tipo==='stato'){ const t=(TONI[c.flusso]||{})[v]||'neutro'; return `<span class="st" style="background:var(--${t});color:var(--${t}-t)">${esc(v)}</span>`; }
  const ev=SPEC.evidenza; const testo=esc(fmt(c,v));
  if(ev && c.nome===ev.campo && evidenziata(r)) return `<span class="ev" title="${esc(ev.etichetta)}">${testo}</span>`;
  return c.identita&&!semplice?`<a href="#${encodeURIComponent(r[idc.nome])}">${testo}</a>`:testo; }
function esc(s){return String(s).replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]))}
function evidenziata(r){const ev=SPEC.evidenza; if(!ev) return false;
  if(ev.solo_se && !passa(r, ev.solo_se)) return false;
  if(ev.prima_di_oggi) return new Date(r[ev.campo]) < OGGI;
  return r[ev.campo] <= r[ev.minore_o_uguale];}
function passa(r, f){ return !f || (f.in||[]).includes(r[f.campo]); }

function righe(){ const q=stato.q.toLowerCase();
  let out=SPEC.righe.filter(r=>(!q||campi.some(c=>String(r[c.nome]??'').toLowerCase().includes(q)))
    && Object.entries(stato.filtri).every(([k,v])=>!v||r[k]===v) && (!stato.evid||evidenziata(r)));
  if(stato.ord){ const c=campi.find(x=>x.nome===stato.ord);
    out=[...out].sort((a,b)=>{const x=a[c.nome],y=b[c.nome]; return (numerico(c.tipo)?x-y:String(x).localeCompare(String(y),'it'))*stato.verso;}); }
  return out; }

function kpi(){ const el=document.getElementById('kpi'); el.innerHTML='';
  (SPEC.kpi||[]).forEach(k=>{ const rs=SPEC.righe.filter(r=>passa(r,k.filtro)); let v;
    if(k.tipo==='conta') v=rs.length; else if(k.tipo==='conta_evidenza') v=rs.filter(evidenziata).length;
    else if(k.tipo==='somma') v=rs.reduce((s,r)=>s+(+r[k.campi[0]]||0),0);
    else if(k.tipo==='somma_prodotto') v=rs.reduce((s,r)=>s+(+r[k.campi[0]]||0)*(+r[k.campi[1]]||0),0);
    const b=document.createElement('button'); b.type='button';
    b.innerHTML=`<div class="e">${esc(k.etichetta)}</div><div class="v">${k.formato==='euro'?euro.format(v):intero.format(v)}</div>`;
    b.onclick=()=>{ if(k.tipo==='conta_evidenza'){stato.evid=!stato.evid;} else if(k.filtro){stato.filtri[k.filtro.campo]=k.filtro.in.length===1?k.filtro.in[0]:'';} disegna(); };
    el.appendChild(b); }); }

function filtri(){ const el=document.getElementById('filtri'); el.innerHTML='';
  campi.filter(c=>c.filtro).forEach(c=>{ const vals=[...new Set(SPEC.righe.map(r=>r[c.nome]))].sort((a,b)=>String(a).localeCompare(String(b),'it'));
    const s=document.createElement('select'); s.setAttribute('aria-label',c.etichetta);
    s.innerHTML=`<option value="">${esc(c.etichetta)}: tutti</option>`+vals.map(v=>`<option>${esc(v)}</option>`).join('');
    s.value=stato.filtri[c.nome]||''; s.onchange=()=>{stato.filtri[c.nome]=s.value; disegna();}; el.appendChild(s); }); }

function attivi(){ const el=document.getElementById('attivi'); el.innerHTML='';
  const voci=Object.entries(stato.filtri).filter(([,v])=>v).map(([k,v])=>[campi.find(c=>c.nome===k).etichetta+': '+v,()=>{stato.filtri[k]='';}]);
  if(stato.evid) voci.push([SPEC.evidenza.etichetta,()=>{stato.evid=false;}]);
  voci.forEach(([t,f])=>{const s=document.createElement('span'); s.className='attivo'; s.innerHTML=`${esc(t)}<button type="button" aria-label="Togli filtro ${esc(t)}">×</button>`; s.querySelector('button').onclick=()=>{f();disegna();}; el.appendChild(s);}); }

function disegna(){ filtri(); attivi();
  const vis=campi.filter(c=>!c.nascosto_in_tabella);
  document.getElementById('intestazione').innerHTML=vis.map(c=>`<th class="${numerico(c.tipo)?'n':''}" aria-sort="${stato.ord===c.nome?(stato.verso>0?'ascending':'descending'):'none'}"><button type="button" data-c="${c.nome}">${esc(c.etichetta)}${stato.ord===c.nome?(stato.verso>0?' ↑':' ↓'):''}</button></th>`).join('');
  document.querySelectorAll('th button').forEach(b=>b.onclick=()=>{const n=b.dataset.c; stato.verso=stato.ord===n?-stato.verso:1; stato.ord=n; disegna();});
  const rs=righe(); window._rs=rs;
  document.getElementById('corpo').innerHTML=rs.map((r,i)=>`<tr data-i="${i}" aria-selected="${i===stato.sel}">${vis.map(c=>`<td class="${numerico(c.tipo)?'n':''}">${cella(c,r)}</td>`).join('')}</tr>`).join('');
  document.querySelectorAll('tbody tr').forEach(tr=>tr.onclick=e=>{e.preventDefault(); apri(+tr.dataset.i);});
  const n=rs.length, tot=SPEC.righe.length;
  document.getElementById('conta').textContent = n===tot ? `${intero.format(tot)} ${tot===1?SPEC.entita:SPEC.entita_plurale||SPEC.entita}` : `${intero.format(n)} di ${intero.format(tot)}`;
  const v=document.getElementById('vuoto'); v.hidden=n>0; v.textContent = n? '' : `Nessun ${SPEC.entita} con questi criteri. Togli un filtro o cambia la ricerca.`; }

function apri(i){ const r=window._rs[i]; if(!r) return; stato.sel=i;
  document.querySelectorAll('tbody tr').forEach(tr=>tr.setAttribute('aria-selected', +tr.dataset.i===i));
  document.getElementById('ptitolo').textContent=fmt(idc,r[idc.nome]);
  document.getElementById('pdati').innerHTML=campi.map(c=>`<dt>${esc(c.etichetta)}</dt><dd>${cella(c,r,true)}</dd>`).join('');
  document.getElementById('pazione').textContent=SPEC.azione_dettaglio||'Apri';
  const p=document.getElementById('pannello'); p.classList.add('aperto'); p.setAttribute('aria-hidden','false'); document.getElementById('chiudi').focus(); }
function chiudi(){ const p=document.getElementById('pannello'); p.classList.remove('aperto'); p.setAttribute('aria-hidden','true'); }

function esporta(){ const rs=righe(); const q=v=>{const s=String(v??''); return /[;"\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;};
  const num=(c,v)=>numerico(c.tipo)&&v!==''&&v!=null?String(v).replace('.',','):v;
  const testo='﻿'+[campi.map(c=>q(c.etichetta)).join(';'),...rs.map(r=>campi.map(c=>q(num(c,r[c.nome]))).join(';'))].join('\r\n');
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([testo],{type:'text/csv;charset=utf-8'}));
  a.download=`${SPEC.titolo.toLowerCase().replace(/\s+/g,'-')}-${new Date().toISOString().slice(0,10)}.csv`; a.click(); }

document.getElementById('cerca').oninput=e=>{stato.q=e.target.value; stato.sel=-1; disegna();};
document.getElementById('chiudi').onclick=chiudi; document.getElementById('esporta').onclick=esporta;
document.addEventListener('keydown',e=>{ const inCampo=['INPUT','SELECT','TEXTAREA'].includes(document.activeElement.tagName);
  if(e.key==='Escape'){chiudi(); if(inCampo) document.activeElement.blur(); return;}
  if(inCampo) return;
  if(e.key==='/'){e.preventDefault(); document.getElementById('cerca').focus();}
  else if(e.key==='j'||e.key==='k'){ const n=window._rs.length; if(!n) return; stato.sel=Math.max(0,Math.min(n-1,stato.sel+(e.key==='j'?1:-1)));
    document.querySelectorAll('tbody tr').forEach(tr=>tr.setAttribute('aria-selected', +tr.dataset.i===stato.sel));
    document.querySelector(`tbody tr[data-i="${stato.sel}"]`)?.scrollIntoView({block:'nearest'}); }
  else if(e.key==='Enter' && stato.sel>=0) apri(stato.sel); });
kpi(); disegna();
// collegamento diretto: #<identità> apre il dettaglio
function daHash(){ const id=decodeURIComponent(location.hash.slice(1)); if(!id) return; const i=window._rs.findIndex(r=>String(r[idc.nome])===id); if(i>=0) apri(i); }
window.addEventListener('hashchange',daHash); daHash();
</script></body></html>"""


def genera(spec: dict, scuro: bool = False) -> str:
    toni = toni_stati()
    usati = {c["flusso"]: toni[c["flusso"]] for c in spec["campi"] if c.get("tipo") == "stato"}
    sostituzioni = {
        "__TITOLO__": html.escape(spec["titolo"]),
        "__SOTTOTITOLO__": html.escape(spec.get("sottotitolo", "")),
        "__ENTITA__": html.escape(spec["entita"]),
        "__TEMA__": "scuro" if scuro else "",
        "__SPEC__": json.dumps(spec, ensure_ascii=False).replace("</", "<\\/"),
        "__TONI__": json.dumps(usati, ensure_ascii=False),
    }
    pagina = PAGINA
    for k, v in sostituzioni.items():
        pagina = pagina.replace(k, v)
    return pagina


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", help="file JSON con titolo, campi e righe")
    ap.add_argument("--scuro", action="store_true", help="tema scuro")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    errori = valida(spec)
    if errori:
        print("Specifica non valida:\n- " + "\n- ".join(errori), file=sys.stderr)
        return 2
    sys.stdout.write(genera(spec, a.scuro))
    return 0


if __name__ == "__main__":
    sys.exit(main())
