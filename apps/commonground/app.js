import { getSupabase, invokeTAAP } from "./supabase-client.js";
import { buildKnowledgeSearchParams, mapKnowledgeSearchRows, nextSearchOffset, searchHasMore } from "./knowledge-search.js";

export const CONSENT_VERSION = "CG-PRIVACY-DRAFT-0.1";
export const ASSURANCE_CRITERIA = [
 ["g1_orphan_identity_and_digest_unchanged","G1 orphan identity and SHA-256 unchanged","Every orphan identity and digest is identical before and after bridge reads."],
 ["g1_canonical_rows_and_audit_prefix_unchanged","G1 canonical rows and audit prefix unchanged","Object-version/dependency snapshots and historical audit prefix remain identical."],
 ["g1_exactly_one_successful_read_event","G1 exactly one successful read event","One correctly bound successful read event is appended."],
 ["discovery_exact_pointer_and_payload_hash","Discovery exact pointer and payload hash","Every hit resolves to the exact object/version and payload digest."],
 ["discovery_deterministic_replay","Discovery deterministic replay","Pinned inputs produce byte-identical ordered result manifests."],
 ["writer_unauthorised_and_consent_negative_controls","Writer authorisation and consent negative controls","All prohibited writer scenarios are rejected with zero writes."],
 ["study_buddy_no_mastery_overclaim","Study Buddy no-mastery-overclaim","Feedback describes checklist evidence, never proof of understanding."],
 ["c4po_c5po_independent_boundary","C4PO/C5PO independent boundary","C4PO cannot self-certify; missing or mismatched C5PO evidence blocks."],
 ["taap_private_access_negative_controls","TAAP private-access negative controls","All prohibited private-table and trigger-function grants are rejected."],
 ["synthetic_invitation_journey","Synthetic invitation journey","Invite, consent, contribution, verification, discovery and revocation tests pass."],
 ["clean_ci_archive_backed_replay","Clean CI archive-backed replay","Pinned archive-backed replay succeeds in a clean CI workspace."],
 ["human_release_approval","Human release approval","Named human approves the exact release scope after technical gates pass."]
];

export function evaluateAssuranceMetrics(metrics){
 const criteria=ASSURANCE_CRITERIA.map(([id,label,description])=>{
  const raw=metrics?.[id];
  if(raw===undefined||raw===null)return {id,label,description,status:"BLOCKED",ratio:null,detail:"No admissible metric supplied; NOT RUN is not PASS."};
  let ratio;
  if(typeof raw==="object"&&!Array.isArray(raw)){
   const {passed,total}=raw;
   if(!Number.isInteger(passed)||!Number.isInteger(total)||total<=0||passed<0||passed>total)
    return {id,label,description,status:"FAIL",ratio:null,detail:"Invalid passed/total metric."};
   ratio=passed/total;
  }else ratio=Number(raw);
  if(!Number.isFinite(ratio)||ratio<0||ratio>1)
   return {id,label,description,status:"FAIL",ratio:null,detail:"Metric must be a ratio from 0 to 1."};
  return {id,label,description,status:ratio===1?"PASS":"FAIL",ratio,detail:ratio===1?"All required cases passed.":"Acceptance requires 100%; partial success is FAIL."};
 });
 const status=criteria.some(x=>x.status==="FAIL")?"FAIL":criteria.some(x=>x.status==="BLOCKED")?"BLOCKED":"PASS";
 return {protocol:"DINGOOS-FALSIFICATION-001",status,criteria,release_approval:false,
  invariant:"Browser assessment does not promote evidence or authorise publication/release."};
}

export function validateAssuranceEvidence(record){
 const epistemic=["ORIGINAL","ESTABLISHED","DERIVED","PROPOSED","ASSUMED"];
 const maturity=["SIMULATED","OBSERVED","REPRODUCED","EXPERIMENTALLY_SUPPORTED","VERIFIED"];
 const errors=[];
 if(!epistemic.includes(record?.epistemic_class))errors.push("Invalid epistemic_class.");
 if(!maturity.includes(record?.observation_class))errors.push("Invalid observation_class.");
 for(const key of ["claim_id","source_ref","test_command"])if(!String(record?.[key]??"").trim())errors.push(key+" is required.");
 if(!/^[0-9a-f]{64}$/.test(String(record?.artifact_sha256??"")))errors.push("artifact_sha256 must be lowercase SHA-256.");
 if(record?.observation_class==="VERIFIED"&&(!record.verifier_id||record.verifier_id===record.author_id||!record.verification_ref))
  errors.push("VERIFIED requires an independent verifier and verification_ref.");
 if(record?.observation_class==="EXPERIMENTALLY_SUPPORTED"&&!record.experiment_ref)
  errors.push("EXPERIMENTALLY_SUPPORTED requires experiment_ref.");
 return {valid:errors.length===0,status:errors.length?"FAIL":"PASS",errors,promotion_performed:false};
}

