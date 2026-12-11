import test from "node:test";
import assert from "node:assert/strict";
import { parseAnswer, buildPrompt, summarize } from "./run.mjs";

test("parses JSON integer, decimal and exact fraction answers",()=>{
  assert.equal(parseAnswer('{"answer":"5"}'),5);
  assert.equal(parseAnswer('{"answer":"-3/7"}'),-3/7);
  assert.equal(parseAnswer('{"answer":"1.25"}'),1.25);
});
test("parses a labelled equation answer and rejects missing answers",()=>{
  assert.equal(parseAnswer("The solution is x = -5/3."),-5/3);
  assert.equal(parseAnswer("I cannot determine the answer."),null);
});
test("prompt is identical in structure and contains only the task equation",()=>{
  const prompt=buildPrompt({equation:"2x + 1 = 5"});
  assert.match(prompt,/JSON object/);
  assert.match(prompt,/2x \+ 1 = 5/);
  assert.doesNotMatch(prompt,/expected|answer is 2/i);
});
test("summary counts provider errors and reports accuracy on completed calls",()=>{
  const summary=summarize([
    {system:"dingoos",model:"solver",status:"completed",correct:true,latency_ms:1,input_tokens:null,output_tokens:null},
    {system:"test",model:"model-a",status:"completed",correct:false,latency_ms:10,input_tokens:5,output_tokens:2},
    {system:"test",model:"model-a",status:"error",correct:false,latency_ms:null}
  ]);
  assert.equal(summary.find(x=>x.system==="test").attempts,2);
  assert.equal(summary.find(x=>x.system==="test").errors,1);
  assert.equal(summary.find(x=>x.system==="test").accuracy,0);
});
