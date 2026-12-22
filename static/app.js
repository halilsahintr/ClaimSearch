"use strict";
const $=id=>document.getElementById(id);
let packs={},languages=[],lang="tr",latest=null,metricRows=null,modelState=null;
const translated=new Map();
let saved={};
try{saved=JSON.parse(localStorage.getItem("claimsearch.saved.v1")||"{}")||{};lang=localStorage.getItem("claimsearch.lang.v2")||"tr"}catch{}
function t(key){return packs[lang]?.[key]??packs.en?.[key]??key;}
function elem(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
function languageName(code){return languages.find(x=>x.code===code)?.name||code;}
function providerName(key){return {openalex:"OpenAlex",semantic_scholar:"Semantic Scholar",pubmed:"PubMed"}[key]||key;}
function methodName(key){return key==="bm25"?"BM25":t(key);}
function locale(){return lang==="pcm"?"en-NG":lang==="arz"?"ar-EG":lang;}
function persist(){try{localStorage.setItem("claimsearch.saved.v1",JSON.stringify(saved))}catch{}$("saved-count").textContent=Object.keys(saved).length;}
async function api(path,options){const res=await fetch(path,options);const data=await res.json();if(!res.ok){const err=Error(typeof data.detail==="string"?data.detail:t("error"));err.status=res.status;throw err;}return data;}
function post(path,payload){return api(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});}
function options(select,withAuto=false){select.replaceChildren();if(withAuto){let o=elem("option",t("auto"));o.value="auto";select.append(o);}languages.forEach(l=>{const o=elem("option",l.name);o.value=l.code;select.append(o);});}
function setLanguage(code){if(!packs[code])return;lang=code;document.documentElement.lang=code==="arz"?"ar-EG":code;document.documentElement.dir=languages.find(l=>l.code===code)?.rtl?"rtl":"ltr";
 try{localStorage.setItem("claimsearch.lang.v2",lang)}catch{}
 document.querySelectorAll("[data-i18n]").forEach(e=>e.textContent=t(e.dataset.i18n));
 document.querySelectorAll("[data-placeholder]").forEach(e=>e.placeholder=t(e.dataset.placeholder));
 $("ui-language").value=lang;$("source-language").querySelector('option[value="auto"]').textContent=t("auto");
 document.title="ClaimSearch — "+t("title");
 if(modelState)$("model-status").textContent=t(modelState?"modelsReady":"modelsMissing"); if(modelState===false)$("model-status").textContent=t("modelsMissing"); if(latest)renderResults(latest);if(!$("saved-page").hidden)renderSaved();if(metricRows)renderMetrics();
}
function showStatus(text,error=false,busy=false){const e=$("status");e.hidden=!text;e.className="status"+(error?" error":"");e.replaceChildren();if(busy)e.append(elem("span",undefined,"spinner"));e.append(document.createTextNode(text||""));}
function setPage(page){document.querySelectorAll(".page").forEach(e=>e.hidden=e.id!==page+"-page");document.querySelectorAll(".nav").forEach(e=>{e.classList.toggle("active",e.dataset.page===page);e.setAttribute("aria-current",e.dataset.page===page?"page":"false")});if(page==="metrics")loadMetrics();if(page==="saved")renderSaved();}
function toggleSave(doc){const id=String(doc.doc_id);if(saved[id])delete saved[id];else saved[id]={...doc};persist();document.querySelectorAll("[data-save-id]").forEach(b=>{if(b.dataset.saveId===id){b.textContent=saved[id]?"✓ "+t("savedMark"):"＋ "+t("save");b.classList.toggle("saved",!!saved[id]);}});if(!$("saved-page").hidden)renderSaved();}
function paperCard(doc){
 const article=elem("article",undefined,"paper"), top=elem("div",undefined,"paper-top");
 if(doc.rank)top.append(elem("span","#"+doc.rank,"rank"));top.append(elem("span",doc.providers?doc.providers.map(providerName).join(" · ")+(doc.year?" · "+doc.year:""):"S2ORC ID: "+doc.doc_id));
 if(Number.isFinite(doc.score))top.append(elem("span",t("score")+" "+doc.score.toFixed(4),"score"));
 const title=elem("h3",doc.title);title.dir="auto";article.append(top,title);
 const detail=elem("details"),summary=elem("summary",t("abstract")),abstract=elem("p",doc.abstract);abstract.dir="auto";detail.append(summary,abstract);article.append(detail);
 if(doc.bm25_rank&&doc.semantic_rank)article.append(elem("p","BM25 #"+doc.bm25_rank+" · MiniLM #"+doc.semantic_rank,"note"));
 const trRow=elem("div",undefined,"translation-actions"),target=elem("select");options(target);target.value=lang;target.setAttribute("aria-label",t("language"));
 const translate=elem("button",t("translate")),original=elem("button",t("original"));translate.type=original.type="button";original.hidden=true;
 const info=elem("p",undefined,"translation-label");info.hidden=true;info.setAttribute("role","status");
 const displayTranslation=(data)=>{title.textContent=data.title;abstract.textContent=data.abstract;detail.open=true;original.hidden=data.machine_translated===false;info.hidden=data.machine_translated===false;info.className="translation-label";info.textContent=t("machine")+" · "+languageName(data.language);};
 original.addEventListener("click",()=>{title.textContent=doc.title;abstract.textContent=doc.abstract;original.hidden=true;info.hidden=true;});
 translate.addEventListener("click",async()=>{
   const selected=target.value;
   if(selected===(doc.source_language||"en")){original.click();return;}
   const key=doc.doc_id+":"+selected;translate.disabled=true;target.disabled=true;original.disabled=true;info.hidden=false;info.className="translation-label";info.textContent=t("translating");
   try{let data=translated.get(key);if(!data){data=await post("/api/paper/"+doc.doc_id+"/translate",{target_language:selected});translated.set(key,data);}displayTranslation(data);}
   catch(e){info.textContent=t("translateError");info.title=e.message;info.className="translation-label translation-error";}
   finally{translate.disabled=false;target.disabled=false;original.disabled=false;}
 });
 trRow.append(target,translate,original);article.append(trRow,info);
 const actions=elem("div",undefined,"paper-actions"),link=elem("a",t("source"));link.href=doc.url&&/^https:\/\/(doi\.org|openalex\.org|www\.semanticscholar\.org|pubmed\.ncbi\.nlm\.nih\.gov)\//.test(doc.url)?doc.url:"https://www.semanticscholar.org/search?q="+encodeURIComponent(doc.title);link.target="_blank";link.rel="noopener noreferrer";actions.append(link);
 const b=elem("button",saved[String(doc.doc_id)]?"✓ "+t("savedMark"):"＋ "+t("save"),saved[String(doc.doc_id)]?"saved":"");b.type="button";b.dataset.saveId=String(doc.doc_id);b.addEventListener("click",()=>toggleSave(doc));actions.append(b);article.append(actions);return article;
}
function renderResults(data){latest=data;$("initial").hidden=true;$("result-head").hidden=false;
 $("result-meta").textContent=data.corpus_size.toLocaleString(locale())+" · "+data.elapsed_ms.toLocaleString(locale())+" ms · "+(data.method==="compare"?t("compare"):methodName(data.method));
 const effective=data.query||data.translated_query;const rewritten=effective&&effective!==data.translated_query;$("query-translated").hidden=!rewritten&&(data.source_language==="en"||!data.translated_query);$("english-query").textContent=rewritten?(data.translated_query+" → "+effective):(data.translated_query||"");
 const status=$("live-status");status.hidden=!data.cache_state;status.textContent=data.cache_state?t(data.cache_state)+(Object.keys(data.provider_errors||{}).length?" · "+t("providerError")+": "+Object.entries(data.provider_errors).map(([k,v])=>providerName(k)+" ("+v+")").join("; "):""):"";if(data.cache_state)$("cached-count").textContent=t("cached")+": "+data.corpus_size;
 $("try-live").hidden=!(data.method==="smart"&&Object.values(data.groups).every(x=>x.length===0));
 const wrap=$("result-groups");wrap.replaceChildren();wrap.className=data.method==="compare"?"groups-compare":"";
 for(const [key,docs] of Object.entries(data.groups)){const group=elem("section",undefined,"result-group");group.append(elem("h3",methodName(key)+" · "+docs.length+" "+t("count"),"group-heading"));if(!docs.length)group.append(elem("p",t("noMatch"),"empty"));else docs.forEach(d=>group.append(paperCard(d)));wrap.append(group);}
}
function csvField(v){let s=String(v??"");if(/^[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';}
function exportCsv(){if(!latest)return;const rows=[["method","rank","doc_id","title","score","abstract","year","doi","providers","url"]];for(const [m,docs] of Object.entries(latest.groups))docs.forEach(d=>rows.push([m,d.rank,d.doc_id,d.title,d.score,d.abstract,d.year,d.doi,(d.providers||[]).join("; "),d.url]));const blob=new Blob(["\uFEFF"+rows.map(r=>r.map(csvField).join(",")).join("\r\n")],{type:"text/csv;charset=utf-8"});const url=URL.createObjectURL(blob),a=elem("a");a.href=url;a.download="claimsearch_results.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function renderSaved(){const list=$("saved-list");list.replaceChildren();const docs=Object.values(saved);if(!docs.length){list.append(elem("div",t("savedEmpty"),"empty"));return;}docs.forEach(d=>list.append(paperCard(d)));}
const fmt=v=>(v*100).toLocaleString(locale(),{minimumFractionDigits:2,maximumFractionDigits:2})+"%";
async function loadMetrics(){try{if(!metricRows)metricRows=(await api("/api/metrics")).rows;renderMetrics();}catch(e){$("metric-chart").replaceChildren(elem("p",t("error"),"status error"));}}
function renderMetrics(){if(!metricRows)return;const rows=metricRows.filter(r=>r.K===Number($("metric-k").value));const chart=$("metric-chart");chart.replaceChildren();const modelLabel=r=>r.model==="Semantic"?t("semantic"):r.model==="Hybrid RRF"?t("hybrid"):r.model;
 for(const key of ["Recall","MRR","nDCG"]){const g=elem("div",undefined,"metric-group");g.append(elem("p",key+"@"+$("metric-k").value));for(const r of rows){const line=elem("div",undefined,"metric-row"),track=elem("div",undefined,"metric-track"),bar=elem("div",undefined,"metric-bar");bar.style.width=(100*r[key])+"%";track.append(bar);line.append(elem("span",modelLabel(r)),track,elem("span",fmt(r[key])));g.append(line);}chart.append(g);}
 const body=$("metric-table").querySelector("tbody");body.replaceChildren();rows.forEach(r=>{const tr=elem("tr");tr.append(elem("td",modelLabel(r)));["Precision","Recall","MRR","nDCG","HitRate"].forEach(k=>tr.append(elem("td",fmt(r[k]))));body.append(tr);});}
async function init(){
 try{[packs,{languages}]=await Promise.all([api("/static/i18n.json"),api("/api/languages")]);options($("ui-language"));options($("source-language"),true);persist();setLanguage(packs[lang]?lang:"tr");
 $("ui-language").addEventListener("change",e=>setLanguage(e.target.value));
 document.querySelectorAll(".nav").forEach(e=>e.addEventListener("click",()=>setPage(e.dataset.page)));
 $("query").addEventListener("input",()=>{$("counter").textContent=$("query").value.length+" / 1000";});
 document.querySelectorAll(".example").forEach(e=>e.addEventListener("click",()=>{$("query").value=e.textContent;$("source-language").value="en";$("query").dispatchEvent(new Event("input"));$("query").focus();}));
 api("/api/models/status").then(d=>{modelState=Object.values(d.models).every(x=>x.ready);$("model-status").textContent=t(modelState?"modelsReady":"modelsMissing");}).catch(()=>{});
 $("metric-k").addEventListener("change",renderMetrics);$("export").addEventListener("click",exportCsv);
 const mode=$("collection-mode");
 function updateMode(){const live=mode.value==="live";$("refresh-live").hidden=!live;$("collection-note").hidden=!live;}
 mode.addEventListener("change",updateMode);updateMode();
 api("/api/live/info").then(d=>$("cached-count").textContent=t("cached")+": "+d.cached_papers).catch(()=>{});
 async function performSearch(refresh=false){const query=$("query").value.trim();if(!query){showStatus(t("enter"),true);return;}const method="smart",source_language=$("source-language").value,button=$("search-btn"),collection=mode.value;button.disabled=true;$("refresh-live").disabled=true;showStatus(source_language==="en"?t("searching"):t("translating")+" "+t("searching"),false,true);
 try{const payload={query,source_language,top_k:Number($("limit").value)};const data=collection==="scifact"?await post("/api/search",{...payload,method}):await post("/api/live/search",{...payload,mode:collection,refresh});renderResults(data);showStatus("");}
 catch(err){showStatus(t("error")+" "+err.message,true);}
 finally{button.disabled=false;$("refresh-live").disabled=false;}}
 $("search-form").addEventListener("submit",e=>{e.preventDefault();performSearch();});
 $("refresh-live").addEventListener("click",()=>performSearch(true));
 $("try-live").addEventListener("click",()=>{mode.value="live";updateMode();performSearch(false);});

 }catch(e){showStatus("Language resources unavailable. Reload the page.",true);}
}
init();
