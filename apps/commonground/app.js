import { getSupabase, invokeTAAP } from "./supabase-client.js";
export const CONSENT_VERSION = "CG-PRIVACY-DRAFT-0.1";
export function normaliseTopic(value){return String(value??"").trim().toLowerCase().replace(/\s+/g," ");}
export function findTopicMatches(entries){
 const offers=entries.filter(x=>x.kind==="offer"),requests=entries.filter(x=>x.kind==="request"),matches=[];
 for(const r of requests)for(const o of offers)if(r.id!==o.id&&r.owner!==o.owner&&normaliseTopic(r.topic)===normaliseTopic(o.topic))matches.push({id:[o.id,r.id].sort().join("::"),offerId:o.id,requestId:r.id,topic:r.topic});
 return matches;
}
export function createSessionState(){return{entries:[
{id:"demo-offer-physics",kind:"offer",owner:"Physics mentor",topic:"physics",detail:"Can explain force, mass and acceleration.",demo:true},
{id:"demo-request-physics",kind:"request",owner:"Learner A",topic:"physics",detail:"Looking for help with Newton's second law.",demo:true},
{id:"demo-offer-algebra",kind:"offer",owner:"Maths mentor",topic:"algebra",detail:"Can explain linear equations.",demo:true},
{id:"demo-request-science",kind:"request",owner:"Learner B",topic:"science",detail:"Would like help with density.",demo:true}],exchanges:[],notes:[],nextId:1};}
export function makeC4POBrief(state){return{
schema:"DINGOOS-COMMONGROUND-C4PO-HANDOFF-001",status:"DESIGN_BRIEF_FOR_REVIEW_NOT_EXECUTED",
deployment:{community:"education",priority:"knowledge",participation:"invitation"},
purpose:"Evaluate safe, useful knowledge-sharing workflows for an invited education cohort.",
baseline:"Chronological offers-and-requests board",candidate:"Exact-topic matching with human-approved exchanges and contributor-submitted knowledge notes",
constraints:["No learner profiling, sensitive-trait inference, social-worth score or opaque trust score.","No automatic commitments or contact disclosure.","Human approval required before an exchange.","No learner-identifiable data in reusable notes.","Original DingoOS/C4PO and Knowledge Snowflake sources remain outside this derived POC."],
measures:[{id:"request_fulfilment_rate",definition:"fulfilled eligible requests / eligible requests",direction:"maximize"},{id:"knowledge_reuse_count",definition:"notes reused in a later learning session",direction:"maximize"},{id:"repeat_exchange_rate",definition:"participants with a second completed exchange / participants with one completed exchange",direction:"maximize"},{id:"unresolved_safety_incidents",definition:"reported incidents not triaged within safeguarding SLA",direction:"minimize"}],
falsification_tests:["Compare topic matching with a chronological-board control using the same cohort and time window.","Reject the hypothesis if the pre-registered meaningful improvement is not achieved.","Audit every reported safety incident; never reward low reporting volume.","Blind-review knowledge notes for correctness, clarity and attribution."],
live_session_counts:{offers:state.entries.filter(x=>x.kind==="offer").length,requests:state.entries.filter(x=>x.kind==="request").length,completed_exchanges:state.exchanges.length,knowledge_notes:state.notes.length},
limitations:["This is a handoff brief, not a live C4PO invocation.","Client-only session data; no secure invitation service or shared backend.","Pilot measures are definitions, not observed results."]};}
const $=id=>document.getElementById(id);let state=createSessionState();
function node(tag,cls,txt){const n=document.createElement(tag);if(cls)n.className=cls;n.textContent=txt;return n;}
function renderList(id,items){const host=$(id);host.replaceChildren();if(!items.length){host.append(node("p","muted small","Nothing here yet."));return;}for(const x of items){const card=node("article","item","");card.append(node("strong","",x.topic),node("p","small",x.detail),node("p","small muted",x.owner+(x.demo?" · example":"")));host.append(card);}}
function download(name,data){const blob=new Blob([JSON.stringify(data,null,2)],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();URL.revokeObjectURL(url);}
function render(){
 renderList("offers-list",state.entries.filter(x=>x.kind==="offer"));renderList("requests-list",state.entries.filter(x=>x.kind==="request"));
 $("exchange-count").textContent=state.exchanges.length;$("library-count").textContent=state.notes.length;
 const host=$("matches-list");host.replaceChildren();const matches=findTopicMatches(state.entries);
 if(!matches.length)host.append(node("p","muted","No topic matches yet."));
 for(const m of matches){if(state.exchanges.some(x=>x.matchId===m.id))continue;const o=state.entries.find(x=>x.id===m.offerId),r=state.entries.find(x=>x.id===m.requestId),card=node("article","item","");card.append(node("strong","","Topic: "+m.topic),node("p","small",o.owner+" can help "+r.owner),node("p","small muted","Suggested by exact topic match; participants decide whether to connect."));const b=node("button","","Record agreed exchange");b.onclick=()=>{state.exchanges.push({id:"exchange-"+state.nextId++,matchId:m.id,topic:m.topic,participants:[o.owner,r.owner],status:"completed",timestamp:new Date().toISOString()});render();};card.append(b);host.append(card);}
 const lib=$("library-list");lib.replaceChildren();if(!state.notes.length)lib.append(node("p","muted small","No shared notes yet."));for(const n of state.notes){const card=node("article","item","");card.append(node("strong","",n.topic),node("p","small",n.content),node("p","small muted","Contributor: "+n.contributor));lib.append(card);}
}
async function join(){
 const email=$("login-email").value.trim().toLowerCase();
 if(!email || !email.includes("@")){$("invite-feedback").textContent="Enter the email address that received your invitation.";return;}
 try{
  const client=await getSupabase();
  const {error}=await client.auth.signInWithOtp({
   email,
   options:{shouldCreateUser:false,emailRedirectTo:window.location.origin+window.location.pathname}
  });
  if(error)throw error;
  $("invite-feedback").textContent="Secure sign-in link sent. Open it from this same device or browser.";
 }catch(error){$("invite-feedback").textContent="Sign-in could not be started: "+(error?.message??"Please contact your coordinator.");}
}
async function showAccessState(){
 const inviteToken=new URLSearchParams(window.location.search).get("cg_invite");
 try{
  const client=await getSupabase();
  const {data:{session},error:sessionError}=await client.auth.getSession();
  if(sessionError)throw sessionError;
  $("invite-panel").classList.toggle("hidden",!!session);
  $("consent-panel").classList.add("hidden");
  $("pending-panel").classList.add("hidden");
  $("workspace").classList.add("hidden");
  if(!session)return;
  const {data:profile,error}=await client.from("cg_profiles").select("role,status").eq("user_id",session.user.id).maybeSingle();
  if(error)throw error;
  if(profile?.status==="active"){
   window.history.replaceState({},document.title,window.location.pathname);
   $("workspace").classList.remove("hidden");
   $("session-identity").textContent=session.user.email+" · "+profile.role;
   render();
  }else if(inviteToken){
   $("consent-panel").classList.remove("hidden");
  }else{
   $("pending-panel").classList.remove("hidden");
  }
 }catch(error){
  $("invite-panel").classList.remove("hidden");
  $("invite-feedback").textContent="Unable to verify access. Please sign out and try again. "+(error?.message??"");
 }
}
async function acceptInvitation(){
 const token=new URLSearchParams(window.location.search).get("cg_invite");
 if(!token){$("consent-feedback").textContent="Invitation token is missing. Reopen the invitation email.";return;}
 if(!$("consent-check").checked){$("consent-feedback").textContent="Read the published privacy notice and community terms before accepting.";return;}
 try{
  const result=await invokeTAAP({action:"redeem_invitation",token,consent:true,consentVersion:CONSENT_VERSION});
  $("consent-feedback").textContent="Invitation accepted.";
  await showAccessState();
 }catch(error){$("consent-feedback").textContent=error?.message??"Invitation could not be redeemed. The privacy notice may not yet be approved and configured.";}
}
async function signOut(){
 const client=await getSupabase();
 await client.auth.signOut();
 $("workspace").classList.add("hidden");
 await showAccessState();
}
function publish(){const owner=$("alias").value.trim(),topic=$("topic").value.trim(),detail=$("detail").value.trim();if(!owner||!topic||!detail){$("publish-feedback").textContent="Add an alias, topic and short description.";return;}state.entries.push({id:"entry-"+state.nextId++,kind:$("kind").value,owner,topic,detail,demo:false});$("detail").value="";$("publish-feedback").textContent="Added to this browser session only.";render();tab("board");}
function tab(name){for(const x of ["board","matches","library"]){$(x+"-view").classList.toggle("hidden",x!==name);const b=document.querySelector('[data-tab="'+x+'"]');b.setAttribute("aria-pressed",String(x===name));b.classList.toggle("secondary",x!==name);}}
function init(){
 $("join-button").onclick=join;$("login-email").onkeydown=e=>{if(e.key==="Enter")join();};
 $("accept-invitation").onclick=acceptInvitation;$("logout-button").onclick=signOut;
 $("publish-button").onclick=publish;$("refresh-button").onclick=render;
 if(typeof window!=="undefined")showAccessState();
 window.addEventListener("hashchange",showAccessState);
 document.querySelectorAll("[data-tab]").forEach(b=>b.onclick=()=>tab(b.dataset.tab));
 $("save-note-button").onclick=()=>{const e=state.exchanges.at(-1),topic=$("note-topic").value.trim(),content=$("knowledge-note").value.trim(),contributor=$("alias").value.trim();if(!e){$("note-feedback").textContent="Record an agreed exchange first.";return;}if(!topic||!content||!contributor){$("note-feedback").textContent="Add alias, topic and note.";return;}state.notes.push({id:"note-"+state.nextId++,topic,content,contributor,exchangeId:e.id,permission:"SESSION_LOCAL_CONTRIBUTOR_SUBMITTED"});$("knowledge-note").value="";$("note-feedback").textContent="Note added to this session library.";render();};
 $("handoff-button").onclick=()=>{download("commonground-c4po-design-brief.json",makeC4POBrief(state));$("handoff-status").textContent="Design brief exported; no live C4PO call was made.";};
 $("approve-export").onchange=()=>$("export-button").disabled=!$("approve-export").checked;
 $("export-button").onclick=()=>{if(!$("approve-export").checked)return;download("commonground-session-export.json",{schema:"DINGOOS-COMMONGROUND-SESSION-001",status:"USER_APPROVED_LOCAL_EXPORT",deployment:{community:"education",priority:"knowledge",participation:"invitation"},entries:state.entries,exchanges:state.exchanges,knowledge_notes:state.notes,limitations:["Session-local data only.","No secure invitation authentication or server persistence.","No claim of verified learner comprehension."]});$("export-status").textContent="Local export prepared; no data uploaded.";};
}
if(typeof document!=="undefined")init();
