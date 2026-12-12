from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "supabase/functions/commonground-app/index.ts").read_text(encoding="utf-8")
start_marker = "const ASSETS = "
start = source.index(start_marker) + len(start_marker)
end = source.index(";\n", start)
assets = json.loads(source[start:end])

app = assets["/app.js"]["body"]
module = assets["/assurance.js"]["body"]
html = assets["/"]["body"]
tracked_module = (ROOT / "apps/assurance/assurance.js").read_text(encoding="utf-8")

assert module == tracked_module, "deployed asset and tracked assurance module differ"
assert 'cg_assurance_record_run' in app
assert 'cg_assurance_list_my_runs' in app
assert 'assurance-source-refs' in html
assert 'assurance-persist-button' in html

for label, code in (("commonground app.js", app), ("assurance.js", module)):
    result = subprocess.run(
        ["node", "--input-type=module", "--check"],
        input=code,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise SystemExit(f"{label} syntax check failed:\n{result.stderr}")

print("PASS: live app bundle syntax and tracked assurance module are aligned")
