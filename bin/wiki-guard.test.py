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

import tempfile, os
os.environ["XDG_CACHE_HOME"] = tempfile.mkdtemp()
ns2 = {}; exec(open(__import__("pathlib").Path(__file__).with_name("wiki-guard")).read().split("def main()")[0], ns2)
tb = lambda c: ns2["track_bash"](c, sid="t", cwd="/home/lunix/server")
cwd_cases = {"cd ~/Projects/nemec && cp a b": 0, "cd /home/lunix/ObsidianVault && sed -i s/a/b/ x.md": 0,
  "cp a b": 1, "cd bin && cp a b": 1, "cd ~/Projects/x && cp a ~/server/b": 1, "cd ~/Projects/x; cp a b": 0,
  "ls; cd ~/Projects/x && cp a b": 0, "cd ~/Projects/x && ls && cd ~/server && cp a b": 1,
  "pushd ~/Projects/x && rm -f a": 0, "ls && cd /home/lunix/server/bin && mv a b": 1, "cd /tmp && echo hi | tee x": 0,
  "bash -c 'cd ~/Projects/x && cp a b'": 0, "bash -c \"cd ~/Projects/x; rm -f a\"": 0,
  "bash -c 'cp a b'": 1, "cd ~/Projects/x && bash -c 'cd ~/server && mv a b'": 1, "sh -c 'cd bin && chmod +x a'": 1,
  "cd ~/Projects/x && cd - && cp a b": 1, "cd bin && cd ~/Projects/x && cd - && cd - && cp a b": 0,
  "pushd ~/Projects/x && popd && rm -f a": 1, "pushd bin && pushd ~/Projects/x && rm -f a && popd": 0,
  "pushd ~/Projects/x && pushd /tmp && popd && cp a b": 0, "cd && cp a b": 0,
  "bash -c 'cd ~/Projects/x' && cp a b": 1, "cd ~/Projects/x && bash -c 'cd /home/ocino/.config/llama-swap' && cp a b": 0,
  "cd ~/Projects/x && bash -c 'cd ~/server' && cp a b": 0, "(cd ~/Projects/x && cp a b)": 0, "(cd ~/Projects/x) && cp a b": 1,
  "cd ~/Projects/x && (cd ~/server && rm -f a)": 1, "cd ~/Projects/x && echo $(cd ~/server && pwd) && cp a b": 0,
  "cd ~/Projects/x && x=$(cd ~/server; rm -f a)": 1, "cd ~/Projects/x && ls ~/server && cp a b": 0, "cd ~/Projects/x && echo hi | tee ~/server/y": 1,
  "cp ~/server/a /tmp/b": 0, "cp /tmp/a ~/server/b": 1, "cp a /tmp/b": 0, "cp /tmp/a b": 1, "cd ~/Projects/x && cp ~/server/a b": 0,
  "mv ~/server/a /tmp/b": 1, "ln -s ~/server/bin/wiki ~/.local/bin/wiki": 0, "cd ~/Projects/x && cp -t ~/server a b": 1,
  "cd ~/Projects/x && cp ~/server/a b > ~/server/log": 1, "cp -r ~/server/docs /tmp/d 2>&1": 0, "cd /home/ocino/.config/llama-swap && bash -c 'cd /tmp' && cp a b": 1,
  "bash -c 'cd ~/Projects/x && sh -c \"cd ~/server && rm -f a\"'": 1}
for c, want in (cwd_cases.items() if ns2["HOST"] not in ("max", "p620", "dell") else []):
    got = bool(tb(c)); bad += got != want; print("OK " if got == want else "BAD", "cwd", c)
print("failures:", bad)