export function normaliseTopic(value){return String(value??"").trim().toLowerCase().replace(/\s+/g," ");}
export function findTopicMatches(entries){
 const offers=entries.filter(x=>x.kind==="offer"&&x.status!=="withdrawn"),requests=entries.filter(x=>x.kind==="request"&&x.status!=="withdrawn"),matches=[];
 for(const r of requests)for(const o of offers){const requestOwner=r.ownerId??r.owner,offerOwner=o.ownerId??o.owner;if(r.id!==o.id&&requestOwner!==offerOwner&&normaliseTopic(r.topic)===normaliseTopic(o.topic))matches.push({id:[o.id,r.id].sort().join("::"),offerId:o.id,requestId:r.id,topic:r.topic,offerOwnerId:offerOwner,requestOwnerId:requestOwner});}
 return matches;
}
export function createSessionState(){return{entries:[
{id:"demo-offer-physics",kind:"offer",owner:"Physics mentor",topic:"physics",detail:"Can explain force, mass and acceleration.",demo:true},
{id:"demo-request-physics",kind:"request",owner:"Learner A",topic:"physics",detail:"Looking for help with Newton's second law.",demo:true},
{id:"demo-offer-algebra",kind:"offer",owner:"Maths mentor",topic:"algebra",detail:"Can explain linear equations.",demo:true},
{id:"demo-request-science",kind:"request",owner:"Learner B",topic:"science",detail:"Would like help with density.",demo:true}],exchanges:[],notes:[],nextId:1};}

export function createDemoSessionState() {
 const demo = createSessionState();
 return {
  ...demo,
  entries: demo.entries.map((entry, index) => ({
   ...entry,
   ownerId: entry.owner === "Learner A" ? "demo-learner" : "demo-owner-" + index,
   status: "active",
   createdAt: "2026-12-03T00:00:00.000Z"
  })),
  exchanges: [], notes: [], emergent: [], emergentVersions: [], emergentVerifications: []
 };
}

export function makeC4POHandoffPayload(state,pendingContribution){
 const brief=makeC4POBrief(state);
 brief.pending_contribution=pendingContribution;
 return brief;
}
export function makeC4POBrief(state){return{
schema:"DINGOOS-COMMONGROUND-C4PO-HANDOFF-001",status:"DESIGN_BRIEF_FOR_REVIEW_NOT_EXECUTED",
deployment:{community:"education",priority:"knowledge",participation:"invitation"},
purpose:"Evaluate safe, useful knowledge-sharing workflows for an invited education cohort.",
baseline:"Chronological offers-and-requests board",candidate:"Exact-topic matching, bilateral human-approved exchanges, moderated knowledge notes and an emergent-development stream for spontaneous ideas and experiments.",
emergent_development:{
 principle:"Capture ideas when they arise; develop them collaboratively without losing authorship, original wording or revision history.",
 records:(state.emergent??[]).map(item=>({contribution_id:item.contribution_id,title:item.title,type:item.contribution_type,status:item.status,current_version:item.current_version,versions:(state.emergentVersions??[]).filter(v=>v.contribution_id===item.contribution_id).sort((a,b)=>a.version_number-b.version_number).map(v=>({version:v.version_number,contributor_id:v.contributor_id,content:v.content,change_note:v.change_note,provenance:v.provenance,sha256:v.content_sha256,c4po_brief_sha256:v.c4po_brief_sha256??null,created_at:v.created_at}))})),
 governance:["Human spontaneous contributions are labelled human_contribution.","AI outputs must be separate ai_proposal versions and may not overwrite human originals.","C4PO may analyse and synthesise but cannot self-approve.","C5PO verification must be independent and recorded separately from human approval.","Only educator/admin approval moves a contribution to approved status."]
},
constraints:["No learner profiling, sensitive-trait inference, social-worth score or opaque trust score.","No automatic commitments or contact disclosure.","Both participants must explicitly agree before an exchange is marked accepted.","No learner-identifiable data in reusable notes.","Original DingoOS/C4PO and Knowledge Snowflake sources remain outside this derived POC."],
measures:[{id:"request_fulfilment_rate",definition:"fulfilled eligible requests / eligible requests",direction:"maximize"},{id:"knowledge_reuse_count",definition:"notes reused in a later learning session",direction:"maximize"},{id:"repeat_exchange_rate",definition:"participants with a second completed exchange / participants with one completed exchange",direction:"maximize"},{id:"unresolved_safety_incidents",definition:"reported incidents not triaged within safeguarding SLA",direction:"minimize"}],
falsification_tests:["Compare topic matching with a chronological-board control using the same cohort and time window.","Reject the hypothesis if the pre-registered meaningful improvement is not achieved.","Audit every reported safety incident; never reward low reporting volume.","Blind-review knowledge notes for correctness, clarity and attribution."],
live_session_counts:{offers:state.entries.filter(x=>x.kind==="offer").length,requests:state.entries.filter(x=>x.kind==="request").length,proposed_exchanges:state.exchanges.filter(x=>x.status==="proposed").length,completed_exchanges:state.exchanges.filter(x=>x.status==="accepted").length,knowledge_notes:state.notes.length},
limitations:["This is a derived education POC, not a canonical C4PO invocation.","Production privacy, safeguarding, moderation, backup and independent assurance approvals remain separate release gates."]};}

