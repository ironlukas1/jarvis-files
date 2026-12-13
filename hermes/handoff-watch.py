"""Push hand-off progress (Hermes cron, --no-agent, every 1 min). Empty stdout = silent."""
import json, pathlib, sys

ROOT = pathlib.Path("/handoff")
STATE = pathlib.Path("/opt/data/plugin-data/handoff-watch.json")


def report(started, finished, seen):
    """Lines for items not reported yet. finished = {id: first lines of done file}."""
    lines = []
    for i in started:
        if f"s:{i}" not in seen:
            lines.append(f"▶ Hand-off started: {i}")
            seen.add(f"s:{i}")
    for i, text in finished.items():
        if f"d:{i}" not in seen:
            status = text.splitlines()[0].removeprefix("status: ") if text else "?"
            lines.append(f"{'✅' if status == 'ok' else '⚠️'} Hand-off {i}: {status} (ask me for the result)")
            seen.add(f"d:{i}")
            seen.add(f"s:{i}")  # finished before we saw it start: no separate start line
    return lines


def selftest():
    seen = set()
    assert report(["a"], {}, seen) == ["▶ Hand-off started: a"]
    assert report([], {"a": "status: ok\n"}, seen) == ["✅ Hand-off a: ok (ask me for the result)"]
    assert report([], {"a": "status: ok\n", "b": "status: exit 1\n"}, seen) == ["⚠️ Hand-off b: exit 1 (ask me for the result)"]
    assert report([], {"a": "status: ok\n", "b": "status: exit 1\n"}, seen) == []
    print("selftest ok")


def main():
    try:
        seen = set(json.loads(STATE.read_text()))
    except (OSError, ValueError):
        seen = set()
    started = [p.stem for p in (ROOT / "running").glob("*.json")]
    finished = {p.stem: p.read_text()[:200] for p in (ROOT / "done").glob("*.md")}
    lines = report(started, finished, seen)
    STATE.write_text(json.dumps(sorted(seen)[-1000:]))
    if lines:
        print("\n".join(lines))


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
