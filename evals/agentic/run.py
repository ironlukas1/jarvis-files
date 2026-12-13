#!/usr/bin/env python3
"""Agentic head-to-head: run tasks.py against llama-swap models, grade, write results.

usage: python3 run.py OUTDIR MODEL [MODEL...]     (runs on p620, talks to localhost:8000)
"""
import json, os, random, re, shutil, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

from tasks import TASKS

ENDPOINT = os.environ.get("ENDPOINT", "http://localhost:8000/v1/chat/completions")
MAX_TURNS = 30
TASK_BUDGET_S = 1200


def chat(model, messages, tools=None):
    body = {"model": model, "messages": messages, "max_tokens": 16384, "stream": False}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(ENDPOINT, json.dumps(body).encode(), {"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.load(r)


def fn(name, desc, **props):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in props.items()},
        "required": list(props)}}}


CODE_TOOLS = [
    fn("list_files", "List all files in the project."),
    fn("read_file", "Read a project file.", path="relative path"),
    fn("write_file", "Create or overwrite a project file with the full content.", path="relative path", content="full file content"),
    fn("run", "Run a shell command in the project directory (no network, 60 s limit). Returns exit code and output.", command="shell command"),
    fn("finish", "Call when the task is done.", summary="what you did"),
]
RESEARCH_TOOLS = [
    fn("search", "Search the document collection. Returns matching doc ids, titles and snippets.", query="search words"),
    fn("open", "Open a document by id and read its full text.", id="doc id"),
    fn("finish", "Call with your final answer.", answer="final answer with doc ids"),
]


def safe(work, path):
    p = (work / path).resolve()
    if not str(p).startswith(str(work.resolve())):
        raise ValueError("path outside project")
    return p


def run_cmd(work, cmd):
    try:
        p = subprocess.run(["bwrap", "--ro-bind", "/", "/", "--bind", str(work), str(work), "--tmpfs", "/tmp",
                            "--dev", "/dev", "--unshare-net", "--die-with-parent", "--chdir", str(work),
                            "bash", "-c", cmd], capture_output=True, text=True, timeout=60)
        out = (p.stdout + p.stderr)
        return f"exit {p.returncode}\n{out[-4000:]}"
    except subprocess.TimeoutExpired:
        return "timeout after 60 s"


def search(corpus, q):
    words = set(re.findall(r"\w+", q.lower()))
    scored = sorted(((len(words & set(re.findall(r"\w+", (t + " " + x).lower()))), i) for i, (t, x) in corpus.items()), reverse=True)
    hits = [f"{i}: {corpus[i][0]} — {corpus[i][1][:120]}..." for s, i in scored[:4] if s > 0]
    return "\n".join(hits) or "no results"


def tool_call(task, work, name, args):
    corpus = task.get("corpus", {})
    if name == "list_files":
        return "\n".join(str(p.relative_to(work)) for p in sorted(work.rglob("*")) if p.is_file() and "__pycache__" not in p.parts)
    if name == "read_file":
        return safe(work, args["path"]).read_text()[:20000]
    if name == "write_file":
        p = safe(work, args["path"]); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(args["content"])
        return f"wrote {args['path']} ({len(args['content'])} chars)"
    if name == "run":
        return run_cmd(work, args["command"])
    if name == "search":
        return search(corpus, args["query"])
    if name == "open":
        d = corpus.get(args["id"].strip())
        return f"{d[0]}\n\n{d[1]}" if d else "no such doc"
    return f"unknown tool {name}"


def strip_think(s):
    return re.sub(r"<think>.*?</think>", "", s or "", flags=re.S).strip()


def attempt(model, task):
    work = Path(tempfile.mkdtemp(prefix=f"ab-{task['id']}-"))
    for rel, content in task.get("files", {}).items():
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        (work / rel).write_text(content)
    tools = {"code": CODE_TOOLS, "research": RESEARCH_TOOLS}.get(task["kind"])
    msgs = [{"role": "user", "content": task["prompt"]}]
    t0, toks, turns, answer, err, bad_calls = time.time(), 0, 0, "", None, 0
    try:
        while turns < MAX_TURNS and time.time() - t0 < TASK_BUDGET_S:
            turns += 1
            r = chat(model, msgs, tools)
            toks += r.get("usage", {}).get("completion_tokens", 0)
            m = r["choices"][0]["message"]
            calls = m.get("tool_calls") or []
            msgs.append({"role": "assistant", "content": m.get("content") or "", **({"tool_calls": calls} if calls else {})})
            if not tools or not calls:
                answer = strip_think(m.get("content"))
                break
            done = False
            for c in calls:
                name = c["function"]["name"]
                try:
                    args = json.loads(c["function"].get("arguments") or "{}")
                    out = tool_call(task, work, name, args) if name != "finish" else "ok"
                except Exception as e:
                    bad_calls += 1
                    out, args = f"error: {e}", {}
                if name == "finish":
                    done = True
                    answer = args.get("answer") or args.get("summary") or strip_think(m.get("content"))
                    if task["kind"] == "research" and m.get("content"):
                        answer = strip_think(m["content"]) + "\n\n" + answer
                msgs.append({"role": "tool", "tool_call_id": c.get("id", ""), "content": str(out)})
            if done:
                break
    except Exception as e:
        err = repr(e)[:300]
    secs = time.time() - t0
    try:
        score, note = task["grade"](answer, work)
    except Exception as e:
        score, note = 0.0, f"grader error {e!r}"[:300]
    shutil.rmtree(work, ignore_errors=True)
    return dict(task=task["id"], cat=task["cat"], model=model, score=round(score, 3), note=note, secs=round(secs, 1),
                tokens=toks, turns=turns, bad_tool_calls=bad_calls, error=err, answer=answer)


def main():
    out, models = Path(sys.argv[1]), sys.argv[2:]
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for model in models:
        for task in TASKS:
            for i in range(task["runs"]):
                r = attempt(model, task)
                r["run"] = i + 1
                results.append(r)
                print(f"{model:16} {task['id']:26} run{i + 1} score={r['score']:.2f} {r['secs']:6.0f}s turns={r['turns']} {r['note'][:70]}"
                      + (f" ERR {r['error']}" if r["error"] else ""), flush=True)
                (out / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
    # blind copies of the manually graded answers
    rnd = random.Random(1213)
    key, blind = {}, out / "blind"
    blind.mkdir(exist_ok=True)
    for task in TASKS:
        if not (task.get("manual") or task["kind"] == "research"):
            continue
        rows = [r for r in results if r["task"] == task["id"] and r["run"] == 1]
        rnd.shuffle(rows)
        key[task["id"]] = {chr(65 + i): r["model"] for i, r in enumerate(rows)}
        (blind / f"{task['id']}.md").write_text(f"# {task['id']}\n\nPROMPT: {task['prompt']}\n\n" + "\n\n".join(
            f"## {chr(65 + i)}\n\n{r['answer']}" for i, r in enumerate(rows)))
    (out / "blind-key.json").write_text(json.dumps(key, indent=1))


if __name__ == "__main__":
    main()
