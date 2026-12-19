import re
src = open(__import__("pathlib").Path(__file__).with_name("wiki-guard")).read().split("def main()")[0]
ns = {}; exec(src, ns)
L, M = ns["WIKI_LOG_RE"], ns["MUTATION_RE"]
cases_log = {'wiki cat "Agent log"': 0, 'rg wiki docs/ | grep log': 0, 'wiki log "a" "b" "c"': 1,
  'wiki --author claude@x log "a" "b" "c"': 1, "ssh max 'WIKI_AUTHOR=a ~/bin/wiki log \"a\" \"b\" \"c\"'": 1,
  'wiki --author=x log "a" "b" "c"': 1, 'wiki --author claude@x log --machines "max, p620" "a" "b" "c"': 1, '~/.local/bin/wiki note "x"': 0}
cases_mut = {"ssh max 'chmod +x /home/admin/homelab/scripts/x'": 1, "ssh max 'echo x | tee -a /etc/hosts'": 1,
  "ssh max 'docker compose -f x logs | grep restart'": 0, "ssh max 'docker compose up -d'": 1,
  "ssh max 'cd x && docker compose -f a.yml --project-name b up -d'": 1, "ssh max 'docker compose ps'": 0,
  "ssh max 'cat /etc/hosts'": 0, "ssh max 'cp -r a b'": 1, "echo hi > ~/server/x": 1, "git status 2>&1": 0}
bad = 0
for c, want in cases_log.items():
    got = bool(L.search(c)); bad += got != want; print("OK " if got == want else "BAD", "log", c)
for c, want in cases_mut.items():
    got = bool(M.search(c)); bad += got != want; print("OK " if got == want else "BAD", "mut", c)
print("failures:", bad)

import tempfile, os, subprocess
os.environ["XDG_CACHE_HOME"] = tempfile.mkdtemp()
ns2 = {}; exec(open(__import__("pathlib").Path(__file__).with_name("wiki-guard")).read().split("def main()")[0], ns2)
repo = tempfile.mkdtemp()
run = lambda *a: subprocess.run(a, cwd=repo, capture_output=True, check=True)
run("git", "init", "-q"); open(f"{repo}/a", "w").write("1"); run("git", "add", "a")
run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init")
open(f"{repo}/wip", "w").write("user work from before the session")
ns2["REPOS"][:] = [repo]
pre, post, changed = ns2["snapshot"], ns2["after_tool"], ns2["changed_repos"]
def tool(sid, action):
    pre(sid); action(); post(sid)
def check(name, sid, want):
    global bad
    got = bool(changed(sid)); bad += got != want; print("OK " if got == want else "BAD", "snap", name)
def write(name, text):
    return lambda: open(f"{repo}/{name}", "w").write(text)
