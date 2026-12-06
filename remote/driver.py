"""Run the monthly model tests on the GPU PC: precheck, fetch, serve, bench, cool down, clean up.

Set GPU_HOST to the SSH host of the GPU machine. Set REMOTE_ROOT to change the
working folder on that machine (default C:\\month-tests).
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = HERE.parent / "harness"
ROOT = HERE.parent
HOST = os.environ.get("GPU_HOST", "").strip()
REMOTE_ROOT = os.environ.get("REMOTE_ROOT", r"C:\month-tests").rstrip("\\")
if not HOST:
    raise SystemExit("set GPU_HOST to the SSH host of the GPU machine")
PS = f"powershell -NoProfile -ExecutionPolicy Bypass -File {REMOTE_ROOT}\\gpu-server.ps1"
LOG = ROOT / "results" / "pc_run.log"
STATUS = ROOT / "results" / "status.json"
WAIT_BUSY_S = 120
MAX_WAIT_H = 12


def log(msg: str) -> None:
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def ssh(cmd: str, timeout: int = 120) -> str:
    r = subprocess.run(["ssh", "-o", "ConnectTimeout=10", "-o", "BatchMode=yes", HOST, cmd],
                       capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"ssh failed ({r.returncode}): {r.stderr.strip()[:300]}")
    return r.stdout.strip()


def set_status(name: str, **fields) -> None:
    data = json.loads(STATUS.read_text()) if STATUS.exists() else {}
    data.setdefault(name, {}).update(fields)
    STATUS.write_text(json.dumps(data, indent=1))


def expected(groups: str) -> int:
    gs = set(groups.split(","))
    return sum(1 for line in open(ROOT / "data" / "tasks.jsonl") if json.loads(line)["group"] in gs)


def done_count(run: str) -> int:
    p = ROOT / "results" / "bench" / f"{run}.jsonl"
    return sum(1 for _ in open(p)) if p.exists() else 0


def wait_until_free() -> None:
    start = time.time()
    while True:
        state = json.loads(ssh(f"{PS} precheck"))
        if state["ok"]:
            return
        log(f"PC not ready, waiting: {state['reasons']}")
        if time.time() - start > MAX_WAIT_H * 3600:
            raise SystemExit("PC busy for too long, stopping for now")
        time.sleep(WAIT_BUSY_S)


def tunnel() -> subprocess.Popen:
    return subprocess.Popen(["ssh", "-N", "-o", "ExitOnForwardFailure=yes", "-o", "BatchMode=yes",
                             "-L", "8090:127.0.0.1:8090", HOST], stderr=subprocess.DEVNULL)


def wait_health(timeout_s: int = 600) -> bool:
    end = time.time() + timeout_s
    while time.time() < end:
        try:
            with urllib.request.urlopen("http://127.0.0.1:8090/health", timeout=5) as r:
                if r.status == 200:
                    return True
        except Exception:  # noqa: BLE001
            pass
        if "False" in ssh(rf"powershell -NoProfile -Command Test-Path '{REMOTE_ROOT}\server.pid'"):
            return False
        time.sleep(5)
    return False


def server_log_tail() -> str:
    return ssh(rf'powershell -NoProfile -Command "Get-Content {REMOTE_ROOT}\server.log -Tail 25"')


def serve(p: dict) -> subprocess.Popen | None:
    wait_until_free()
    first = Path(p["files"][0][0]).name
    log(ssh(f'{PS} start {first} {p["ctx"]} "{p["server_args"]}"'))
    tun = tunnel()
    if wait_health():
        return tun
    tun.terminate()
    return None


CODING_TASKS = ["T1", "T2", "T3", "T4", "T5", "H1", "H2", "H3", "H4", "H5"]


def coding_done(name: str) -> bool:
    p = ROOT / "results" / os.environ.get("CODING_SET", "coding") / "results.jsonl"
    rows = [json.loads(line) for line in p.read_text().splitlines()] if p.exists() else []
    have = {r["task"] for r in rows if r["model"] == name}
    return all(t in have for t in CODING_TASKS)


def run_coding(p: dict) -> None:
    if coding_done(p["name"]):
        return
    tun = serve(p)
    if tun is None:
        log(f"{p['name']}: server did not start for the coding test")
        return
    try:
        p_rows = ROOT / "results" / os.environ.get("CODING_SET", "coding") / "results.jsonl"
        have = {json.loads(x)["task"] for x in p_rows.read_text().splitlines()
                if json.loads(x)["model"] == p["name"]} if p_rows.exists() else set()
        todo = ",".join(t for t in CODING_TASKS if t not in have)
        r = subprocess.run([sys.executable, str(HARNESS / "run_agent.py"), "--model", p["name"], "--tasks", todo],
                           cwd=HARNESS)
        log(f"{p['name']}: coding test exit {r.returncode}")
    finally:
        tun.terminate()
        ssh(f"{PS} stop")


def run_model(p: dict, groups: str, limit: int) -> None:
    name = p["name"]
    need = expected(groups) if not limit else limit * len(groups.split(","))
    if done_count(name) >= need and coding_done(name):
        log(f"{name}: already done")
        return
    if STATUS.exists() and json.loads(STATUS.read_text()).get(name, {}).get("loads") is False:
        log(f"{name}: did not load before, skipped")
        return
    wait_until_free()
    log(ssh(f"{PS} clear-models"))
    t0 = time.time()
    for path, sha in p["files"]:
        log(f"{name}: fetch {p['repo']}/{path}")
        log(ssh(f"{PS} fetch {p['repo']} {path} {sha or ''}", timeout=7200))
    set_status(name, download_s=round(time.time() - t0))
    restarts = 0
    while done_count(name) < need:
        tun = serve(p)
        if tun is None:
            tail = server_log_tail()
            log(f"{name}: server did not start\n{tail}")
            set_status(name, loads=False, load_error=tail[-1500:])
            ssh(f"{PS} stop")
            return
        set_status(name, loads=True)
        try:
            cmd = [sys.executable, str(HARNESS / "bench.py"), "--run", name, "--groups", groups,
                   "--limit", str(limit), "--extra", json.dumps({"chat_template_kwargs": p["kwargs"]})]
            r = subprocess.run(cmd, cwd=HARNESS)
            log(f"{name}: bench exit {r.returncode}, {done_count(name)}/{need}")
        finally:
            tun.terminate()
            ssh(f"{PS} stop")
        restarts += 1
        if done_count(name) < need:
            if restarts > 5:
                raise SystemExit(f"{name}: too many restarts, stopping for a human look")
            log(f"{name}: server stopped early (heat or PC busy), waiting to cool")
            time.sleep(180)
    if STATUS.exists() and json.loads(STATUS.read_text()).get(name, {}).get("loads") is False:
        return
    run_coding(p)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma list of model names")
    ap.add_argument("--groups", default="gsm8k,ifeval,bfcl,multiturn,toolresult")
    ap.add_argument("--limit", type=int, default=0, help="tasks per group (0 = all)")
    ap.add_argument("--cleanup", action="store_true", help=f"delete {REMOTE_ROOT} at the end")
    ap.add_argument("--coding-tasks", default=",".join(CODING_TASKS))
    a = ap.parse_args()
    CODING_TASKS[:] = a.coding_tasks.split(",")
    plan = json.loads((ROOT / "data" / "plan.json").read_text())
    only = set(filter(None, a.only.split(",")))
    for p in plan:
        if only and p["name"] not in only:
            continue
        t0 = time.time()
        run_model(p, a.groups, a.limit)
        set_status(p["name"], wall_s=round(time.time() - t0))
    log(ssh(f"{PS} clear-models"))
    if a.cleanup:
        log(ssh(f"{PS} cleanup"))
    log("batch complete")


if __name__ == "__main__":
    main()
