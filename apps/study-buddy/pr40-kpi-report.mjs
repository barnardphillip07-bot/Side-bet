#!/usr/bin/env node
import { mkdir, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { evaluatePR40ObjectiveKPIs } from "./pr40-kpi-gate.mjs";

const destination = resolve(process.argv[2] || "artifacts/pr40-kpi-report.json");

// No automated evidence files are wired to this report builder yet.
// It deliberately emits HOLD with null rates and missing-evidence flags.
const report = evaluatePR40ObjectiveKPIs({});
await mkdir(dirname(destination), { recursive: true });
await writeFile(destination, JSON.stringify(report, null, 2) + "\n", "utf8");
process.stdout.write(JSON.stringify({
  output: destination,
  gateDisposition: report.gateDisposition,
  missingEvidence: report.missingEvidence,
  privacyStatus: report.privacyGate.status
}, null, 2) + "\n");
