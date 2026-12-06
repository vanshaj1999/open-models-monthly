"""Coding-agent test: OpenCode drives the model behind 127.0.0.1:8090 on each bug-fix task, then hidden tests grade it."""

import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "coding" / "tasks"
OUT = ROOT / "results" / os.environ.get("CODING_SET", "coding")
# Agent work folders must sit outside any git repo, or git commands show the parent repo
WORK = Path(os.environ["CODING_WORK"]) if os.environ.get("CODING_WORK") else OUT
CLEAN_ENV = {**os.environ, "OPENCODE_DISABLE_CLAUDE_CODE": "1", "OPENCODE_DISABLE_CLAUDE_CODE_SKILLS": "1",
             "OPENCODE_DISABLE_AUTOUPDATE": "1"}
PYTEST = ["uv", "run", "--no-project", "--with", "pytest", "python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]

CONFIG = {
    "$schema": "https://opencode.ai/config.json",
    "enabled_providers": ["local"],
    "model": "local/model",
    "small_model": "local/model",
    "providers": {
        "local": {
            "name": "llama.cpp on the test GPU",
            "package": "@ai-sdk/openai-compatible",
            "settings": {"baseURL": "http://127.0.0.1:8090/v1", "apiKey": "none"},
            "models": {"model": {"name": "local model", "modelID": "model",
                                 "limit": {"context": 32768, "output": 8192}}},
        }
    },
    "mcp": {},
}

PROMPT = """You are working in a small Python repository (the current folder).
A user reported this bug:

{issue}

Find the cause and fix it in the source code. Do not edit or delete the existing tests.
Run the tests with: uv run --no-project --with pytest python -m pytest -q tests
When the fix is done, reply with one short line that says what you changed."""


def pytest_ok(work: Path, paths: list[str]) -> tuple[bool, str]:
    r = subprocess.run(PYTEST + paths, cwd=work, capture_output=True, text=True, timeout=300)
    return r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def run_task(model: str, task: Path, timeout_s: int) -> dict:
    logdir = OUT / model / task.name
    work = WORK / model / task.name / "work"
    for d in (logdir, work.parent):
        if d.exists():
            shutil.rmtree(d)
    logdir.mkdir(parents=True)
    shutil.copytree(task / "repo", work)
    git = ["git", "-c", "user.name=bench", "-c", "user.email=bench@example.com"]
    subprocess.run(git + ["init", "-q"], cwd=work, check=True)
    subprocess.run(git + ["add", "-A"], cwd=work, check=True)
    subprocess.run(git + ["commit", "-qm", "Initial project"], cwd=work, check=True)
    (work / "opencode.json").write_text(json.dumps(CONFIG, indent=1))
    before = {p.relative_to(work): p.read_bytes() for p in (work / "tests").rglob("*.py")}
    issue = (task / "ISSUE.md").read_text().strip()
    log = logdir / "agent.jsonl"
    t0 = time.time()
    timed_out = False
    with open(log, "w") as f:
        try:
            subprocess.run(["opencode", "run", "--standalone", "--auto", "--format", "json", "-m", "local/model",
                            PROMPT.format(issue=issue)], cwd=work, stdin=subprocess.DEVNULL, stdout=f,
                           stderr=subprocess.STDOUT, timeout=timeout_s, env=CLEAN_ENV)
        except subprocess.TimeoutExpired:
            timed_out = True
    secs = round(time.time() - t0, 1)
    events = [json.loads(line) for line in log.read_text().splitlines() if line.startswith("{")]
    tools = sum(1 for e in events if e.get("type") == "tool_use")
    tokens = sum(((e.get("part") or {}).get("tokens") or {}).get("output", 0) or 0
                 for e in events if e.get("type") == "step_finish")
    after = {p.relative_to(work): p.read_bytes() for p in (work / "tests").rglob("*.py")}
    tests_touched = before != after
    (work / "opencode.json").unlink(missing_ok=True)
    hidden = work / "tests_hidden"
    hidden.mkdir(exist_ok=True)
    shutil.copy(task / "hidden" / "test_hidden.py", hidden / "test_hidden.py")
    for name, data in before.items():
        (work / "tests" / name).parent.mkdir(parents=True, exist_ok=True)
        (work / "tests" / name).write_bytes(data)
    ok, tail = pytest_ok(work, ["tests", "tests_hidden"])
    diff = subprocess.run(["diff", "-ru", "-x", "__pycache__", "-x", "tests_hidden", "-x", ".pytest_cache", "-x", ".git",
                           str(task / "repo"), str(work)], capture_output=True, text=True).stdout
    (logdir / "fix.diff").write_text(diff)
    return {"model": model, "task": task.name, "passed": ok, "seconds": secs, "timed_out": timed_out,
            "tool_calls": tools, "output_tokens": tokens, "tests_touched": tests_touched,
            "diff_lines": sum(1 for line in diff.splitlines() if line[:1] in "+-" and not line.startswith(("+++", "---"))),
            "pytest_tail": tail[-600:]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--tasks", default="T1,T2,T3,T4,T5")
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    results_file = OUT / "results.jsonl"
    OUT.mkdir(parents=True, exist_ok=True)
    for name in a.tasks.split(","):
        res = run_task(a.model, TASKS / name, max(a.timeout, 900) if name.startswith("H") else a.timeout)
        with open(results_file, "a") as f:
            f.write(json.dumps(res) + "\n")
        print(f"{a.model} {name}: {'PASS' if res['passed'] else 'fail'} in {res['seconds']}s, "
              f"{res['tool_calls']} tool calls{' TIMEOUT' if res['timed_out'] else ''}", flush=True)


if __name__ == "__main__":
    main()