const $=id=>document.getElementById(id);
const state={entries:[],exchanges:[],notes:[],emergent:[],emergentVersions:[],emergentVerifications:[]};
let client=null,session=null,profile=null,loading=false,demoMode=false;
const KNOWLEDGE_SEARCH_PAGE_SIZE=20;
let knowledgeSearchOffset=0,knowledgeSearchBusy=false,knowledgeSearchExhausted=false,knowledgeSearchQuery="";
function node(tag,cls,txt){const n=document.createElement(tag);if(cls)n.className=cls;if(txt!==undefined)n.textContent=txt;return n;}
function showMessage(id,message){const el=$(id);if(el)el.textContent=message;}
function download(name,data){const blob=new Blob([JSON.stringify(data,null,2)],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();URL.revokeObjectURL(url);}
async function buildC4POHandoff(pendingContribution){
 const brief=makeC4POHandoffPayload(state,pendingContribution);
 const briefJson=JSON.stringify(brief);
 const digest=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(briefJson));
 const briefHash=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,"0")).join("");
 return {briefJson,briefHash};
}
function niceDate(value){try{return new Intl.DateTimeFormat(undefined,{dateStyle:"medium",timeStyle:"short"}).format(new Date(value));}catch{return "";}}
function mapEntry(row){return{id:row.entry_id,ownerId:row.owner_id,owner:row.owner_alias,kind:row.kind,topic:row.topic,detail:row.detail,status:row.status,createdAt:row.created_at};}
async function loadState(){
 if(!client||!session||!profile||profile.status!=="active")return;
 loading=true;
 try{
  const [entries,exchanges,notes,emergent,versions,verifications]=await Promise.all([
   client.from("cg_entries").select("*").eq("status","active").order("created_at",{ascending:false}),
   client.from("cg_exchanges").select("*").order("created_at",{ascending:false}),
   client.from("cg_learning_notes").select("*").order("created_at",{ascending:false}),
   client.from("cg_emergent_contributions").select("*").neq("status","archived").order("updated_at",{ascending:false}),
   client.from("cg_emergent_versions").select("*").order("version_number",{ascending:false}),
   client.from("cg_emergent_verifications").select("*").order("created_at",{ascending:false})
  ]);
  for(const res of [entries,exchanges,notes,emergent,versions,verifications])if(res.error)throw res.error;
  state.entries=(entries.data??[]).map(mapEntry);
  state.exchanges=exchanges.data??[];
  state.notes=notes.data??[];
  state.emergent=emergent.data??[];
  state.emergentVersions=versions.data??[];
  state.emergentVerifications=verifications.data??[];
  render();
 }catch(error){showMessage("workspace-feedback","Unable to load shared CommonGround data: "+(error?.message??"database error"));}
 finally{loading=false;}
}
function renderList(id,items){
 const host=$(id);host.replaceChildren();
 if(!items.length){host.append(node("p","muted small","Nothing here yet."));return;}
 for(const x of items){
  const card=node("article","item","");card.append(node("strong","",x.topic),node("p","small",x.detail),node("p","small muted",x.owner+" · "+niceDate(x.createdAt)));
  if(x.ownerId===session?.user?.id){const b=node("button","secondary","Withdraw");b.type="button";b.onclick=async()=>{if(demoMode){state.entries=state.entries.filter(entry=>entry.id!==x.id);render();showMessage("workspace-feedback","Synthetic demo entry withdrawn locally; no live record changed.");return;}try{const {error}=await client.rpc("cg_withdraw_entry",{p_entry_id:x.id});if(error)throw error;await loadState();}catch(e){showMessage("workspace-feedback",e.message??"Could not withdraw entry.");}};card.append(b);}
  host.append(card);
 }
}
function renderMatches(){
 const host=$("matches-list");host.replaceChildren();
 const matches=findTopicMatches(state.entries);
 let shown=0;
 for(const m of matches){
  const existing=state.exchanges.find(x=>x.offer_id===m.offerId&&x.request_id===m.requestId);
  const mayPropose=session.user.id===m.offerOwnerId||session.user.id===m.requestOwnerId;
  if(!mayPropose||existing)continue;
  const o=state.entries.find(x=>x.id===m.offerId),r=state.entries.find(x=>x.id===m.requestId);
  const card=node("article","item","");
  card.append(node("strong","","Topic: "+m.topic),node("p","small",o.owner+" can help "+r.owner),node("p","small muted","Exact topic match. No automatic contact or commitment."));
  const b=node("button","",demoMode?"Propose local demo exchange":"Propose exchange");b.type="button";b.onclick=async()=>{b.disabled=true;if(demoMode){state.exchanges.push({exchange_id:"demo-exchange-"+(state.exchanges.length+1),offer_id:m.offerId,request_id:m.requestId,offer_owner_id:m.offerOwnerId,request_owner_id:m.requestOwnerId,proposed_by:session.user.id,status:"proposed",created_at:new Date().toISOString()});renderMatches();showMessage("workspace-feedback","Exchange proposal created in synthetic demo memory only.");return;}try{const {error}=await client.rpc("cg_propose_exchange",{p_offer_id:m.offerId,p_request_id:m.requestId});if(error)throw error;await loadState();}catch(e){showMessage("workspace-feedback",e.message??"Could not propose exchange.");b.disabled=false;}};
  card.append(b);host.append(card);shown++;
 }
 if(!shown)host.append(node("p","muted","No new matches available for your account yet."));
 const exchangeHost=$("exchanges-list");exchangeHost.replaceChildren();
 if(!state.exchanges.length)exchangeHost.append(node("p","muted small","No exchange proposals yet."));
 for(const ex of state.exchanges){
  const card=node("article","item","");
  const o=state.entries.find(x=>x.id===ex.offer_id),r=state.entries.find(x=>x.id===ex.request_id);
  const topic=o?.topic??r?.topic??"Knowledge exchange";
  card.append(node("strong","",topic+" · "+ex.status),node("p","small muted","Proposed "+niceDate(ex.created_at)));
  if(ex.status==="proposed"&&(demoMode||(session.user.id!==ex.proposed_by&&[ex.offer_owner_id,ex.request_owner_id].includes(session.user.id)))){
   const b=node("button","",demoMode?"Simulate second participant agreement":"Confirm mutual agreement");b.type="button";b.onclick=async()=>{b.disabled=true;if(demoMode){ex.status="accepted";renderMatches();renderNotes();showMessage("workspace-feedback","Second-participant agreement simulated locally. No real participant or database was involved.");return;}try{const {error}=await client.rpc("cg_confirm_exchange",{p_exchange_id:ex.exchange_id});if(error)throw error;await loadState();}catch(e){showMessage("workspace-feedback",e.message??"Could not confirm exchange.");b.disabled=false;}};
   card.append(b);
  }
  exchangeHost.append(card);
 }
}
function renderNotes(){
 const host=$("library-list");host.replaceChildren();
 if(!state.notes.length)host.append(node("p","muted small","No shared notes yet."));
 for(const n of state.notes){
  const card=node("article","item","");card.append(node("strong","",n.topic),node("p","small",n.content),node("p","small muted","Status: "+n.status+" · "+niceDate(n.created_at)));
  host.append(card);
 }
 const select=$("note-exchange");
 if(select){
  select.replaceChildren();
  const accepted=state.exchanges.filter(x=>x.status==="accepted"&&[x.offer_owner_id,x.request_owner_id].includes(session.user.id));
  select.append(new Option("Choose an agreed exchange",""));
  for(const ex of accepted){const offer=state.entries.find(x=>x.id===ex.offer_id),request=state.entries.find(x=>x.id===ex.request_id);select.append(new Option((offer?.topic??request?.topic??"Topic")+" · "+ex.exchange_id.slice(0,8),ex.exchange_id));}
  $("save-note-button").disabled=!accepted.length;
 }
 const moderation=$("moderation-list");
 if(moderation){
  moderation.replaceChildren();
  if(!["admin","educator"].includes(profile.role)){moderation.append(node("p","muted small","Educator moderation controls are restricted to authorised educators."));return;}
  const submitted=state.notes.filter(n=>n.status==="submitted");
  if(!submitted.length)moderation.append(node("p","muted small","No notes awaiting moderation."));
  for(const n of submitted){
   const card=node("article","item","");card.append(node("strong","",n.topic),node("p","small",n.content));
   const b=node("button","","Publish reviewed note");b.type="button";b.onclick=async()=>{b.disabled=true;try{const {error}=await client.rpc("cg_publish_learning_note",{p_note_id:n.note_id});if(error)throw error;await loadState();}catch(e){showMessage("note-feedback",e.message??"Publishing failed.");b.disabled=false;}};card.append(b);moderation.append(card);
  }
 }
}
function renderEmergent(){
 const host=$("emergent-list");host.replaceChildren();
 if(!state.emergent.length)host.append(node("p","muted small","No emergent contributions yet. Add an idea, question, discovery or experiment as it arises."));
 for(const item of state.emergent){
  const versions=state.emergentVersions.filter(v=>v.contribution_id===item.contribution_id).sort((a,b)=>b.version_number-a.version_number);
  const latest=versions[0];const card=node("article","item","");
  card.append(node("strong","",item.title+" · "+item.status),node("p","small muted",item.contribution_type+" · version "+item.current_version));
  if(latest){card.append(node("p","",latest.content),node("p","small muted","Latest contribution by "+(latest.contributor_id===session.user.id?"you":"a community contributor")+" · "+niceDate(latest.created_at)),node("p","small muted","Provenance: "+latest.provenance+" · content SHA-256 "+latest.content_sha256.slice(0,12)+"…"+(latest.c4po_brief_sha256?" · C4PO brief SHA-256 "+latest.c4po_brief_sha256.slice(0,12)+"…":"")));}
  const history=node("details","");const summary=node("summary","","Version history ("+versions.length+")");history.append(summary);
  for(const v of [...versions].reverse())history.append(node("p","small","v"+v.version_number+" · "+v.change_note+" · content "+v.content_sha256.slice(0,12)+"… · C4PO brief "+(v.c4po_brief_sha256?v.c4po_brief_sha256.slice(0,12)+"…":"MISSING")+" · "+niceDate(v.created_at)));
  card.append(history);
  const verificationRows=state.emergentVerifications.filter(v=>v.contribution_id===item.contribution_id);
  const passingVerification=verificationRows.find(v=>v.verified_version===item.current_version&&v.passed);
  for(const v of verificationRows)card.append(node("p","small muted","C5PO evidence · v"+v.verified_version+" · "+(v.passed?"PASS":"NOT VERIFIED")+" · "+niceDate(v.created_at)+" · evidence "+v.evidence_sha256.slice(0,12)+"… · "+v.notes));
  if(item.status!=="archived"){
   const controls=node("div","row","");
   if(item.creator_id===session.user.id||["admin","educator"].includes(profile.role)){
   const edit=node("button","secondary","Add development");
   edit.type="button";edit.onclick=async()=>{
    const content=window.prompt("Add a new version. The earlier version will be preserved.");
    if(!content||content.trim().length<10)return;
    const note=window.prompt("What changed?");
    if(!note||note.trim().length<3)return;
    edit.disabled=true;
    try{
     const {briefJson,briefHash}=await buildC4POHandoff({
      contribution_id:item.contribution_id,title:item.title,type:item.contribution_type,
      version:item.current_version+1,content:content.trim(),change_note:note.trim()
     });
     if(demoMode){const digest=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(content.trim()));const contentHash=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,"0")).join("");item.current_version+=1;state.emergentVersions.unshift({contribution_id:item.contribution_id,version_number:item.current_version,contributor_id:session.user.id,content:content.trim(),change_note:note.trim(),provenance:"human_contribution",content_sha256:contentHash,c4po_brief_sha256:briefHash,c4po_brief_json:briefJson,created_at:new Date().toISOString()});showMessage("emergent-feedback","New synthetic version preserved in demo memory only.");renderEmergent();return;}
     const {error}=await client.rpc("cg_add_emergent_version",{
      p_contribution_id:item.contribution_id,p_content:content.trim(),p_change_note:note.trim(),
      p_c4po_brief_json:briefJson,p_c4po_brief_sha256:briefHash
     });
     if(error)throw error;
     showMessage("emergent-feedback","Version saved with C4PO handoff snapshot SHA-256 "+briefHash.slice(0,16)+"…");
     await loadState();
    }catch(e){showMessage("emergent-feedback",e.message??"Could not add version.");edit.disabled=false;}
   };
   controls.append(edit);
   }
   if(item.creator_id===session.user.id&&item.status==="proposed"){
    const develop=node("button","secondary","Start developing");develop.type="button";develop.onclick=()=>transitionEmergent(item,"developing");controls.append(develop);
   }
   if(item.creator_id===session.user.id&&["proposed","developing"].includes(item.status)){
    const review=node("button","secondary","Request review");review.type="button";review.onclick=()=>transitionEmergent(item,"review");controls.append(review);
   }
   if(profile.role==="verifier_c5po"&&item.status==="review"&&latest&&latest.contributor_id!==session.user.id&&!verificationRows.some(v=>v.verified_version===item.current_version&&v.verifier_id===session.user.id)){
    const recordVerification=async passed=>{
     const notes=window.prompt("Record independent verification findings and evidence (minimum 3 characters).");
     if(!notes||notes.trim().length<3)return;
     controls.querySelectorAll("button").forEach(b=>b.disabled=true);
     try{
      const {error}=await client.rpc("cg_record_emergent_c5po_verification",{p_contribution_id:item.contribution_id,p_passed:passed,p_evidence_sha256:latest.content_sha256,p_notes:notes.trim()});
      if(error)throw error;
      showMessage("emergent-feedback","C5PO "+(passed?"PASS":"FAIL")+" evidence recorded against version "+item.current_version+". Human approval remains separate.");
      await loadState();
     }catch(e){showMessage("emergent-feedback",e.message??"C5PO verification failed.");controls.querySelectorAll("button").forEach(b=>b.disabled=false);}
    };
    const pass=node("button","secondary","Record C5PO PASS");pass.type="button";pass.onclick=()=>recordVerification(true);
    const fail=node("button","secondary","Record C5PO FAIL");fail.type="button";fail.onclick=()=>recordVerification(false);
    controls.append(pass,fail);
   }
   if(["admin","educator"].includes(profile.role)&&item.status==="review"){
    const approve=node("button","",passingVerification?"Approve verified version":"Awaiting C5PO verification");approve.type="button";approve.disabled=!passingVerification;approve.onclick=()=>transitionEmergent(item,"approved");controls.append(approve);
   }
   if(["admin","educator"].includes(profile.role)&&["approved","published"].includes(item.status)&&item.canonical_item_id){
    card.append(node("p","small muted","Canonical TAAP item: "+item.canonical_item_id+(item.status==="published"?" · published":" · prepared for publication")));
   }
   if(["admin","educator"].includes(profile.role)&&item.status==="approved"){
    card.append(node("p","small muted","Canonical release is disabled in this POC build. This approved contribution remains in CommonGround until the trusted Snowflake writer, projection rebuild and separate human publication gate are deployed and verified."));
   }
   if(item.status==="published"&&item.canonical_item_id){
    card.append(node("p","small muted","Legacy publication record detected. This UI does not modify or re-finalise it; reconcile against the canonical Snowflake object/version before any further release action."));
   }
   card.append(controls);
  }
  host.append(card);
 }
}
async function transitionEmergent(item,status){
 const reason=window.prompt("Record the reason for this status change (minimum 5 characters).");
 if(!reason||reason.trim().length<5)return;
 try{if(demoMode){item.status=status;renderEmergent();showMessage("emergent-feedback","Status changed in synthetic demo memory only; no governance record was written.");return;}const {error}=await client.rpc("cg_transition_emergent_contribution",{p_contribution_id:item.contribution_id,p_status:status,p_reason:reason});if(error)throw error;await loadState();}
 catch(e){showMessage("emergent-feedback",e.message??"Status transition failed.");}
}
async function createEmergent(){
 const title=$("emergent-title").value.trim(),type=$("emergent-type").value,content=$("emergent-content").value.trim();
 if(title.length<3||content.length<10){showMessage("emergent-feedback","Add a title and at least 10 characters of context.");return;}
 try{
  const {briefJson,briefHash}=await buildC4POHandoff({title,type,content,version:1,change_note:"Original spontaneous contribution"});
  if(demoMode){const digest=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(content));const contentHash=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,"0")).join("");const id="demo-contribution-"+(state.emergent.length+1);state.emergent.unshift({contribution_id:id,title,contribution_type:type,status:"proposed",current_version:1,creator_id:session.user.id});state.emergentVersions.unshift({contribution_id:id,version_number:1,contributor_id:session.user.id,content,change_note:"Original synthetic demo contribution",provenance:"human_contribution",content_sha256:contentHash,c4po_brief_sha256:briefHash,c4po_brief_json:briefJson,created_at:new Date().toISOString()});$("emergent-title").value="";$("emergent-content").value="";showMessage("emergent-feedback","Synthetic contribution captured locally with a demo C4PO handoff hash. No live C4PO call or database write occurred.");renderEmergent();tab("emergent");return;}
  const {error}=await client.rpc("cg_create_emergent_contribution_with_brief",{p_title:title,p_type:type,p_content:content,p_c4po_brief_json:briefJson,p_c4po_brief_sha256:briefHash});
  if(error)throw error;
  $("emergent-title").value="";$("emergent-content").value="";
  showMessage("emergent-feedback","Captured with exact C4PO design-brief SHA-256 "+briefHash.slice(0,16)+"…. This is a design handoff, not a live C4PO execution or verified knowledge.");
  await loadState();tab("emergent");
 }catch(e){showMessage("emergent-feedback",e.message??"Could not capture the contribution.");}
}

