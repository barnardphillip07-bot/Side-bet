const health=document.getElementById("health");
const status=document.getElementById("status");
const form=document.getElementById("search-form");
const query=document.getElementById("query");
const results=document.getElementById("results");
const more=document.getElementById("more");
const PAGE_SIZE=20;
let offset=0,busy=false;
function node(tag,cls,text){const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el;}
async function getJson(url){const r=await fetch(url,{headers:{Accept:"application/json"},cache:"no-store"});const b=await r.json();if(!r.ok)throw new Error(b.error||("HTTP "+r.status));return b;}
function render(record){
 const card=node("article","entry"),heading=node("h2","",record.title||record.kind),meta=node("div","meta");
 for(const label of [record.kind,record.classification,"Version "+record.version,"Score "+record.score])meta.append(node("span","tag",label));
 const preview=node("p","preview",record.preview||""),reasons=node("p","muted","Ranking: "+(record.match_reasons||[]).join(", ")),hash=node("p","hash","SHA-256: "+record.plaintext_sha256),details=node("button","","Inspect exact record"),detail=node("pre","hidden","Loading…");
 details.addEventListener("click",async()=>{const open=!detail.classList.contains("hidden");if(open){detail.classList.add("hidden");details.textContent="Inspect exact record";return;}detail.classList.remove("hidden");details.textContent="Hide exact record";try{const d=await getJson("/api/entry?object_id="+encodeURIComponent(record.object_id)+"&version="+record.version);detail.textContent=JSON.stringify(d,null,2);}catch(e){detail.textContent="Unable to read record: "+e.message;}});
 card.append(heading,meta,preview,reasons,hash,details,detail);return card;
}
async function search(reset=false){
 if(busy)return;if(reset){offset=0;results.replaceChildren();}
 busy=true;more.disabled=true;status.textContent="Searching the recovered archive with deterministic ranking…";
 try{const p=new URLSearchParams({q:query.value.trim(),offset:String(offset),limit:String(PAGE_SIZE)}),d=await getJson("/api/search?"+p.toString());for(const r of d.results)results.append(render(r));offset+=d.results.length;status.textContent=d.total?"Showing "+offset+" of "+d.total+" matching catalogued object versions.":"No catalogued object versions match this search.";more.classList.toggle("hidden",!d.has_more);}
 catch(e){status.textContent="Local archive service unavailable: "+e.message+". Start the local read-only server using the README instructions.";more.classList.add("hidden");}
 finally{busy=false;more.disabled=false;}
}
form.addEventListener("submit",e=>{e.preventDefault();void search(true);});more.addEventListener("click",()=>void search());
async function init(){try{const d=await getJson("/api/health"),s=d.storage_scan;health.textContent="Archive SHA-256 "+d.archive_sha256+" · "+d.catalogued_objects+" catalogued objects · audit "+(d.audit_chain.passed?"PASS":"FAIL")+" · dependencies "+(d.dependency_integrity.passed?"PASS":"FAIL")+" · "+s.orphan_blobs+" orphan blobs preserved";if(s.orphan_blobs)health.textContent+=" — orphan blobs are not indexed or repaired.";await search(true);}catch(e){health.textContent="Local archive service not running. This browser is intentionally unavailable on the public static preview.";status.textContent="Start the local read-only server using the README instructions.";}}
void init();
