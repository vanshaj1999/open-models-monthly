"""Test D: check the top GGUF uploads of each new model with gguf-template-check (JSON results)."""
import json, subprocess, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
plan = json.loads((ROOT / "data" / "plan.json").read_text())
out = ROOT / "results" / "template_checks.jsonl"
done = {json.loads(l)["repo"] for l in out.read_text().splitlines()} if out.exists() else set()
for p in plan:
    q = urllib.parse.urlencode([("filter", f"base_model:quantized:{p['model']}"), ("filter", "gguf"), ("sort", "downloads"),
                                ("direction", "-1"), ("limit", "6"), ("expand[]", "downloads")])
    with urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/api/models?{q}", headers={"User-Agent": "tc"}), timeout=60) as r:
        repos = [(m["id"], m.get("downloads", 0)) for m in json.loads(r.read())]
    if p["repo"] not in [r for r, _ in repos]:
        repos = [(p["repo"], None)] + repos
    for repo, dl in repos[:6]:
        if repo in done: continue
        r = subprocess.run(["gguf-template-check", repo, "--base", p["model"], "--json"], capture_output=True, text=True, timeout=600)
        try: res = json.loads(r.stdout)
        except Exception: res = {"error": (r.stdout + r.stderr).strip()[-400:]}
        row = {"model": p["name"], "repo": repo, "downloads_30d": dl, "verdict": res.get("verdict"),
               "error": res.get("error"), "summary": res.get("summary"),
               "bad": [c["label"] + ": " + c["status"] for c in res.get("conversations", []) if c["status"] not in ("same", "whitespace only")]}
        with open(out, "a") as f: f.write(json.dumps(row) + "\n")
        print(p["name"], repo, dl, row["verdict"] or row["error"], flush=True)