function renderAssurance(){
 const host=$("assurance-criteria");if(!host)return;
 host.replaceChildren();
 for(const c of (window.__cgAssuranceResult?.criteria??ASSURANCE_CRITERIA.map(([id,label,description])=>({id,label,description,status:"BLOCKED",detail:"No admissible metric supplied; NOT RUN is not PASS."})))){
  const card=node("article","item","");
  const heading=node("div","row","");heading.append(node("strong","",c.label),node("span","pill",c.status));
  card.append(heading,node("p","small muted",c.description),node("p","small",c.detail??""));
  host.append(card);
 }
 const summary=$("assurance-summary");
 if(summary){
  const result=window.__cgAssuranceResult;
  summary.textContent=result?("Assessment: "+result.status+" · "+result.criteria.filter(x=>x.status==="PASS").length+" PASS · "+result.criteria.filter(x=>x.status==="FAIL").length+" FAIL · "+result.criteria.filter(x=>x.status==="BLOCKED").length+" BLOCKED. No release approval is granted."):
   "Not evaluated. All 12 criteria remain BLOCKED until admissible evidence is supplied.";
 }
}
function evaluateAssuranceInput(){
 try{
  const raw=$("assurance-metrics").value.trim()||"{}";
  const metrics=JSON.parse(raw);
  if(!metrics||typeof metrics!=="object"||Array.isArray(metrics))throw new Error("Supply a JSON object keyed by criterion ID.");
  window.__cgAssuranceResult=evaluateAssuranceMetrics(metrics);
  renderAssurance();
  showMessage("assurance-feedback","Assessment calculated in this browser session only. It has not been written to Supabase or Knowledge Snowflake.");
 }catch(error){showMessage("assurance-feedback","Cannot evaluate evidence: "+error.message);}
}
function validateAssuranceEvidenceInput(){
 try{
  const record=JSON.parse($("assurance-record").value||"{}");
  const result=validateAssuranceEvidence(record);
  showMessage("assurance-record-feedback",result.status+(result.errors.length?": "+result.errors.join(" "):". Classification validated; no evidence promotion or persistence performed."));
 }catch(error){showMessage("assurance-record-feedback","Cannot validate evidence record: "+error.message);}
}
function exportAssuranceReport(){
 const result=window.__cgAssuranceResult??evaluateAssuranceMetrics({});
 download("dingoos-assurance-report.json",{...result,created_at:new Date().toISOString(),
  scope:"CommonGround authenticated workspace; browser-local assessment",
  limitations:["Metrics are supplied by the operator and have not been independently authenticated.","This report is not persisted to Supabase or Knowledge Snowflake.","PASS is not production release approval."]});
}
function render(){
 renderList("offers-list",state.entries.filter(x=>x.kind==="offer"));
 renderList("requests-list",state.entries.filter(x=>x.kind==="request"));
 $("exchange-count").textContent=state.exchanges.filter(x=>x.status==="accepted").length;
 $("library-count").textContent=state.notes.filter(x=>x.status==="published").length;
 renderMatches();renderNotes();renderEmergent();renderAssurance();
}
function tab(name){
 for(const x of ["board","matches","library","emergent","assurance"]){
  $(x+"-view").classList.toggle("hidden",x!==name);
  const b=document.querySelector('[data-tab="'+x+'"]');
  b.setAttribute("aria-pressed",String(x===name));b.classList.toggle("secondary",x!==name);
 }
}
async function showAccessState(){
 try{
  client=client??await getSupabase();
  const {data:{session:activeSession},error}=await client.auth.getSession();
  if(error)throw error;
  session=activeSession;
  const inviteToken=new URLSearchParams(window.location.search).get("cg_invite");
  $("invite-panel").classList.toggle("hidden",!!session);
  $("consent-panel").classList.add("hidden");$("pending-panel").classList.add("hidden");$("workspace").classList.add("hidden");
  if(!session)return;
  const {data:row,error:profileError}=await client.from("cg_profiles").select("role,status").eq("user_id",session.user.id).maybeSingle();
  if(profileError)throw profileError;
  profile=row;
  if(profile?.status==="active"){
   $("workspace").classList.remove("hidden");
   $("session-identity").textContent=session.user.email+" · "+profile.role;
   $("admin-invite-panel").classList.toggle("hidden",profile.role!=="admin");
   window.history.replaceState({},document.title,window.location.pathname);
   await loadState();
  }else if(inviteToken){
   $("consent-panel").classList.remove("hidden");
  }else{
   $("pending-panel").classList.remove("hidden");
  }
 }catch(error){
  $("invite-panel").classList.remove("hidden");
  showMessage("invite-feedback","Unable to verify access. "+(error?.message??"Contact your coordinator."));
 }
}
async function signIn(){
 const email=$("login-email").value.trim().toLowerCase();
 if(!email||!email.includes("@")){showMessage("invite-feedback","Enter your invited email address.");return;}
 try{
  client=client??await getSupabase();
  const {error}=await client.auth.signInWithOtp({email,options:{shouldCreateUser:false,emailRedirectTo:window.location.href.split("?")[0] }});
  if(error)throw error;
  showMessage("invite-feedback","Secure sign-in email sent. Open it in this browser to continue.");
 }catch(error){showMessage("invite-feedback",error?.message??"Sign-in could not be started.");}
}
async function acceptInvitation(){
 const token=new URLSearchParams(window.location.search).get("cg_invite");
 if(!token){showMessage("consent-feedback","Invitation token is missing. Reopen the invitation email.");return;}
 if(!$("consent-check").checked){showMessage("consent-feedback","Read and accept the approved privacy notice and community terms.");return;}
 try{
  await invokeTAAP({action:"redeem_invitation",token,consent:true,consentVersion:CONSENT_VERSION});
  showMessage("consent-feedback","Invitation accepted. Loading CommonGround.");
  await showAccessState();
 }catch(error){showMessage("consent-feedback",error?.message??"Invitation could not be redeemed. Privacy approval or invitation configuration may be outstanding.");}
}
async function signOut(){
 try{client=client??await getSupabase();const {error}=await client.auth.signOut();if(error)throw error;session=null;profile=null;state.entries=[];state.exchanges=[];state.notes=[];state.emergent=[];state.emergentVersions=[];await showAccessState();}
 catch(error){showMessage("workspace-feedback",error?.message??"Sign out failed.");}
}
async function publish(){
 const owner=$("alias").value.trim(),topic=$("topic").value.trim(),detail=$("detail").value.trim(),kind=$("kind").value;
 if(!owner||!topic||!detail){showMessage("publish-feedback","Add an alias, topic and short description.");return;}
 if(owner.length>32||topic.length>60||detail.length>500){showMessage("publish-feedback","Please shorten the alias, topic or description.");return;}
 try{
  if(demoMode){state.entries.unshift({id:"demo-entry-"+(state.entries.length+1),ownerId:session.user.id,owner,kind,topic,detail,status:"active",createdAt:new Date().toISOString(),demo:true});$("detail").value="";showMessage("publish-feedback","Entry added to synthetic demo memory only; no live record was written.");render();tab("board");return;}
  const {error}=await client.from("cg_entries").insert({owner_id:session.user.id,owner_alias:owner,kind,topic,detail});
  if(error)throw error;
  $("detail").value="";showMessage("publish-feedback","Saved to the shared CommonGround database.");await loadState();tab("board");
 }catch(error){showMessage("publish-feedback",error?.message??"The entry could not be saved.");}
}
async function sendInvitation(){
 const email=$("invite-email").value.trim().toLowerCase(),role=$("invite-role").value;
 if(!email||!email.includes("@")){showMessage("invite-admin-feedback","Enter a valid email address.");return;}
 try{
  const {data,error}=await client.functions.invoke("taap-user-gateway",{body:{action:"invite",email,assignedRole:role}});
  if(error)throw error;
  $("invite-email").value="";
  showMessage("invite-admin-feedback",data?.message??"Invitation request submitted.");
 }catch(error){showMessage("invite-admin-feedback",error?.message??"Invitation failed. Admin MFA (AAL2), Edge Function deployment and DINGOOS_APP_ORIGIN must be configured.");}
}
async function saveNote(){
 const exchangeId=$("note-exchange").value,topic=$("note-topic").value.trim(),content=$("knowledge-note").value.trim();
 if(!exchangeId||!topic||!content){showMessage("note-feedback","Choose an agreed exchange and add a topic and note.");return;}
 if(topic.length>60||content.length>1000){showMessage("note-feedback","Please shorten the topic or note.");return;}
 try{
  if(demoMode){state.notes.unshift({note_id:"demo-note-"+(state.notes.length+1),exchange_id:exchangeId,contributor_id:session.user.id,topic,content,status:"submitted",created_at:new Date().toISOString()});$("knowledge-note").value="";showMessage("note-feedback","Synthetic learning note saved locally for demonstration; no shared database write occurred.");renderNotes();return;}
  const {error}=await client.from("cg_learning_notes").insert({exchange_id:exchangeId,contributor_id:session.user.id,topic,content,status:"submitted"});
  if(error)throw error;
  $("knowledge-note").value="";showMessage("note-feedback","Note submitted for educator review.");await loadState();
 }catch(error){showMessage("note-feedback",error?.message??"Note could not be saved.");}
}

