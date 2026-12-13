"""Vex event watcher (Hermes cron pre-run script, every 5 min).

Collects NEW EduPage updates + timetable changes, Gmail inbox mail, Slack DMs and
mentions since the last run. Prints them as JSON for the agent to judge; prints
{"wakeAgent": false} when nothing is new, so no LLM call happens.
EduPage + Gmail go through personal-bridge; Slack is called directly.
Credentials: /opt/data/credentials/vex-watch.json (written by set-secret.py).
"""
import base64, datetime as dt, json, sys, time, urllib.parse, urllib.request

BRIDGE = "http://personal-bridge:8080"
CREDS = "/opt/data/credentials/vex-watch.json"
STATE = "/opt/data/plugin-data/events-watch.json"
ALERT_AFTER_FAILS = 12  # one hour of 5-min ticks


def get(url, headers=None, timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=timeout) as r:
        return json.loads(r.read())


def basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()}


def edupage(c):
    h = basic(c["edupage_user"], c["edupage_pass"])
    items = [{"id": f"ev:{u['posted']}:{u['type']}:{u['text'][:60]}", **u}
             for u in get(f"{BRIDGE}/edupage/updates?days=3", h)]
    for d in (dt.date.today(), dt.date.today() + dt.timedelta(days=1)):
        day = get(f"{BRIDGE}/edupage/day?date={d.isoformat()}", h)
        for ch in day["changes"]:
            items.append({"id": f"ch:{d}:{ch['lesson']}:{ch['title']}", "type": "TIMETABLE_CHANGE", "date": str(d), **ch})
        for l in day["lessons"]:
            if l["cancelled"]:
                items.append({"id": f"cx:{d}:{l['period']}", "type": "LESSON_CANCELLED", "date": str(d),
                              "period": l["period"], "subject": l["subject"]})
    return items


def gmail(c):
    h = basic(c["gmail_user"], c["gmail_app_password"])
    return [{"id": f"m:{m['uid']}", **{k: m[k] for k in ("from", "subject", "date", "labels", "snippet")}}
            for m in get(f"{BRIDGE}/gmail/inbox?days=2&limit=40", h)]


def slack(c, state):
    h = {"Authorization": "Bearer " + c["slack_token"]}
    api = lambda m, **p: _ok(get(f"https://slack.com/api/{m}?" + urllib.parse.urlencode(p), h))
    me = api("auth.test")["user_id"]
    since = state.get("slack_since", time.time() - 3600)
    items = []
    for ch in api("users.conversations", types="im,mpim", exclude_archived="true", limit=200)["channels"]:
        for m in api("conversations.history", channel=ch["id"], oldest=since, limit=20)["messages"]:
            if m.get("user") != me:
                items.append({"id": f"s:{ch['id']}:{m['ts']}", "type": "DM", "from": m.get("user"), "text": m.get("text", "")[:500]})
    for m in api("search.messages", query=f"<@{me}>", sort="timestamp", count=20)["messages"]["matches"]:
        if float(m["ts"]) > since and m.get("user") != me:
            items.append({"id": f"s:{m['channel']['id']}:{m['ts']}", "type": "MENTION",
                          "channel": m["channel"].get("name"), "from": m.get("username"), "text": m.get("text", "")[:500]})
    return items


def _ok(r):
    if not r.get("ok"):
        raise RuntimeError(r.get("error", "slack error"))
    return r


def diff(items, seen):
    """New items (not in seen), de-duplicated, order kept."""
    out, ids = [], set(seen)
    for it in items:
        if it["id"] not in ids:
            ids.add(it["id"])
            out.append(it)
    return out


def run(state, creds, sources, now):
    """Returns (new_items_by_source, alerts, new_state). seen-lists are capped at 500 ids."""
    new, alerts = {}, []
    fails = state.setdefault("fails", {})
    for name, fn in sources.items():
        try:
            items = fn(creds, state) if name == "slack" else fn(creds)
        except Exception as e:  # one broken source must not silence the others
            fails[name] = fails.get(name, 0) + 1
            if fails[name] == ALERT_AFTER_FAILS:
                alerts.append(f"{name} watcher failing for 1h: {str(e)[:200]}")
            continue
        fails[name] = 0
        seen = state.get("seen", {}).get(name)
        fresh = diff(items, seen or [])
        if seen is not None and fresh:  # first run only seeds, never floods
            new[name] = fresh
        state.setdefault("seen", {})[name] = ((seen or []) + [i["id"] for i in fresh])[-500:]
        if name == "slack":
            state["slack_since"] = now
    return new, alerts, state


def selftest():
    calls = {"n": 0}

    def src(c):
        calls["n"] += 1
        return [{"id": "a"}, {"id": "b"}] if calls["n"] == 1 else [{"id": "a"}, {"id": "b"}, {"id": "c"}]

    def bad(c):
        raise RuntimeError("down")

    new, al, s = run({}, {}, {"x": src, "y": bad}, 0)
    assert new == {} and al == []  # first run seeds silently
    new, al, s = run(s, {}, {"x": src, "y": bad}, 0)
    assert new == {"x": [{"id": "c"}]}
    for _ in range(ALERT_AFTER_FAILS - 2):
        new, al, s = run(s, {}, {"y": bad}, 0)
    assert al == ["y watcher failing for 1h: down"]
    new, al, s = run(s, {}, {"y": bad}, 0)
    assert al == []  # alert once, not every tick
    print("selftest ok")


def main():
    creds = json.load(open(CREDS))
    try:
        state = json.load(open(STATE))
    except (OSError, ValueError):
        state = {}
    sources = {}
    if creds.get("edupage_user"):
        sources["edupage"] = edupage
    if creds.get("gmail_app_password"):  # mail normally comes via the ChatGPT Gmail connector job
        sources["gmail"] = gmail
    if creds.get("slack_token"):
        sources["slack"] = slack
    new, alerts, state = run(state, creds, sources, time.time())
    json.dump(state, open(STATE, "w"))
    if new or alerts:
        print(json.dumps({"new": new, "watcher_problems": alerts}, ensure_ascii=False, indent=1))
    else:
        print(json.dumps({"wakeAgent": False}))


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
