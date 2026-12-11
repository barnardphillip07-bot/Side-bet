#!/usr/bin/env node
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";

const VALID_ARMS=new Set(["study_buddy","active_control"]);
const VALID_TIMES=new Set(["pre","post","day7","day28"]);
const VALID_FORMS=new Set(["A","B","C"]);

export function validateRows(rows){
 const errors=[];
 const seen=new Set();
 for(let i=0;i<rows.length;i++){
  const r=rows[i], line=i+1;
  if(!r||typeof r!=="object"){errors.push(`line ${line}: row must be an object`);continue;}
  for(const key of ["participant_code","arm","timepoint","form","item_id","score","max_score","assessor_code","blinded_score","synthetic"])
   if(!(key in r)) errors.push(`line ${line}: missing ${key}`);
  if(typeof r.participant_code!=="string"||!/^P-[A-Z0-9]{6,12}$/.test(r.participant_code)) errors.push(`line ${line}: participant_code must be a random P- code`);
  if(!VALID_ARMS.has(r.arm)) errors.push(`line ${line}: invalid arm`);
  if(!VALID_TIMES.has(r.timepoint)) errors.push(`line ${line}: invalid timepoint`);
  if(!VALID_FORMS.has(r.form)) errors.push(`line ${line}: invalid form`);
  if(typeof r.item_id!=="string"||!r.item_id) errors.push(`line ${line}: invalid item_id`);
  if(!Number.isFinite(r.score)||!Number.isFinite(r.max_score)||r.max_score<=0||r.score<0||r.score>r.max_score) errors.push(`line ${line}: score must be between 0 and max_score`);
  if(typeof r.assessor_code!=="string"||!r.assessor_code) errors.push(`line ${line}: assessor_code required`);
  if(typeof r.blinded_score!=="boolean") errors.push(`line ${line}: blinded_score must be boolean`);
  if(typeof r.synthetic!=="boolean") errors.push(`line ${line}: synthetic must be boolean`);
  const key=[r.participant_code,r.timepoint,r.item_id].join("|");
  if(seen.has(key)) errors.push(`line ${line}: duplicate participant/timepoint/item`);
  seen.add(key);
 }
 return errors;
}

export function analyze(rows){
 const errors=validateRows(rows);
 if(errors.length) throw new Error(errors.join("\n"));
 const participants=new Map();
 for(const r of rows){
  const key=r.participant_code+"|"+r.timepoint;
  if(!participants.has(key)) participants.set(key,{participant_code:r.participant_code,arm:r.arm,timepoint:r.timepoint,score:0,max_score:0,items:0,all_blinded:true,synthetic:r.synthetic});
  const p=participants.get(key);
  if(p.arm!==r.arm||p.synthetic!==r.synthetic) throw new Error("Participant arm/synthetic flag changed across rows.");
  p.score+=r.score;p.max_score+=r.max_score;p.items++;p.all_blinded&&=r.blinded_score;
 }
 const records=[...participants.values()].map(p=>({...p,percent:100*p.score/p.max_score}));
 const byPerson=new Map();
 for(const r of records){
  if(!byPerson.has(r.participant_code)) byPerson.set(r.participant_code,{arm:r.arm,synthetic:r.synthetic,byTime:{}});
  const person=byPerson.get(r.participant_code);
  if(person.arm!==r.arm||person.synthetic!==r.synthetic) throw new Error("Participant arm/synthetic flag changed across timepoints.");
  person.byTime[r.timepoint]=r.percent;
 }
 const outcomes=[];
 for(const endpoint of ["post","day7","day28"]){
  const changes={study_buddy:[],active_control:[]};
  for(const p of byPerson.values()){
   if(Number.isFinite(p.byTime.pre)&&Number.isFinite(p.byTime[endpoint])) changes[p.arm].push(p.byTime[endpoint]-p.byTime.pre);
  }
  const a=stats(changes.study_buddy),b=stats(changes.active_control);
  const diff=a.mean-b.mean;
  const se=Math.sqrt((a.sd*a.sd/a.n)+(b.sd*b.sd/b.n));
  outcomes.push({endpoint,study_buddy:a,active_control:b,difference_in_change_percentage_points:diff,approx_95_ci:se>0?[diff-1.96*se,diff+1.96*se]:[diff,diff],interpretation:"descriptive pilot estimate; approximate Welch interval, not confirmatory inference"});
 }
 return {benchmark_id:"DINGOOS-EDU-001",version:"1.0.0",participant_timepoints:records.length,participants:byPerson.size,synthetic_only:records.every(r=>r.synthetic),all_constructed_response_scores_blinded:records.every(r=>r.all_blinded),outcomes,warning:"No causal or efficacy claim is warranted from software tests or synthetic data. Confirmatory analysis requires a pre-registered model and independent statistical review."};
}
function stats(xs){const n=xs.length,mean=n?xs.reduce((s,x)=>s+x,0)/n:NaN,sd=n>1?Math.sqrt(xs.reduce((s,x)=>s+(x-mean)**2,0)/(n-1)):NaN;return {n,mean:Number.isFinite(mean)?mean:null,sd:Number.isFinite(sd)?sd:null};}

async function main(){
 const path=process.argv[2];if(!path)throw new Error("Usage: node analyze.mjs <responses.jsonl>");
 const content=await readFile(resolve(path),"utf8");
 const rows=content.split(/\r?\n/).filter(Boolean).map((line,i)=>{try{return JSON.parse(line)}catch{throw new Error("Invalid JSON on line "+(i+1));}});
 process.stdout.write(JSON.stringify(analyze(rows),null,2)+"\n");
}
if(process.argv[1]&&fileURLToPath(import.meta.url)===resolve(process.argv[1])) main().catch(e=>{process.stderr.write(e.message+"\n");process.exitCode=1;});