function renderKnowledgeSearchResult(record) {
 const card=node("article","item","");
 card.append(node("strong","",record.title));
 const meta=node("p","small muted","");
 meta.textContent="Classification: "+record.classification+" · Origin: "+record.origin+" · Published: "+(record.createdAt?niceDate(record.createdAt):"date unavailable");
 card.append(meta);
 if(record.body)card.append(node("p","small",record.body.length>520?record.body.slice(0,520)+"…":record.body));
 card.append(node("p","small","Canonical Knowledge Snowflake pointer: "+record.snowflakeObjectId+" @ version "+record.snowflakeObjectVersion));
 card.append(node("p","small muted","CommonGround catalogue projection: "+record.itemId+" · projection version "+record.projectionVersion));
 card.append(node("p","small muted","Projection content SHA-256: "+record.projectionSha256+" (not asserted to be the canonical Snowflake blob digest)"));
 return card;
}

async function searchKnowledge({reset=false}={}) {
 const form=$("knowledge-search-form"), queryInput=$("knowledge-search-query"), results=$("knowledge-search-results");
 const searchButton=$("knowledge-search-button"), moreButton=$("knowledge-search-more");
 if(!form||!queryInput||!results||!searchButton||!moreButton)return;
 if(demoMode){showMessage("knowledge-search-status","Synthetic demo mode: live Encyclopaedia search is disabled. No fixture is presented as canonical Knowledge Snowflake content.");return;}
 if(knowledgeSearchBusy||(knowledgeSearchExhausted&&!reset))return;
 if(!client||!session||profile?.status!=="active"){
  showMessage("knowledge-search-status","Sign in with an active CommonGround invitation to search published knowledge.");
  return;
 }
 if(reset){
  knowledgeSearchQuery=queryInput.value.trim();
  knowledgeSearchOffset=0;
  knowledgeSearchExhausted=false;
  results.replaceChildren();
 }
 knowledgeSearchBusy=true;
 searchButton.disabled=true;
 moreButton.disabled=true;
 try{
  const {data,error}=await client.rpc("cg_encyclopaedia_search_snowflake",
   buildKnowledgeSearchParams(knowledgeSearchQuery,KNOWLEDGE_SEARCH_PAGE_SIZE,knowledgeSearchOffset));
  if(error)throw error;
  const rows=Array.isArray(data)?data:[];
  const mapped=mapKnowledgeSearchRows(rows);
  for(const record of mapped.results)results.append(renderKnowledgeSearchResult(record));
  knowledgeSearchOffset=nextSearchOffset(knowledgeSearchOffset,rows);
  knowledgeSearchExhausted=!searchHasMore(rows,KNOWLEDGE_SEARCH_PAGE_SIZE);
  if(rows.length===0&&knowledgeSearchOffset===0){
   showMessage("knowledge-search-status","No published, Snowflake-linked knowledge records match this search. Drafts and unverified proposals are intentionally excluded.");
  }else{
   let message="Loaded "+mapped.results.length+" provenance-complete result"+(mapped.results.length===1?"":"s")+".";
   if(mapped.rejected)message+=" Withheld "+mapped.rejected+" row(s) with incomplete source pointers or invalid projection digests.";
   if(!knowledgeSearchExhausted)message+=" More results are available.";
   showMessage("knowledge-search-status",message);
  }
  moreButton.classList.toggle("hidden",knowledgeSearchExhausted||rows.length===0);
 }catch(error){
  showMessage("knowledge-search-status","Knowledge search unavailable: "+(error?.message??"database request failed"));
  moreButton.classList.add("hidden");
 }finally{
  knowledgeSearchBusy=false;
  searchButton.disabled=false;
  moreButton.disabled=false;
 }
}

