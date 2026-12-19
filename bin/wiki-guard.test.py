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
