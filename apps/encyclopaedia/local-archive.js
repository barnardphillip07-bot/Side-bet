const health=document.getElementById("health");
const status=document.getElementById("status");
const form=document.getElementById("search-form");
const query=document.getElementById("query");
const results=document.getElementById("results");

function node(tag,cls,text){
 const el=document.createElement(tag);
 if(cls)el.className=cls;
 if(text!==undefined)el.textContent=text;
 return el;
}
async function getJson(url){
 const response=await fetch(url,{headers:{Accept:"application/json"},cache:"no-store"});
 const body=await response.json();
 if(!response.ok)throw new Error(body.error||("HTTP "+response.status));
 return body;
}
function render(record){
 const card=node("article","entry");
 const heading=node("h2","",record.title||record.kind);
 const meta=node("div","meta");
 for(const label of [record.kind,record.classification,"Version "+record.version])
  meta.append(node("span","tag",label));
 const preview=node("p","preview",record.preview||"");
 const hash=node("p","hash","SHA-256: "+record.plaintext_sha256);
 const details=node("button","","Inspect exact record");
 const detail=node("pre","hidden","Loading…");
 details.addEventListener("click",async()=>{
  const open=!detail.classList.contains("hidden");
  if(open){detail.classList.add("hidden");details.textContent="Inspect exact record";return;}
  detail.classList.remove("hidden");details.textContent="Hide exact record";
  try{
   const data=await getJson("/api/entry?object_id="+encodeURIComponent(record.object_id)+"&version="+record.version);
   detail.textContent=JSON.stringify(data,null,2);
  }catch(error){detail.textContent="Unable to read record: "+error.message;}
 });
 card.append(heading,meta,preview,hash,details,detail);
 return card;
}
async function search(){
 status.textContent="Searching the recovered archive…";
 results.replaceChildren();
 try{
  const data=await getJson("/api/search?q="+encodeURIComponent(query.value.trim()));
  for(const record of data.results)results.append(render(record));
  status.textContent=data.results.length
   ? "Showing "+data.results.length+" unprotected catalogued object(s)."
   : "No catalogued objects match this search.";
 }catch(error){
  status.textContent="Local archive service unavailable: "+error.message+". Start the local read-only server using the README instructions.";
 }
}
form.addEventListener("submit",event=>{event.preventDefault();void search();});
async function init(){
 try{
  const data=await getJson("/api/health");
  const scan=data.storage_scan;
  health.textContent="Archive SHA-256 "+data.archive_sha256+" · "+data.catalogued_objects+" catalogued objects · audit "+(data.audit_chain.passed?"PASS":"FAIL")+" · dependencies "+(data.dependency_integrity.passed?"PASS":"FAIL")+" · "+scan.orphan_blobs+" orphan blobs preserved";
  if(scan.orphan_blobs)health.textContent+=" — orphan blobs are not indexed or repaired.";
  await search();
 }catch(error){
  health.textContent="Local archive service not running. This browser is intentionally unavailable on the public static preview.";
  status.textContent="Start the local read-only server using the README instructions.";
 }
}
void init();