function startSyntheticDemo() {
 demoMode = true;
 client = null;
 session = { user: { id: "demo-learner", email: "demo@example.invalid" } };
 profile = { role: "participant", status: "active" };
 const demo = createDemoSessionState();
 Object.assign(state, demo);
 $("invite-panel").classList.add("hidden");
 $("consent-panel").classList.add("hidden");
 $("pending-panel").classList.add("hidden");
 $("workspace").classList.remove("hidden");
 $("admin-invite-panel").classList.add("hidden");
 $("session-identity").textContent = "SYNTHETIC DEMO · local only";
 $("logout-button").textContent = "Exit demo";
 $("logout-button").onclick = () => { window.location.href = window.location.pathname; };
 render();
 showMessage("workspace-feedback","DEMO MODE — all entries, exchanges and notes are synthetic and held in this page only. No Supabase reads or writes occur. Live Encyclopaedia search remains disabled.");
 showMessage("knowledge-search-status","Synthetic demo mode: live Encyclopaedia search is disabled. No fixture is presented as canonical Knowledge Snowflake content.");
}

function init(){
 const marker=window.location.pathname.lastIndexOf("/commonground-app");
 const studyBuddyLink=$("study-buddy-link");if(studyBuddyLink)studyBuddyLink.href=marker>=0?window.location.pathname.slice(0,marker+"/commonground-app".length)+"/study-buddy/":"../study-buddy/";
 const encyclopaediaLink=$("encyclopaedia-link");if(encyclopaediaLink)encyclopaediaLink.href=marker>=0?window.location.pathname.slice(0,marker+"/commonground-app".length)+"/encyclopaedia/":"../encyclopaedia/";
 $("join-button").onclick=signIn;$("login-email").onkeydown=e=>{if(e.key==="Enter")signIn();};
 $("accept-invitation").onclick=acceptInvitation;$("logout-button").onclick=signOut;
 $("publish-button").onclick=publish;$("refresh-button").onclick=loadState;$("save-note-button").onclick=saveNote;
 $("knowledge-search-form").addEventListener("submit",event=>{event.preventDefault();void searchKnowledge({reset:true});});
 $("knowledge-search-more").onclick=()=>void searchKnowledge();
 $("send-invite-button").onclick=sendInvitation;$("emergent-create-button").onclick=createEmergent;$("assurance-evaluate-button").onclick=evaluateAssuranceInput;$("assurance-export-button").onclick=exportAssuranceReport;$("assurance-record-validate-button").onclick=validateAssuranceEvidenceInput;
 document.querySelectorAll("[data-tab]").forEach(b=>b.onclick=()=>tab(b.dataset.tab));
 $("handoff-button").onclick=()=>{download("commonground-c4po-design-brief.json",makeC4POBrief(state));showMessage("handoff-status","Design brief exported with emergent-development versions and provenance; no live C4PO call was made.");};
 $("approve-export").onchange=()=>$("export-button").disabled=!$("approve-export").checked;
 $("export-button").onclick=()=>{if(!$("approve-export").checked)return;download("commonground-session-export.json",{schema:"DINGOOS-COMMONGROUND-SESSION-001",status:"USER_APPROVED_LOCAL_EXPORT",exported_at:new Date().toISOString(),deployment:{community:"education",priority:"knowledge",participation:"invitation"},entries:state.entries,exchanges:state.exchanges,knowledge_notes:state.notes,limitations:["Export includes only data visible to this authenticated user.","No learner profiling or inferred trust scores.","Export must be handled under the approved privacy and retention policy."]});showMessage("export-status","Approved local export prepared; no data uploaded.");};
 const demoRequested=new URLSearchParams(window.location.search).get("demo")==="1";if(demoRequested)startSyntheticDemo();else{client=null;showAccessState();}
}
if(typeof document!=="undefined")init();
