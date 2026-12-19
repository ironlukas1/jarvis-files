import re
src = open(__import__("pathlib").Path(__file__).with_name("wiki-guard")).read().split("def main()")[0]
ns = {}; exec(src, ns)
L, M = ns["WIKI_LOG_RE"], ns["MUTATION_RE"]
cases_log = {'wiki cat "Agent log"': 0, 'rg wiki docs/ | grep log': 0, 'wiki log "a" "b" "c"': 1,
  'wiki --author claude@x log "a" "b" "c"': 1, "ssh max 'WIKI_AUTHOR=a ~/bin/wiki log \"a\" \"b\" \"c\"'": 1,
  'wiki --author=x log "a" "b" "c"': 1, '~/.local/bin/wiki note "x"': 0}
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
ns2["snapshot"]("s1")
def check(name, want):
    global bad
    got = bool(ns2["changed_repos"]("s1")); bad += got != want; print("OK " if got == want else "BAD", "snap", name)
check("nothing changed (old WIP ignored)", False)
open(f"{repo}/a", "w").write("2"); check("tracked file edited", True)
ns2["cmd_clear"]("s1"); check("after wiki log: new baseline", False)
open(f"{repo}/new", "w").write("x"); check("new untracked file", True)
ns2["cmd_clear"]("s1"); run("git", "add", "-A"); run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c")
check("commit made", True)
ns2["cmd_clear"]("s1"); os.remove(f"{repo}/wip"); check("file deleted", True)
print("pending shows repo:", any(i.startswith("repo:") for i in ns2["collect_pending"]("s1")))
print("failures:", bad)
