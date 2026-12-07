#!/usr/bin/env node
import { readFile, mkdir, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { execFileSync } from "node:child_process";
import { solveLinearEquation } from "../../apps/study-buddy/solver.js";

const HERE = dirname(fileURLToPath(import.meta.url));
const TASK_PATH = resolve(HERE, "tasks.v1.json");
const DEFAULT_SYSTEM = "Solve the given one-variable linear equation. Return exactly one JSON object and no other text, in this format: {\"answer\":\"<exact number or fraction>\"}. Do not use tools. If the answer is fractional, use a/b form.";

export function parseAnswer(raw) {
  if (typeof raw !== "string" || !raw.trim()) return null;
  const text = raw.trim();
  try {
    const parsed = JSON.parse(text);
    if (parsed && typeof parsed.answer === "string") return numeric(parsed.answer);
    if (parsed && typeof parsed.answer === "number") return parsed.answer;
  } catch {}
  const jsonMatch = text.match(/\{[\s\S]*?\}/);
  if (jsonMatch) {
    try {
      const parsed = JSON.parse(jsonMatch[0]);
      if (parsed && (typeof parsed.answer === "string" || typeof parsed.answer === "number")) return numeric(parsed.answer);
    } catch {}
  }
  const xMatch = [...text.matchAll(/\bx\s*=\s*(-?\d+(?:\.\d+)?(?:\s*\/\s*-?\d+(?:\.\d+)?)?)/gi)];
  if (xMatch.length) return numeric(xMatch.at(-1)[1]);
  const numbers = [...text.matchAll(/-?\d+(?:\.\d+)?(?:\s*\/\s*-?\d+(?:\.\d+)?)?/g)];
  return numbers.length ? numeric(numbers.at(-1)[0]) : null;
}

function numeric(value) {
  const cleaned = String(value).trim().replace(/\s+/g, "");
  if (/^-?\d+(?:\.\d+)?\/-?\d+(?:\.\d+)?$/.test(cleaned)) {
    const [a,b] = cleaned.split("/").map(Number);
    if (b === 0) return null;
    const result = a / b;
    return Number.isFinite(result) ? result : null;
  }
  if (!/^-?\d+(?:\.\d+)?$/.test(cleaned)) return null;
  const result = Number(cleaned);
  return Number.isFinite(result) ? result : null;
}

export function buildPrompt(task) {
  return DEFAULT_SYSTEM + "\n\nEquation: " + task.equation;
}

export function summarize(rows) {
  const systems = [...new Set(rows.map(row => row.system))];
  return systems.map(system => {
    const subset = rows.filter(row => row.system === system);
    const valid = subset.filter(row => row.status === "completed");
    const correct = valid.filter(row => row.correct);
    const latencies = valid.map(row => row.latency_ms).sort((a,b)=>a-b);
    const median = latencies.length ? (latencies.length % 2 ? latencies[(latencies.length-1)/2] : (latencies[latencies.length/2-1]+latencies[latencies.length/2])/2) : null;
    return {
      system,
      model: subset[0]?.model ?? "local-dingoos-solver",
      attempts: subset.length,
      completed: valid.length,
      errors: subset.length-valid.length,
      correct: correct.length,
      accuracy: subset.length ? correct.length/subset.length : 0,
      completion_rate: subset.length ? valid.length/subset.length : 0,
      parse_failures: valid.filter(row => row.parsed_answer === null).length,
      median_latency_ms: median,
      input_tokens: valid.reduce((sum,row)=>sum+(row.input_tokens??0),0),
      output_tokens: valid.reduce((sum,row)=>sum+(row.output_tokens??0),0)
    };
  });
}

function getCommit() {
  if (process.env.GITHUB_SHA) return process.env.GITHUB_SHA;
  try { return execFileSync("git",["rev-parse","HEAD"],{encoding:"utf8"}).trim(); }
  catch { return "unknown"; }
}

async function requestModel(provider, model, prompt) {
  const started = performance.now();
  let response, text, usage = {};
  if (provider === "openai") {
    response = await fetch("https://api.openai.com/v1/responses", {
      method:"POST", headers:{"Authorization":"Bearer "+process.env.OPENAI_API_KEY,"Content-Type":"application/json"},
      body:JSON.stringify({model,input:prompt,store:false,max_output_tokens:128})
    });
    const body = await response.json();
    if (!response.ok) throw new Error("OpenAI API "+response.status+": "+JSON.stringify(body.error ?? body).slice(0,500));
    text = body.output_text ?? (body.output ?? []).flatMap(item=>item.content ?? []).filter(item=>item.type==="output_text").map(item=>item.text).join("\n");
    usage = {input_tokens:body.usage?.input_tokens??null,output_tokens:body.usage?.output_tokens??null};
  } else if (provider === "anthropic") {
    response = await fetch("https://api.anthropic.com/v1/messages", {
      method:"POST", headers:{"x-api-key":process.env.ANTHROPIC_API_KEY,"anthropic-version":"2023-06-01","content-type":"application/json"},
      body:JSON.stringify({model,max_tokens:128,messages:[{role:"user",content:prompt}]})
    });
    const body = await response.json();
    if (!response.ok) throw new Error("Anthropic API "+response.status+": "+JSON.stringify(body.error ?? body).slice(0,500));
    text = (body.content ?? []).filter(item=>item.type==="text").map(item=>item.text).join("\n");
    usage = {input_tokens:body.usage?.input_tokens??null,output_tokens:body.usage?.output_tokens??null};
  } else if (provider === "gemini") {
    const url = "https://generativelanguage.googleapis.com/v1beta/models/"+encodeURIComponent(model)+":generateContent";
    response = await fetch(url, {
      method:"POST", headers:{"x-goog-api-key":process.env.GEMINI_API_KEY,"content-type":"application/json"},
      body:JSON.stringify({contents:[{parts:[{text:prompt}]}],generationConfig:{maxOutputTokens:128,temperature:0}})
    });
    const body = await response.json();
    if (!response.ok) throw new Error("Gemini API "+response.status+": "+JSON.stringify(body.error ?? body).slice(0,500));
    text = (body.candidates?.[0]?.content?.parts ?? []).map(item=>item.text??"").join("\n");
    usage = {input_tokens:body.usageMetadata?.promptTokenCount??null,output_tokens:body.usageMetadata?.candidatesTokenCount??null};
  } else {
    throw new Error("Unsupported provider: "+provider);
  }
  return {text,latency_ms:Math.round(performance.now()-started),...usage};
}

function argsFrom(argv) {
  const args={repeats:1,providers:null,localOnly:false,out:null};
  for(let i=0;i<argv.length;i++){
    if(argv[i]==="--repeats") args.repeats=Number(argv[++i]);
    else if(argv[i]==="--providers") args.providers=String(argv[++i]??"").split(",").filter(Boolean);
    else if(argv[i]==="--local-only") args.localOnly=true;
    else if(argv[i]==="--out") args.out=argv[++i];
    else if(argv[i]==="--help") args.help=true;
    else throw new Error("Unknown argument: "+argv[i]);
  }
  if(!Number.isInteger(args.repeats)||args.repeats<1||args.repeats>10) throw new Error("--repeats must be an integer from 1 to 10.");
  return args;
}

export async function runBenchmark(options={}) {
  const taskText=await readFile(TASK_PATH,"utf8");
  const taskSet=JSON.parse(taskText);
  const configured=[
    {id:"openai",key:"OPENAI_API_KEY",modelKey:"DINGOOS_BENCH_OPENAI_MODEL"},
    {id:"anthropic",key:"ANTHROPIC_API_KEY",modelKey:"DINGOOS_BENCH_ANTHROPIC_MODEL"},
    {id:"gemini",key:"GEMINI_API_KEY",modelKey:"DINGOOS_BENCH_GEMINI_MODEL"}
  ];
  const selected=options.localOnly?[]:(options.providers??configured.filter(p=>process.env[p.key]&&process.env[p.modelKey]).map(p=>p.id));
  for(const id of selected){
    const p=configured.find(item=>item.id===id);
    if(!p||!process.env[p.key]||!process.env[p.modelKey]) throw new Error("Provider "+id+" requires "+p?.key+" and "+p?.modelKey+".");
  }
  const models=selected.map(id=>({provider:id,model:process.env[configured.find(p=>p.id===id).modelKey]}));
  const rows=[];
  for(const task of taskSet.tasks){
    for(let repeat=1;repeat<=options.repeats;repeat++){
      const started=performance.now();
      try{
        const result=solveLinearEquation(task.equation);
        const parsed=numeric(result.solution);
        rows.push({system:"dingoos",model:"study-buddy-exact-rational-solver",task_id:task.id,repeat,status:"completed",parsed_answer:parsed,raw_answer:result.solution,expected:task.numeric,correct:parsed!==null&&Math.abs(parsed-task.numeric)<=1e-10,exact_solution:result.solution,verification:result.verification,latency_ms:Math.round(performance.now()-started),input_tokens:null,output_tokens:null});
      }catch(error){
        rows.push({system:"dingoos",model:"study-buddy-exact-rational-solver",task_id:task.id,repeat,status:"error",error:String(error),parsed_answer:null,expected:task.numeric,correct:false,latency_ms:Math.round(performance.now()-started)});
      }
    }
  }
  for(const config of models){
    for(const task of taskSet.tasks){
      for(let repeat=1;repeat<=options.repeats;repeat++){
        try{
          const result=await requestModel(config.provider,config.model,buildPrompt(task));
          const parsed=parseAnswer(result.text);
          rows.push({system:config.provider,model:config.model,task_id:task.id,repeat,status:"completed",parsed_answer:parsed,raw_answer:result.text,expected:task.numeric,correct:parsed!==null&&Math.abs(parsed-task.numeric)<=1e-10,latency_ms:result.latency_ms,input_tokens:result.input_tokens,output_tokens:result.output_tokens});
        }catch(error){
          rows.push({system:config.provider,model:config.model,task_id:task.id,repeat,status:"error",error:String(error),parsed_answer:null,expected:task.numeric,correct:false,latency_ms:null});
        }
      }
    }
  }
  const taskSha=createHash("sha256").update(taskText).digest("hex");
  const manifest={benchmark_id:taskSet.benchmark_id,version:taskSet.version,track:taskSet.track,created_at:new Date().toISOString(),source_commit:getCommit(),task_file:"tasks.v1.json",task_sha256:taskSha,task_count:taskSet.tasks.length,repeats:options.repeats,systems:[{provider:"dingoos",model:"study-buddy-exact-rational-solver"},...models],protocol:"one independent prompt per task; no tools or retrieval for model comparators; fixed prompt; numeric equivalence tolerance 1e-10"};
  const summary={manifest,results:summarize(rows),total_attempts:rows.length,correct:rows.filter(r=>r.correct).length};
  const stamp=manifest.created_at.replace(/[:.]/g,"-");
  const out=resolve(options.out??resolve(HERE,"../../benchmark-results/dingoos-superiority-001/"+stamp));
  await mkdir(out,{recursive:true});
  await writeFile(resolve(out,"manifest.json"),JSON.stringify(manifest,null,2)+"\n");
  await writeFile(resolve(out,"results.jsonl"),rows.map(row=>JSON.stringify(row)).join("\n")+"\n");
  await writeFile(resolve(out,"summary.json"),JSON.stringify(summary,null,2)+"\n");
  return {out,manifest,summary};
}

async function main(){
  const args=argsFrom(process.argv.slice(2));
  if(args.help){process.stdout.write("Usage: node run.mjs [--local-only] [--providers openai,anthropic,gemini] [--repeats 1..10] [--out DIR]\n");return;}
  const result=await runBenchmark(args);
  process.stdout.write(JSON.stringify({output:result.out,source_commit:result.manifest.source_commit,task_sha256:result.manifest.task_sha256,results:result.summary.results},null,2)+"\n");
}
if(process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href){
  main().catch(error=>{process.stderr.write(String(error)+"\n");process.exitCode=1;});
}
