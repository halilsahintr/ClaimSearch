"use strict";
const $=id=>document.getElementById(id);
const node=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
let locales={},strings={},languages=[],lang="tr",theme="ocean",user=null,saved=new Map(),authMode="login",pendingSave=null,activeTab="local",results={local:null,web:null},generation=0,metricRows=null,examples=null;
let lastQuery="",lastLanguage="tr",localeGeneration=0,authGeneration=0;
const translated=new Map();
const getPref=(k,d)=>{try{return localStorage.getItem(k)||d;}catch{return d;}};
const setPref=(k,v)=>{try{localStorage.setItem(k,v);}catch{}};
const t=k=>strings[k]||locales.en?.[k]||k;
const message=e=>typeof e.detail==="string"&&t(e.detail)!==e.detail?t(e.detail):t("error");
let toastTimer;
function toast(s){$("toast").textContent=s;$("toast").hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$("toast").hidden=true,3500);}
async function api(path,method="GET",payload){
 const res=await fetch(path,{method,credentials:"same-origin",headers:{"X-ClaimSearch":"1",...(payload!==undefined?{"Content-Type":"application/json"}:{})},...(payload!==undefined?{body:JSON.stringify(payload)}:{})});
 let data;try{data=await res.json();}catch{data={};}if(!res.ok){const e=Error(res.status);e.status=res.status;e.detail=data.detail;throw e;}return data;
}
function openDialog(id){const d=$(id);if(!d.open)d.showModal();}
function setTheme(value){theme=["light","dark","ocean","forest","system"].includes(value)?value:"ocean";document.documentElement.dataset.theme=theme;$("theme").value=theme;setPref("claimsearch.theme.v7",theme);}
function options(select,unused=false,value){
 select.replaceChildren();
 for(const l of languages){const o=node("option",l.name);o.value=l.code;select.append(o);}
 select.value=value&&[...select.options].some(o=>o.value===value)?value:lang;
}
function renderLabels(){
 document.querySelectorAll("[data-t]").forEach(n=>n.textContent=t(n.dataset.t));
 document.querySelectorAll("[data-placeholder]").forEach(n=>n.placeholder=t(n.dataset.placeholder));
 document.documentElement.lang=lang;document.documentElement.dir=languages.find(l=>l.code===lang)?.rtl?"rtl":"ltr";
 $("settings-open").title=$("settings-open").ariaLabel=t("settings");
 $("account-open").textContent=user?user.display:t("login");
 const old=$("source-language").value;options($("source-language"),false,old||"tr");
 $("ui-language").value=lang;
 if(!$("guest-auth").hidden)authFormMode(authMode,false);
 if(results.local||results.web)renderResults();
 if(!$("saved-page").hidden)renderSaved();
 if(metricRows)renderMetrics();if(examples)renderErrorCases();
}
async function setLanguage(code,persist=true){
 if(!languages.some(l=>l.code===code))return false;
 const seq=++localeGeneration;
 if(!locales[code]){
  $("settings-status").textContent=t("languageLoading");$("ui-language").disabled=true;
  try{locales[code]=(await api("/api/locale/"+encodeURIComponent(code))).strings;}
  catch{if(seq===localeGeneration){$("settings-status").textContent=t("languageError");$("ui-language").value=lang;}return false;}
  finally{if(seq===localeGeneration)$("ui-language").disabled=false;}
 }
 if(seq!==localeGeneration)return false;
 lang=code;strings=locales[code];setPref("claimsearch.lang.v7",lang);renderLabels();$("settings-status").textContent="";
 if(persist&&user)await savePreferences();
 return true;
}
async function savePreferences(display){
 if(!user)return;
 try{const d=await api("/api/account/preferences","PUT",{theme,language:lang,...(display?{display}:{})});user=d.user;$("account-open").textContent=user.display;$("profile-name").textContent=user.display;$("avatar").textContent=user.display.slice(0,1).toUpperCase();$("settings-status").textContent=t("updated");}
 catch(e){$("settings-status").textContent=message(e);if(e.status===401)await refreshAccount();}
}
function showPage(page){
 document.querySelectorAll(".page").forEach(n=>n.hidden=n.id!==page+"-page");
 document.querySelectorAll(".nav").forEach(n=>n.classList.toggle("active",n.dataset.page===page));
 if(page==="saved")renderSaved();if(page==="metrics")loadMetrics(); 
}
function setTab(tab){activeTab=tab;for(const k of ["local","web"]){$(k+"-tab").classList.toggle("active",k===tab);$(k+"-tab").setAttribute("aria-selected",String(k===tab));$(k+"-panel").hidden=k!==tab;}}
function paperRows(data){return data?Object.values(data.groups||{}).flat():[];}
function safeLink(doc){try{const u=new URL(doc.url||"");if(u.protocol==="https:"&&["doi.org","openalex.org","www.semanticscholar.org","pubmed.ncbi.nlm.nih.gov"].includes(u.hostname))return u.href;}catch{}return "https://www.semanticscholar.org/search?q="+encodeURIComponent(doc.title);}
function paperCard(doc){
 const article=node("article",undefined,"paper"),top=node("div",undefined,"paper-meta");
 if(doc.rank)top.append(node("span","#"+doc.rank,"rank"));
 top.append(node("span",(doc.providers||["SciFact"]).map(x=>({openalex:"OpenAlex",pubmed:"PubMed",semantic_scholar:"Semantic Scholar"}[x]||x)).join(" · ")+(doc.year?" · "+doc.year:"")));
 if(Number.isFinite(doc.score))top.append(node("span",t("score")+" "+doc.score.toFixed(4)));
 article.append(top);const title=node("h3",doc.title);title.dir="auto";article.append(title);
 const details=node("details"),summary=node("summary",t("abstract")),abstract=node("p",Array.isArray(doc.abstract)?doc.abstract.join(" "):doc.abstract||"");abstract.dir="auto";details.append(summary,abstract);article.append(details);
 const actions=node("div",undefined,"paper-actions"),select=node("select");options(select,false,lang);select.ariaLabel=t("queryLang");
 const translate=node("button",t("translate"),"secondary"),original=node("button",t("original"),"secondary");original.hidden=true;
 const info=node("p","","small muted");info.hidden=true;
 const restore=()=>{title.textContent=doc.title;abstract.textContent=Array.isArray(doc.abstract)?doc.abstract.join(" "):doc.abstract||"";original.hidden=true;info.hidden=true;};
 original.onclick=restore;
 translate.onclick=async()=>{const target=select.value;if(target===(doc.source_language||"en")){restore();return;}translate.disabled=select.disabled=true;info.hidden=false;info.textContent=t("translating");
  try{const key=doc.doc_id+":"+target;let d=translated.get(key);if(!d){d=await api("/api/paper/"+encodeURIComponent(doc.doc_id)+"/translate","POST",{target_language:target});translated.set(key,d);}title.textContent=d.title;abstract.textContent=d.abstract;details.open=true;original.hidden=false;info.textContent=t("machine");}
  catch{info.textContent=t("translateError");}
  finally{translate.disabled=select.disabled=false;}
 };
 actions.append(select,translate,original);
 const source=node("a",t("source")+" ↗");source.href=safeLink(doc);source.target="_blank";source.rel="noopener noreferrer";actions.append(source);
 const id=String(doc.doc_id),button=node("button",saved.has(id)?"✓ "+t("savedMark"):"+ "+t("save"),"secondary");button.dataset.saveId=id;button.classList.toggle("saved",saved.has(id));button.onclick=()=>toggleSave(doc,button);actions.append(button);article.append(actions,info);return article;
}
function updateSaveButtons(){document.querySelectorAll("[data-save-id]").forEach(b=>{const yes=saved.has(b.dataset.saveId);b.textContent=yes?"✓ "+t("savedMark"):"+ "+t("save");b.classList.toggle("saved",yes);});}
async function toggleSave(doc,button){
 if(!user){pendingSave=doc;authFormMode("login");$("auth-status").textContent=t("loginSave");openDialog("account-dialog");return;}
 const id=String(doc.doc_id);if(button)button.disabled=true;
 try{if(saved.has(id)){await api("/api/account/saved/"+encodeURIComponent(id),"DELETE");saved.delete(id);toast(t("removed"));}
 else{const r=await api("/api/account/saved/"+encodeURIComponent(id),"PUT",{});saved.set(id,r.paper);toast(t("savedSuccess"));}
 updateSaveButtons();if(!$("saved-page").hidden)renderSaved();
 }catch(e){toast(message(e));if(e.status===401){await refreshAccount();pendingSave=doc;openDialog("account-dialog");}}
 finally{if(button)button.disabled=false;}
}
function renderResults(){
 for(const k of ["local","web"]){
  const target=$(k+"-panel"),state=results[k];target.replaceChildren();
  if(!state||state.loading){$(k+"-count").textContent="…";target.append(node("div",t("searching"),"empty loading"));continue;}
  if(state.error){$(k+"-count").textContent="–";target.append(node("div",message(state.error),"empty error"));continue;}
  const d=state.data,docs=paperRows(d);$(k+"-count").textContent=docs.length;
  if(d.cache_state==="offline_fallback")target.append(node("p",t("offlineWeb"),"small muted"));
  else if(["stale_cache","fresh_cache"].includes(d.cache_state))target.append(node("p",t("cachedWeb"),"small muted"));
  if(Object.keys(d.provider_errors||{}).length)target.append(node("p",t("providerError")+" ("+Object.keys(d.provider_errors).join(", ")+")","small muted"));
  if(k==="local" && d.relevance_filtered===false)target.append(node("p",t("rawRankingNotice"),"small muted"));
  if(!docs.length){
   const empty=node("div",undefined,"empty");empty.append(node("p",t("noMatch")));
   if(k==="local" && d.alternative_methods?.length){
    empty.append(node("p",t("broadenNotice"),"small muted"));
    const actions=node("div",undefined,"alternative-actions");
    for(const method of d.alternative_methods){
     if(!["bm25","semantic"].includes(method))continue;
     const b=node("button",method==="bm25"?t("tryBm25"):t("tryVector"),"secondary");b.dataset.alternative=method;
     b.onclick=()=>searchLocalAlternative(method,d);actions.append(b);
    }empty.append(actions);
   }target.append(empty);
  }else docs.forEach(doc=>target.append(paperCard(doc)));
 }
 const d=results.local?.data||results.web?.data;const web=results.web?.data;let q=d?.translated_query||"";
 if(web?.query&&web.query!==q)q+=(q?" → ":"")+web.query;
 $("query-note").textContent=q&&q!==lastQuery?t("queryTranslated")+": "+q:"";
 const complete=Object.values(results).every(x=>x&&!x.loading);
 $("suggest-box").hidden=!complete;
 $("export").disabled=!paperRows(results[activeTab]?.data).length;
}
async function doSearch(event){event.preventDefault();const query=$("query").value.trim();if(!query)return;lastQuery=query;lastLanguage=$("source-language").value;
 const seq=++generation;results={local:{loading:true},web:{loading:true}};$("results").hidden=false;setTab("local");renderResults();$("search-btn").disabled=true;
 const req={query,source_language:lastLanguage,top_k:Number($("limit").value),method:$("method").value};
 await Promise.allSettled([["local","/api/search/site",req],["web","/api/live/search",{query:req.query,source_language:req.source_language,top_k:req.top_k,mode:"live"}]].map(async ([k,url,payload])=>{
  try{const data=await api(url,"POST",payload);if(seq===generation)results[k]={data};}
  catch(error){if(seq===generation)results[k]={error};}
  if(seq===generation)renderResults();
 }));
 if(seq===generation)$("search-btn").disabled=false;
}
async function searchLocalAlternative(method,prior){
 const seq=generation;
 const req={query:prior.original_query||lastQuery,source_language:prior.source_language||lastLanguage,top_k:prior.top_k||Number($("limit").value),method};
 $("method").value=method;
 results.local={loading:true};renderResults();
 try{const data=await api("/api/search/site","POST",req);if(seq===generation)results.local={data};}
 catch(error){if(seq===generation)results.local={error};}
 if(seq===generation)renderResults();
}
function csvEscape(v){let s=String(v??"");if(/^[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';}
function exportCsv(){const docs=paperRows(results[activeTab]?.data);if(!docs.length)return;const rows=[["doc_id","title","abstract","score","year","doi","url"],...docs.map(d=>[d.doc_id,d.title,d.abstract,d.score,d.year,d.doi,d.url])];const url=URL.createObjectURL(new Blob(["\uFEFF"+rows.map(r=>r.map(csvEscape).join(",")).join("\r\n")],{type:"text/csv;charset=utf-8"}));const a=node("a");a.href=url;a.download="claimsearch_"+activeTab+".csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function renderSaved(){const list=$("saved-list");list.replaceChildren();if(!user){const p=node("div",undefined,"empty");p.append(node("p",t("loginSave")));const b=node("button",t("login"),"primary");b.onclick=()=>{authFormMode("login");openDialog("account-dialog");};p.append(b);list.append(p);return;}
 if(!saved.size){list.append(node("div",t("savedEmpty"),"empty"));return;}for(const p of saved.values())list.append(paperCard(p));}
async function reloadSaved(){if(!user){saved.clear();return;}const seq=authGeneration;try{const r=await api("/api/account/saved");if(seq===authGeneration)saved=new Map(r.papers.map(p=>[String(p.doc_id),p]));}catch(e){if(seq===authGeneration)saved.clear();}updateSaveButtons();if(!$("saved-page").hidden)renderSaved();}
function authFormMode(mode,clear=true){authMode=mode;$("guest-auth").hidden=!!user;$("profile").hidden=!user;
 if(user)return;
 $("auth-title").textContent=t(mode==="login"?"login":mode==="register"?"register":"reset");
 $("auth-submit").textContent=$("auth-title").textContent;$("display-wrap").hidden=mode!=="register";$("display").required=mode==="register";$("recovery-wrap").hidden=mode!=="reset";$("recovery").required=mode==="reset";$("password").minLength=mode==="login"?1:12;$("password").autocomplete=mode==="login"?"current-password":"new-password";$("password-hint").hidden=mode==="login";$("register-switch").hidden=mode==="register";$("reset-switch").hidden=mode==="reset";$("login-switch").hidden=mode==="login";if(clear){$("auth-status").textContent="";$("password").value="";$("recovery").value="";}
}
async function showProfile(){
 $("guest-auth").hidden=true;$("profile").hidden=false;$("auth-title").textContent=t("updateProfile");$("profile-name").textContent=user.display;$("profile-user").textContent="@"+user.username;$("profile-display").value=user.display;$("avatar").textContent=user.display.slice(0,1).toUpperCase();
 const target=$("my-requests");target.replaceChildren();
 try{const d=await api("/api/account/suggestions");if(!d.requests.length)target.append(node("p",t("noRequests"),"small muted"));for(const r of d.requests){const n=node("div",undefined,"request-row");n.append(node("strong",r.topic),node("p",t(r.status)+" · "+r.id,"small muted"));target.append(n);}}
 catch(e){target.append(node("p",message(e),"small error"));}
}
async function refreshAccount(keepPreferences=false){const seq=++authGeneration;try{const r=await api("/api/account/me");if(seq!==authGeneration)return;user=r.user;
 if(user){if(!keepPreferences){setTheme(user.theme);if(user.language!==lang)await setLanguage(user.language,false);}await reloadSaved();}
 else{saved.clear();updateSaveButtons();}
 renderLabels();if(!$("saved-page").hidden)renderSaved();
 }catch{user=null;saved.clear();renderLabels();}}
async function authSubmit(event){event.preventDefault();const mode=authMode,button=$("auth-submit");button.disabled=true;$("auth-status").textContent="";
 const payload={username:$("username").value,password:$("password").value};if(mode==="register")payload.display=$("display").value;if(mode==="reset")payload.recovery=$("recovery").value;
 try{const r=await api("/api/account/"+mode,"POST",payload);user=r.user;authGeneration++;$("auth-form").reset();await reloadSaved();
 if(mode==="register"){await savePreferences();}
 else{setTheme(user.theme);if(user.language!==lang)await setLanguage(user.language,false);}
 renderLabels();
 if(r.recovery_code){$("account-dialog").querySelector("[data-close]").hidden=true;$("guest-auth").hidden=true;$("profile").hidden=true;$("recovery-result").hidden=false;$("new-code").textContent=r.recovery_code;}
 else{$("account-dialog").close();if(pendingSave){const doc=pendingSave;pendingSave=null;if(!saved.has(String(doc.doc_id)))await toggleSave(doc);}}
 }catch(e){$("auth-status").textContent=message(e);$("auth-status").className="small error";}
 finally{button.disabled=false;}
}
async function signOut(){try{await api("/api/account/logout","POST",{});authGeneration++;user=null;saved.clear();pendingSave=null;$("account-dialog").close();renderLabels();updateSaveButtons();renderSaved();toast(t("signedOut"));}catch(e){toast(message(e));}}
async function loadMetrics(){try{if(!metricRows)metricRows=(await api("/api/metrics/beir")).rows;renderMetrics();if(!examples)examples=await api("/static/beir_examples.json");renderErrorCases();}catch(e){$("metric-chart").textContent=message(e);}}
function renderMetrics(){const rows=metricRows.filter(x=>x.K===Number($("metric-k").value));const body=$("metric-body");body.replaceChildren();const chart=$("metric-chart");chart.replaceChildren();
 const fmt=v=>(v*100).toFixed(2)+"%";
 const summary=$("recall-summary");summary.replaceChildren();const five=metricRows.filter(r=>r.K===5&&["BM25","Semantic"].includes(r.model));for(const r of five){const c=node("div",undefined,"recall-card");c.append(node("span",r.model==="Semantic"?t("vectorMethod"):"BM25"),node("strong",fmt(r.Recall)),node("small","Recall@5"));summary.append(c);} 
 for(const r of rows){const tr=node("tr");for(const v of [r.model==="Semantic"?t("vectorMethod"):r.model,...["Precision","Recall","MRR","nDCG","HitRate"].map(k=>fmt(r[k]))])tr.append(node("td",v));body.append(tr);const line=node("div",undefined,"metric-row");const bar=node("progress");bar.max=1;bar.value=r.Recall;bar.title="Recall";line.append(node("span",r.model==="Semantic"?t("vectorMethod"):r.model),bar,node("span",fmt(r.Recall)));chart.append(line);}
}
function renderErrorCases(){
 const wrap=$("error-cases");wrap.replaceChildren();
 for(const x of examples){const item=node("div",undefined,"error-case");const title=node("h3",x.claim);title.dir="auto";item.append(title,node("p",t("goldDoc")+": "+x.gold,"small muted"));
 for(const r of x.methods){const line=node("p",undefined,"small");line.append(node("strong",r.model==="Semantic"?t("vectorMethod"):"BM25"),document.createTextNode(" · "+t(r.hit?"inTop5":"missedTop5")+" · "+r.first));item.append(line);}wrap.append(item);}
}
async function init(){
 try{if(!localStorage.getItem("claimsearch.clean.v7")){for(const k of ["claimsearch.saved.v1","claimsearch.lang.v2","claimsearch.lang.v5","claimsearch.theme.v5"])localStorage.removeItem(k);localStorage.setItem("claimsearch.clean.v7","1");}}catch{}
 try{[locales,{languages}]=await Promise.all([api("/static/v5_locales.json"),api("/api/languages")]);strings=locales.tr;options($("ui-language"));options($("source-language"),false,"tr");setTheme(getPref("claimsearch.theme.v7","ocean"));renderLabels();
 $("search-form").onsubmit=doSearch;$("export").onclick=exportCsv;$("metric-k").onchange=renderMetrics;
 for(const k of ["local","web"])$(k+"-tab").onclick=()=>{setTab(k);$("export").disabled=!paperRows(results[k]?.data).length;};
 document.querySelectorAll(".nav").forEach(n=>n.onclick=()=>showPage(n.dataset.page));
 document.querySelectorAll("[data-close]").forEach(n=>n.onclick=()=>n.closest("dialog").close());
 $("settings-open").onclick=()=>openDialog("settings-dialog");$("profile-settings").onclick=()=>{$("account-dialog").close();openDialog("settings-dialog");};$("theme").onchange=async e=>{setTheme(e.target.value);await savePreferences();};$("ui-language").onchange=e=>setLanguage(e.target.value);
 $("account-open").onclick=async()=>{if(!$("recovery-result").hidden){openDialog("account-dialog");return;}if(user)await showProfile();else authFormMode("login");openDialog("account-dialog");};
 $("register-switch").onclick=()=>authFormMode("register");$("reset-switch").onclick=()=>authFormMode("reset");$("login-switch").onclick=()=>authFormMode("login");$("auth-form").onsubmit=authSubmit;$("logout").onclick=signOut;
 $("copy-code").onclick=async()=>{try{await navigator.clipboard.writeText($("new-code").textContent);toast(t("copied"));}catch{$("new-code").focus();}};
 $("code-done").onclick=async()=>{$("account-dialog").querySelector("[data-close]").hidden=false;$("new-code").textContent="";$("recovery-result").hidden=true;$("account-dialog").close();if(pendingSave){const d=pendingSave;pendingSave=null;if(!saved.has(String(d.doc_id)))await toggleSave(d);}};
 $("account-dialog").addEventListener("cancel",e=>{if(!$("recovery-result").hidden)e.preventDefault();});
 $("account-dialog").addEventListener("close",()=>{if(!$("recovery-result").hidden){$("new-code").textContent="";$("recovery-result").hidden=true;}if(!user)pendingSave=null;});
 $("profile-form").onsubmit=async e=>{e.preventDefault();await savePreferences($("profile-display").value.trim());};
 $("suggest-open").onclick=()=>{$("suggest-form").reset();$("suggest-topic").value=lastQuery;$("suggest-status").textContent="";openDialog("suggest-dialog");};
 $("suggest-form").onsubmit=async e=>{e.preventDefault();const b=e.submitter;b.disabled=true;try{const d=await api("/api/account/suggestions","POST",{topic:$("suggest-topic").value,detail:$("suggest-detail").value,link:$("suggest-link").value});$("suggest-status").textContent=t("sent")+" · "+d.id;$("suggest-form").reset();}catch(err){$("suggest-status").textContent=message(err);}finally{b.disabled=false;}};
 await refreshAccount();if(!user){const pref=getPref("claimsearch.lang.v7","tr");if(pref!==lang)await setLanguage(pref,false);}
 // Session and saves remain synchronized after switching tabs.
 document.addEventListener("visibilitychange",()=>{if(!document.hidden)refreshAccount(true);});
 }catch(e){console.error(e);toast(t("error"));}
}
init();
