"""Homelab watchdog for Vex (Hermes cron, --no-agent: empty stdout = no ping).

Restarts unhealthy containers silently; prints only what it could not fix.
Docker access goes through vex-dockerproxy (GET containers + restart only).
"""
import json, os, sys, time, urllib.request

API = os.environ.get("VEX_DOCKER_URL", "http://vex-dockerproxy:2375")
STATE = "/opt/data/plugin-data/homelab-watch.json"
LOG = "/opt/data/logs/homelab-watch.log"
MAX_RESTARTS_PER_HOUR = 3


def api(path, method="GET"):
    req = urllib.request.Request(API + path, method=method)
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    return json.loads(body) if body else None


def problems(containers):
    """name -> 'unhealthy' | 'crashloop' for containers that need attention."""
    out = {}
    for c in containers:
        name = c["Names"][0].lstrip("/")
        if "(unhealthy)" in c.get("Status", ""):
            out[name] = "unhealthy"
        elif c.get("State") == "restarting":
            out[name] = "crashloop"
    return out


def decide(found, state, now):
    """Return (to_restart, alerts, new_state). Pure, so it can be self-tested."""
    restarts = {n: [t for t in ts if now - t < 3600] for n, ts in state.get("restarts", {}).items()}
    alerted = {n: t for n, t in state.get("alerted", {}).items() if n in found}
    seen_loop = set(state.get("crashloop", []))
    to_restart, alerts = [], []
    for name, kind in sorted(found.items()):
        if kind == "unhealthy" and len(restarts.get(name, [])) < MAX_RESTARTS_PER_HOUR:
            to_restart.append(name)
            restarts.setdefault(name, []).append(now)
        elif name not in alerted and (kind == "unhealthy" or name in seen_loop):
            why = "keeps going unhealthy (restarted 3x this hour)" if kind == "unhealthy" else "is crash-looping"
            alerts.append(f"{name} {why}. Not fixing it myself.")
            alerted[name] = now
    new = {"restarts": {n: ts for n, ts in restarts.items() if ts},
           "alerted": alerted,
           "crashloop": [n for n, k in found.items() if k == "crashloop"]}
    return to_restart, alerts, new


def selftest():
    found = {"a": "unhealthy", "b": "crashloop"}
    r, al, s = decide(found, {}, 1000)
    assert r == ["a"] and al == [] and s["crashloop"] == ["b"]
    r, al, s = decide(found, s, 1300)
    assert r == ["a"] and al == ["b is crash-looping. Not fixing it myself."]
    r, al, s = decide(found, s, 1600)
    r, al, s = decide(found, s, 1900)
    assert r == [] and al[0].startswith("a keeps going unhealthy")
    r, al, s = decide(found, s, 2200)
    assert r == [] and al == []  # already alerted, stays quiet
    r, al, s = decide({}, s, 9000)
    assert s == {"restarts": {}, "alerted": {}, "crashloop": []}
    print("selftest ok")


def main():
    try:
        state = json.load(open(STATE))
    except (OSError, ValueError):
        state = {}
    now = time.time()
    found = problems(api("/containers/json?all=1"))
    to_restart, alerts, state = decide(found, state, now)
    for name in to_restart:
        try:
            api(f"/containers/{name}/restart?t=30", "POST")
            msg = f"restarted {name} (unhealthy)"
        except Exception as e:  # report, never crash the watchdog
            msg = f"restart of {name} failed: {e}"
            alerts.append(f"{name} is unhealthy and the restart failed: {e}")
        with open(LOG, "a") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    json.dump(state, open(STATE, "w"))
    if alerts:
        print("Homelab: " + " ".join(alerts))


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