pre("s1")
check("nothing changed (old WIP ignored)", "s1", False)
tool("s1", write("a", "2")); check("own edit of tracked file", "s1", True)
ns2["cmd_clear"]("s1"); check("after wiki log: new baseline", "s1", False)
tool("s1", write("new", "x")); check("own new file", "s1", True)
ns2["cmd_clear"]("s1")
tool("s1", lambda: (run("git", "add", "-A"), run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c")))
check("own commit", "s1", True)
ns2["cmd_clear"]("s1"); tool("s1", lambda: os.remove(f"{repo}/wip")); check("own delete", "s1", True)
ns2["cmd_clear"]("s1")
tool("s1", write("b", "edited then"))
tool("s1", lambda: os.remove(f"{repo}/b")); check("own change undone again", "s1", False)
# two agents in one repo
ns2["cmd_clear"]("s1"); pre("s2")
tool("s2", write("by-s2", "x"))
pre("s1"); check("A not blamed for B's new file", "s1", False); check("B sees its own file", "s2", True)
tool("s1", write("by-s1", "y")); check("A sees its own file", "s1", True)
ns2["cmd_clear"]("s1"); pre("s1"); check("A logged; B still pending", "s2", True); check("A clean after log", "s1", False)
print("pending shows repo:", any(i.startswith("repo:") for i in ns2["collect_pending"]("s2")))
wiki_cases = {
  """rtk ssh max 'cd /tmp && ~/bin/wiki cat "Agent log" > al.md && sed -i "2s/a/b/" al.md && WIKI_AUTHOR=x ~/bin/wiki put "Agent log" "fix" < al.md; rm -f al.md'""": 0,
  """ssh max 'wiki cat X > a.md; sed -i s/a/b/ /etc/hosts'""": 1,
  """ssh max 'wiki put X m < a.md && docker restart y'""": 1,
  """ssh max 'cd /home/admin/homelab && wiki cat X > a.md && rm -f a.md'""": 1,
  """ssh max 'wiki cat X > /home/ocino/al.md && sed -i "s/a b; c/d/" /home/ocino/al.md && wiki put X m < /home/ocino/al.md; rm -f /home/ocino/al.md'""": 0,
  """ssh max 'wiki cat X > ~/al.md; rm -f ~/important'""": 1,
  """ssh max 'wiki cat X > /etc/hosts && wiki put X m < /etc/hosts'""": 1,
  """rtk ssh max 'cd /tmp && ~/bin/wiki cat "Agent log" > al.md && sed -i "0,/max (wiki script, AGENTS.md, Claude settings)/s//max (x)/" al.md && ~/bin/wiki cat "Agent log" | diff - al.md | grep -c "^>" && WIKI_AUTHOR=claude@cachyT15 ~/bin/wiki put "Agent log" "fix" < al.md; rm -f al.md'""": 0,
  """ssh max 'wiki --author a@b cat A > a.md 2>/dev/null && wiki put A m < a.md > /dev/null; rm -f a.md b.md'""": 1,
  """ssh max "cd /tmp && ~/bin/wiki cat 'Agent log' > al.md && sed -i 's/a b/c/' al.md && ~/bin/wiki put 'Agent log' fix < al.md; rm -f al.md\"""": 0,
  """ssh -J max p620 "wiki cat X > /home/ocino/t.md && wiki put X m < /home/ocino/t.md && rm /home/ocino/t.md\"""": 0,
  """ssh max "wiki cat X > a.md; rm -f /home/ocino/notes.md\"""": 1,
  """ssh max "wiki cat X > a.md && wiki put X m < a.md" && rm -f ~/server/x""": 1,
  """bash -c "ssh max 'wiki cat X > a.md && sed -i s/a/b/ a.md && wiki put X m < a.md; rm -f a.md'\"""": 0,
  """bash -c 'ssh max "wiki cat X > a.md; rm -f /etc/foo"'""": 1,
  """ssh max "ssh p620 'wiki cat X > t.md && wiki put X m < t.md; rm t.md'\"""": 0,
  """sh -c "cd /tmp && wiki cat X > a.md && wiki put X m < a.md" && ssh max docker restart y""": 1,
  """sudo -u ocino ssh max "wiki cat X > a.md && wiki put X m < a.md; rm a.md\"""": 0,
  """env WIKI_AUTHOR=a@b timeout 10 ssh max 'wiki cat X > a.md && wiki put X m < a.md'""": 0,
  """timeout -k 5 30 ssh max "wiki cat X > a.md; sudo rm -f /etc/foo\"""": 1,
  """nice -n 5 bash -c "ssh max 'wiki cat X > a.md && wiki put X m < a.md'\"""": 0,
  """ssh max "sudo -u www-data wiki cat X > a.md && wiki put X m < a.md; sudo rm a.md\"""": 0,
  """WIKI_AUTHOR=x nohup ssh max "wiki cat X > a.md && wiki put X m < a.md && sudo systemctl restart y\"""": 1,
}
for c, want in wiki_cases.items():
    got = bool(ns2["track_bash"](c, sid="w")); bad += got != want; print("OK " if got == want else "BAD", "wiki-edit", c[:60])
print("failures:", bad)
