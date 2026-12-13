#!/usr/bin/env python3
"""Run coding hand-offs that Vex (Hermes, in Docker) drops into ~/vex-handoff/inbox.

Task file inbox/<id>.json: {"agent": "claude" | "agy", "task": "...", "workdir": optional path}
Lifecycle: inbox → running/<id>.json → done/<id>.md (status + output tail). One task at a time.
Started by systemd path unit vex-handoff.path (user ocino).
"""
import json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path.home() / "vex-handoff"
TIMEOUT = 2 * 3600
CMDS = {
    "claude": lambda t: ["claude", "-p", t, "--dangerously-skip-permissions"],
    "agy": lambda t: ["agy", "-p", t, "--dangerously-skip-permissions"],
}


def parse(path):
    """Validated task dict, or raises ValueError with the reason."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}\.json", path.name):
        raise ValueError("bad file name")
    t = json.loads(path.read_text())
    if t.get("agent") not in CMDS:
        raise ValueError(f"agent must be one of {sorted(CMDS)}")
    if not isinstance(t.get("task"), str) or not t["task"].strip():
        raise ValueError("task is empty")
    wd = pathlib.Path(t.get("workdir") or ROOT / "work" / path.stem).expanduser()
    if not wd.is_absolute():
        raise ValueError("workdir must be absolute")
    return {"id": path.stem, "agent": t["agent"], "task": t["task"], "workdir": wd}


def run_one(path):
    run = ROOT / "running" / path.name
    path.rename(run)
    start = time.time()
    try:
        t = parse(run)
        t["workdir"].mkdir(parents=True, exist_ok=True)
        p = subprocess.run(CMDS[t["agent"]](t["task"]), cwd=t["workdir"], capture_output=True,
                           text=True, timeout=TIMEOUT, stdin=subprocess.DEVNULL)
        status = "ok" if p.returncode == 0 else f"exit {p.returncode}"
        out = (p.stdout or "") + (("\n[stderr]\n" + p.stderr[-2000:]) if p.returncode else "")
        head = f"agent: {t['agent']}\nworkdir: {t['workdir']}\n"
    except subprocess.TimeoutExpired:
        status, out, head = "timeout after 2h", "", ""
    except Exception as e:  # bad task file etc.: report instead of crashing the runner
        status, out, head = "rejected", str(e), ""
    mins = round((time.time() - start) / 60, 1)
    done = ROOT / "done" / f"{path.stem}.md"
    done.write_text(f"status: {status}\nminutes: {mins}\n{head}\n{out[-6000:]}\n")
    os.chmod(done, 0o664)
    run.unlink(missing_ok=True)


def main():
    for d in ("inbox", "running", "done", "work"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    while True:
        tasks = sorted((ROOT / "inbox").glob("*.json"), key=lambda p: p.stat().st_mtime)
        if not tasks:
            return
        run_one(tasks[0])


def selftest():
    import tempfile
    d = pathlib.Path(tempfile.mkdtemp())
    ok = d / "fix-bug.json"; ok.write_text(json.dumps({"agent": "claude", "task": "x", "workdir": "/tmp/a"}))
    assert parse(ok)["workdir"] == pathlib.Path("/tmp/a")
    for name, body in [("../x.json", {}), ("a.json", {"agent": "bash", "task": "x"}),
                       ("b.json", {"agent": "agy", "task": " "}), ("c.json", {"agent": "agy", "task": "x", "workdir": "rel"})]:
        f = d / pathlib.Path(name).name if name != "../x.json" else pathlib.Path("/tmp/../x.json")
        if name != "../x.json":
            f.write_text(json.dumps(body))
        try:
            parse(f) if name != "../x.json" else parse(pathlib.Path("bad name!.json"))
            raise AssertionError(name)
        except ValueError:
            pass
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
