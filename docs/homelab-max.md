# max — the homelab server

Read this first. It is the one-page map of this machine for any AI agent or human.
Snapshot verified **2026-10-12** (hostnames renamed the same night); check live state (`docker ps`, `systemctl`) before acting on it.
Deeper docs live next to this file in `/home/admin/homelab/documentation/` and
`/home/admin/homelab/homeassistant/AGENT.md` (see the "stale bits" note at the end).

## What this machine is

- **max** = this box (hostname `max` since 2026-10-12; it was `jarvis` before), IP
  **192.168.100.15**, the PC with the RTX 5070 Ti. It runs the whole homelab: 52 containers (Traefik, DNS, Home Assistant,
  Vaultwarden, Immich, Jellyfin + *arr, monitoring, …) plus the "clothes" app as host services.
- It took this role on **2026-10-11** from the old Alpine server **ppf** (now called **dell**),
  by copying `/home/admin/homelab` 1:1 and swapping IPs. Until then this box was the AI/LLM machine.
- It sits at the user's uncle's place. Physical actions (cables, power button, router) go through him.

### "jarvis" is not a machine
**Jarvis** is the voice assistant: Home Assistant's conversation agent `conversation.jarvis`
(Slovak, local), whose brain is Ollama on the gaming PC 192.168.100.23. Container names like
`jarvis-lab`, `jarvis-satellite` belonged to it (both removed 2026-12-13), and the user's AI project repo is called `jarvis`.
The machines are **max** (this server), **p620** (the AI box) and **dell** (the old server).

History trap: until 2026-10-12 *this* box's hostname was `jarvis` (and until 2026-10-11 it was the
AI box); on 2026-10-12 the P620 was briefly named `jarvis` too, before settling on `p620`. Older docs, logs and file names (`~/cutover-jarvis.sh`, `*.pre-jarvis`, `~/jarvis-prep.*`)
mean max.

## Network

| name (user's) | hostname | IP | MAC | role |
|---|---|---|---|---|
| **max** | max | 192.168.100.15 | 30:56:0f:a2:49:ee | this homelab server |
| **p620** | p620 | 192.168.100.68 | E0:4F:43:E6:C7:97 | AI box (Lenovo P620): RTX 3090, llama-swap :8000, jarvismon-web :8777 |
| **dell** | umbrel | 192.168.100.59 | b8:85:84:c3:4b:cf | Dell OptiPlex 5060 (ex ppf hub), **umbrelOS 2.0** since 2026-10-12 (Debian 13 based; web UI :80, LAN only; SSH user `umbrel`); wakes by WoL |
| petko | (Windows) | 192.168.100.23 | | gaming PC: Ollama :11434 (voice brain), PC agent :877, GPU Whisper :10300 |
| filipko | | 192.168.100.7 | | second gaming PC |
| Synology | | 192.168.100.47 | | NAS, CIFS backups |
| router | | 192.168.100.1 | | Huawei, DHCP reservations for all of the above |

- LAN 192.168.100.0/24. WAN **109.230.37.235**: router forwards **:22, :80, :443 → max**.
- `*.misaligned.dev` and `nexar.sk` are on **Cloudflare (proxied)** → WAN → Traefik here.
- The router hands out the WAN IP as the DNS server; that hairpins to **Technitium on max :53**,
  so if Technitium is down, LAN name resolution is down (use IPs, e.g. router admin at 192.168.100.1).
- The laptop cannot SSH directly to LAN IPs (AP client isolation): it does `ssh max` (= WAN IP,
  user `ocino`) and jumps from here (`ssh -J max ocino@192.168.100.68`, `admin@192.168.100.59`).
- Docker bridge network **`homelab` = 172.22.0.0/16** (gw 172.22.0.1), external, shared by all
  web services. Traefik and HA trust that range.

## Access and accounts

- User **`ocino`** (uid 1000), **passwordless sudo** (`/etc/sudoers.d/ocino-nopasswd`). ocino is in
  the docker group, but compose files and much of the tree are root-owned → use `sudo docker compose`.
- Docker daemon (`/etc/docker/daemon.json`): json-file logs capped at 10 MB × 3 per container, and
  **live-restore** on, so restarting/upgrading dockerd no longer stops the containers.
- `/home/admin` is **not a user**. It is just the path ppf used (`/home/admin/homelab`), kept so
  absolute paths in compose files and scripts still work. Owned by 1000:1000.
- SSH keys allowed for ocino (comments): `lunix@cachyT15` (laptop), `arch@cachyos-x8664`,
  `jarvis-troubleshoot`, `p620-model-sync`, `clothes-hub-pull` (forced `rrsync -ro`, from .15 only).
- **SSH is internet-facing (WAN :22) and keys-only** since 2026-10-12
  (`/etc/ssh/sshd_config.d/10-hardening.conf`: no passwords, no root, no X11, MaxAuthTries 3). Bots
  had made ~194k password attempts before that. Never re-enable password auth.
- **Second brain** (2026-10-20): `/home/ocino/ObsidianVault` is the always-on Syncthing hub copy of the
  user's Obsidian vault (`Brain/` = shared Claude memory, tasks, session archive), synced with the laptop
  and the phone. `syncthing@ocino.service` (Syncthing v2 from `apt.syncthing.net` stable-v2); GUI on
  127.0.0.1:8384 only. Staggered versioning, 365 days, in `.stversions/`.
- **Claude Code agent** (2026-10-20): Claude Code for ocino in `~/.local/bin/claude`, config in `~/.claude/`
  (auto mode, shared memory `~/ObsidianVault/Brain/memory`, guard hooks, Remote Control at startup).
  User units (`~/.config/systemd/user/`): `claude-rc.service` (always-on Remote Control server, opens in the
  Claude app), `ai-inbox.path/.timer` (tasks in `Brain/AI-Inbox.md` → `claude --bg`), `brain-nightly.timer`
  (04:00: session summaries, conflict report, git commit of the vault). Unit sources in `Brain/tools/systemd/`.
- **T3 Code server** (2026-12-23): nightly `0.1.18-nightly.20261223.6683`, launcher `/home/ocino/.local/bin/t3` → `/home/ocino/.t3/runtime/versions/…`, user unit `t3code.service` (active + enabled; drop-in `~/.config/systemd/user/t3code.service.d/path.conf` adds `~/.local/bin` to PATH; logs `/home/ocino/.t3/userdata/logs/boot-service.log`). Listens on `0.0.0.0:3773`; T3 Connect ON (reach via app.t3.codes / T3 app) and Local network ON (pairing code only). Settings `~/.t3/userdata/settings.json`, provider caches `~/.t3/caches/*.json`. Five provider CLIs in `~/.local/bin`, all enabled in `providerInstances`: `claude` 2.1.346 (Claude Pro; creds `~/.claude/`), `codex` 0.180.0 (ChatGPT Go; `~/.codex/`), `agy` 1.5.30 (Google AI Pro; creds `~/.config/antigravity/credential-user-scope`), `opencode` 2.6.7 (GitHub Copilot; `~/.local/share/opencode/auth.json`), `pi` 1.11.0 (OpenRouter API key; `~/.pi/agent/auth.json`). Never print those credential files.

## Hardware and OS

Ubuntu 26.04.1 server (multi-user, no desktop), kernel 7.0, tz Europe/Bratislava.
Intel Core Ultra 7 270K Plus (Arrow Lake iGPU), 62 GB RAM, RTX 5070 Ti 16 GB (driver 595 open).
Disks: Kingston 2 TB NVMe = LVM root `/` (1.7 T, ~12 % used); Apacer 1 TB NVMe = `/mnt/models2`
(empty, reserved for model weights). Synology CIFS at `/mnt/synology` (fstab, creds `/etc/synology.cred`).

**GPU gotcha:** `/dev/dri/renderD128` is the **NVIDIA** card and the Intel iGPU is `renderD129`
(order not guaranteed across boots). Jellyfin therefore uses the stable path
`/dev/dri/by-path/pci-0000:00:02.0-render` (bind-mounted ro; set in `jellyfin/config/config/encoding.xml`).
Do **not** rename/remap render nodes in compose — VA-API breaks unless a node keeps its real name.
The 5070 Ti is not used by any container; it is for light AI jobs (`~/llama.cpp/build-3090`,
`~/cuda13`; llama-swap is installed but disabled with an empty config).

## Layout

```
/home/admin/homelab/          all compose projects (one dir each), owned ocino / root
  documentation/              adding-a-service.md, jarvis-voice-assistant.md, security-todo.md
  homeassistant/AGENT.md      deep doc for HA + the Jarvis voice assistant
  _dumps/                     nightly DB dumps (Immich postgres, Vaultwarden sqlite), 7 kept
  data/                       media for Jellyfin/*arr — EMPTY on max (media was not migrated, by choice)
  scripts/                    old one-off *arr/VPN setup helpers
/home/ocino/apps/clothes      clothes app source (server = apps/server, bun)
/home/ocino/builds/clothes    built artifacts; ~/clothes-data = its data + backups
/home/ocino/.config/clothes   clothes SECRETS (env, keystore, fcm-sa.json) — never print
/usr/local/sbin/ppf-backup    nightly backup script (root cron 02:00)
```

`~/homelab` is a git repo (since 2026-12-13). Remotes (both private): `origin` = github.com/ironlukas1/homelab-live, `forgejo` = git.misaligned.dev/lunix/homelab-live. max has no login for them: push from the laptop (`git clone --bare max:/home/admin/homelab` or fetch into an existing clone, then push to both). `.gitignore` is a whitelist: compose files, Dockerfiles, `*.md`, `*.py`,
and named config dirs (infra/dynamic, monitoring, homeassistant/config yaml, ...). Data, `.env`, secrets, DBs, logs, `*.bak*` stay out.
A new config type needs a `!` rule in `.gitignore`. The old `*.bak-*`/`*.pre-*` files were archived to
`/mnt/synology/Backups/homelab-bak-archive-20261213.tar.gz` and deleted.

## Services

All under `/home/admin/homelab/<project>`. Public URLs go through Traefik with Let's Encrypt.

| project | containers | public URL / access | notes |
|---|---|---|---|
| technitium | technitium | dns.misaligned.dev; :53 tcp/udp, :53443 | LAN DNS, ad-blocking, forwarders 1.1.1.1 / 8.8.8.8 over TLS |
| infra | traefik (v3.7) | :80 → :443 redirect | docker + file provider (`infra/dynamic/`), API on :8080 inside container only |
| homeassistant | homeassistant | ha.misaligned.dev; http://192.168.100.15:8123 | `network_mode: host`, route via `infra/dynamic/homeassistant.yml` |
| voice | wyoming-whisper (small-int8 sk) :10300, wyoming-whisper-router :10305, wyoming-piper (sk_SK-lili) :10200, wyoming-openwakeword :10400 | 127.0.0.1 only | HA's STT must stay `stt.whisper_router` (GPU Whisper on petko, CPU fallback here) |
| vaultwarden | vaultwarden | vault.misaligned.dev | passwords; nightly sqlite snapshot to `_dumps/` |
| immich | immich_server, _machine_learning (OpenVINO, iGPU), _postgres, _redis | immich.misaligned.dev | photos (copied fully); pg_dump nightly |
| jellyfin | jellyfin | jellyfin.misaligned.dev | QSV on the Intel iGPU (by-path, see GPU gotcha); libraries empty on max |
| media_automation | gluetun (Surfshark VPN), qbittorrent (inside gluetun's netns), prowlarr, recyclarr (daily TRaSH sync; created profiles WEB-1080p in sonarr, HD Bluray + WEB in radarr), unpackerr, cleanuparr (127.0.0.1:11011 only, ssh tunnel; admin account set up and connected to sonarr/radarr/qbittorrent 2026-10-21), prefetcharr (Jellyfin -> sonarr next-episode search; Jellyfin api key "arr-tools"), janitorr (DRY-RUN ON in config/janitorr/application.yml; deletion expirations 90d-730d; leaving-soon off; exclusion tag janitorr_keep; uses Jellyfin admin login), checkrr (:8585 internal, weekly scan, process:false = report only), flaresolverr (Cloudflare solver, Prowlarr proxy tag `flaresolverr`), radarr, sonarr, **sonarr-czsk** (2026-11-17: second Sonarr, LAN/docker-only, no Traefik; only Prowlarr indexers tagged `czsk` = Sk-CzTorrent + SkTorrent.org; root `/data/media/czsk/shows`, profile "HD-1080p (CZ/SK)" incl. 2160p; qBittorrent category `sonarr-czsk`; Seerr server "Sonarr CZ/SK" picks it, Prowlarr app "Sonarr CZ/SK"), bazarr, seerr, tdarr-server/-node (jellystat removed 2026-10-21; data left in data/jellystat) | qbittorrent / prowlarr / radarr / sonarr / seerr .misaligned.dev | media not migrated → *arr may re-download monitored titles (user accepted) |
| monitoring | prometheus, alertmanager, grafana, node-exporter, cadvisor, exportarr ×3, uptime-kuma, notify-bridge | grafana / uptime .misaligned.dev | alerts → notify-bridge :8099 → HA webhook → phone push |
| dashboard | homepage, dockerproxy | home.misaligned.dev | config in `dashboard/config/` |
| searxng | searxng, searxng-valkey | search.misaligned.dev; 127.0.0.1:8888 | also the voice assistant's web-search tool |
| forgejo | forgejo (v16, SQLite, data in forgejo/data) | git.misaligned.dev (public via Traefik since 2026-10-21; host port 3300 dropped) | added 2026-10-20; registration off, sign-in required to view; HTTPS git only (SSH disabled) |
| mail | mailserver (docker-mailserver v16, Postfix+Dovecot+Rspamd, fail2ban, no ClamAV), mail-web (nginx stub that lets Traefik issue the cert for mail.misaligned.dev) | mail.misaligned.dev: SMTP 25, submission 465/587, IMAP 993 on the WAN IP 109.230.37.235 (DNS-only, not proxied) | added 2026-10-22; mailboxes menufy@ (Supabase auth SMTP), hello@, luke@misaligned.dev; passwords in mail/credentials.txt (600); TLS read from infra/letsencrypt/acme.json; DKIM selector `mail`; needs router forward of 25/465/587/993 to .15 and a PTR for the WAN IP set to mail.misaligned.dev by Orange |
| wiki | wiki (Otter Wiki, markdown files in a git repo at wiki/data/repository) | wiki.misaligned.dev | added 2026-11-24; the human-readable homelab docs (machines, services, runbooks, outages). Read access needs an approved account (READ_ACCESS=APPROVED, settings in wiki/data/settings.cfg, 600, holds SECRET_KEY). Edit pages by writing .md files in the repo as www-data and committing, or in the web UI. No secrets in it. Keep it in sync with this file. |
| n8n | n8n (SQLite, data in n8n/data, key in n8n/.env) | n8n.misaligned.dev | added 2026-10-19; owner account created on first visit |
| homelab-ops | homelab-ops (python:3.13-alpine running `homelab-ops/app.py`, docker socket, uid 1000) | none: `http://homelab-ops:8080` on `homelab`, bearer token in `homelab-ops/.env` (600) = n8n credential "homelab-ops" | added 2026-11-28; the only door the n8n Telegram bot ("Max assistant" Agent) has into max. Allowlisted: status, logs, restart (never n8n; HA only 22-07), cleanup (unused images >7 d, keeps `space:*`), add Brain task / due tasks (writes `Brain/Projects/*.md`), Seerr search/request, hand a task to Claude Code (appends to `Brain/AI-Inbox.md`; Big G's tool asks the user to approve each one) and read results, watchlist `Brain/Big-G-watchlist.md`, news digest from curated RSS feeds, and **read-only** `/ro` views (Jellyfin, Sonarr, sonarr-czsk, Radarr, Prowlarr, qBittorrent, HA, Seerr; keys read at call time from Homepage's `HOMEPAGE_VAR_*` env, paths allowlisted, secret-looking JSON keys replaced by `[hidden]`), container list, PromQL, AGENTS.md. Since 2026-11-29 also: journal (`Brain/Journal/<date>.md`), state note (`Brain/Big-G-state.md`), research queue (`Brain/Big-G-research.md`), price tracker (`state/prices.json`, https only), ping budget (`state/pings.json`, 4 normal pings/day), phone push (notify-bridge), HA context (weather + device states) and HA on/off for **only** the 5 WoL switches in `HA_CONTROL` (Big G asks the user first), weekly security digest (reads `/var/log/auth.log`, hence `/var/log` ro + group adm), deal searches (`state/deals.json`; Bazos via its public RSS `bazos.sk/rss.php?hledat=…&cenado=…`, polled by the event watcher through `/deals/check`, "Kúpim" wanted-ads skipped; Vinted blocks plain requests, so Big G checks those with Scrapling and reports seen links to `/deals/mark`), opportunities list (`Brain/Big-G-opportunities.md`: jobs, competitions, events, courses already suggested), and a watchdog thread (every 10 min: n8n health, repeated failed executions, Big G tasks silent 4 h → phone push on new/resolved; `state/watchdog.json`). Mounts all of `Brain/` rw; `state/reported.json` = Claude results already pushed (n8n workflow "Big G: Claude results to Telegram", every 2 min). Self-check: `python3 -B test_app.py` |
| firecrawl | api (`ghcr.io/firecrawl/firecrawl`), playwright-service, nuq-postgres (data in firecrawl/data/postgres), redis, rabbitmq | none public: api on 127.0.0.1:3002 only; also joins `homelab` | added 2026-12-13 for Claude Code on cachyT15. Self-hosted, no auth (`USE_DB_AUTHENTICATION=false`), search goes through `searxng`. Secrets in firecrawl/.env (600). MCP: `firecrawl/mcp` (npm firecrawl-mcp) run by the laptop over `ssh max` stdio, registered with `claude mcp` at user scope |
| personal-bridge | personal-bridge (local build `personal-bridge:0.1` = python:3.13-alpine + edupage-api 0.13.3; code `personal-bridge/app.py`, self-check `test_app.py`), bigg-browser (`mcr.microsoft.com/playwright/mcp:v0.0.85`, headless Chromium over MCP, `--isolated` = no saved logins, router/NAS admin blocked; compose `personal-bridge/browser.compose.yml`) | none: private network `bigg` (n8n joins it) | added 2026-11-29 for Big G. The bridge reads EduPage (timetable, substitutions, homework/tests/messages; grades left out) and Gmail over IMAP (read, label, archive; never delete or send; `/gmail/search` = Gmail search syntax over All Mail via X-GM-RAW, read-only, returns no uids because All Mail uids differ from Inbox uids; label names are sent in IMAP modified UTF-7, so `&` and diacritics work). It stores no credentials: n8n sends them per request as Basic auth from its "EduPage" / "Gmail" credentials. Watchtower off for the local build |
| scrapling | scrapling (`pyd4vinci/scrapling:0.5.1`, MCP server over streamable HTTP :8000, bearer token in `scrapling/.env` (600) = n8n credential "scrapling") | none: network `bigg` | added 2026-11-29 for Big G (user's explicit request): stealth fetch of single pages that block bots. Big G may only use `make_request` + `browser_fetch_once` (other 15 tools blocked); instructions: pages Lukas asks about only, no crawling, no paywalls/logins |
| n8n-sandbox | n8n-sandbox-api, n8n-sandbox-runner-1 (**privileged** Docker-in-Docker; spawns one container per Assistant code run), sandbox-certs (one-shot mTLS certs, exits 0) | none: private network `n8n-sandbox`, only n8n joins it; n8n uses `http://sandbox-api:8080` | added 2026-11-28; code sandbox for the n8n Assistant/Agents. Secrets in `n8n-sandbox/.env` (600), n8n's copy in `n8n/sandbox.env` (600, second env_file). Version pinned by `N8N_SANDBOX_VERSION` in its .env (1.16.0); never publish its ports |
| omniroute | omniroute, omniroute-redis | 127.0.0.1:20128 only (dashboard + /v1 API; ssh tunnel); n8n uses `http://omniroute:20128/v1` over `homelab` | added 2026-11-16; LLM gateway for n8n, REQUIRE_API_KEY=true, secrets + dashboard password in `omniroute/.env` (600), data in `omniroute/data`; watchtower disabled (holds provider keys; update by hand); providers: max-5070ti + p620-3090 (local), aihorde (free keyless, 2026-12-12); n8n API key in `omniroute/n8n-api-key` (600), also imported as n8n credential `OmniRoute` (openAiApi, id omniRouteApi0001, base http://omniroute:20128/v1; model ids like max/spark-x26-4b); paid/account providers (Groq, Gemini, GitHub Models, Cloudflare, OpenRouter) not added yet |
| open-webui | open-webui (`ghcr.io/open-webui/open-webui:main`), bigg-tools (`python:3.13-alpine`, OpenAPI 3.1 tool server on `http://bigg-tools:8080`) | chat.misaligned.dev | added 2026-12-12; mobile PWA chat/agent UI wired to p620 llama-swap (`http://192.168.100.68:8000/v1`), SearXNG (`http://searxng:8080`), and `bigg-tools` (proxies allowlisted `homelab-ops` routes + Oppo phone bridge via user unit `oppo-bridge-relay.service` `172.22.0.1:8785 -> 127.0.0.1:8785`, ufw-restricted to `172.22.0.0/16`); `DEFAULT_USER_ROLE=pending` (disable signup in Admin Settings after first user) |
| menufy, nexar | nginx static sites | menufy.misaligned.dev, nexar.sk + www | |
| online-firma | online-firma (node:24-alpine), online-firma-p620-tunnel (alpine + ssh) | https://online-firma.sk (www -> bare domain) via Traefik, only the app's own login (sign-up closed; Traefik basic auth removed 2026-11-20), ratelimit, noindex; LAN http://192.168.100.15:8780 | receipts/invoices/bank statements -> POHODA XML / camt.053. SQLite in online-firma/data (online-firma.db, jobs/ = queued page images, pages/<record> = kept pages for re-verification). Local reading via p620 llama-swap through the tunnel container (key ~/.ssh/banka_p620, known_hosts strict); cloud via OPENROUTER_API_KEY in online-firma/.env. Source of truth: C:\Projekty\online-firma on the Windows PC (scp up, no git yet). Backed up nightly via WAL-safe sqlite `.backup` in `scripts/ppf-backup` (alongside Immich, flow16, Vaultwarden, n8n, Forgejo, Wiki, ObsidianVault, and clothes). |
| epicgames | epicgames-freegames | epic.misaligned.dev | claims free Epic games 4×/day; its web UI is up only during a login, **502 otherwise is normal** |
| (dell) umbrel | — (separate host .59) | umbrel.misaligned.dev | file route `infra/dynamic/umbrel.yml` → http://192.168.100.59:80; only umbrel's dashboard is public (its apps use other ports); `/mcp` needs umbrel's bearer token |
| space | space (privileged, pid: host) | space.misaligned.dev | the user's web desktop (Umbrel-like). See "space" section below |
| watchtowerr | watchtower | — | **auto-updates every container daily** (poll 86400 s, cleanup on); images are mostly `:latest` |

Not running: `code/` (code-server placeholder), `navidrome/` (music dir only), `jellyfin_automation/`
(leftover lidarr config; lidarr dropped); retired 2026-12-19 (stopped, configs kept in git): `hermes/` (`hermes`, `vex-dockerproxy`, `vex-handoff`), Big G stack (`open-webui/`, `bigg-tools`, `personal-bridge/`, `bigg-browser`, `scrapling/`, `homelab-ops/`, `oppo-bridge-relay`; base `n8n` + `n8n-sandbox` kept running with Big G workflows deactivated). Container images were pulled at ppf's exact digests on
2026-10-11; watchtower moves them forward from there.

**Clothes app (host services, not docker; user units of ocino):** `clothes-api` (bun, :8790,
reached publicly as clothes.misaligned.dev via `infra/dynamic/clothes.yml` → 192.168.100.15:8790;
only `/api` and `/img` are routed, so `/` returning 404 is normal), `clothes-rembg` (127.0.0.1:7001),
`clothes-backup.timer` (03:00). Manage with `systemctl --user …` as ocino. Source of truth is the
user's laptop repo (`~/Projects/clothes`, deploy scripts push here); don't hand-edit deployed code.

## Adding or changing a service

Follow `documentation/adding-a-service.md`: compose in its own dir, join external network
`homelab`, Traefik labels (`entrypoints=websecure`, `tls.certresolver=letsencrypt`,
`loadbalancer.server.port=<container port>`), **no `ports:`** unless the service needs a raw host
port. Services on host networking (like HA) need a file-provider route in `infra/dynamic/`.
Admin panels are only behind their own logins today (see `documentation/security-todo.md`).

## Schedules and backups

| when | what | as |
|---|---|---|
| 02:00 | `/usr/local/sbin/ppf-backup` → Synology `/mnt/synology/Backups/ppf-server/` | root cron |
| 03:00 | `clothes-backup.timer` (`~/apps/clothes/deploy/backup.sh`) | ocino user timer |
| 03:15 | `/home/admin/bin/clothes-backup.sh` (pulls clothes data via rrsync key, `CLOTHES_PULL_SRC=ocino@192.168.100.15`) → `/home/admin/backups/clothes/` | ocino cron (`HOME=/home/admin`) |
| 22:04 | acme.sh cron (lists no certs; Traefik does all TLS) | ocino cron |
| daily | watchtower image updates | container |
| ~00:13 | the user's laptop pushes its backup over SSH (as ocino, `ssh max`) into `/mnt/synology/Backups/cachyT15/` | laptop timer |

`ppf-backup` (source: `scripts/ppf-backup` in this repo; `/usr/local/sbin/ppf-backup` is a symlink to it):
dumps Immich postgres + snapshots Vaultwarden, n8n, online-firma into `_dumps/` (keeps 7), then
`rsync -a --delete` of `/home/admin/homelab` (minus `data/`, `media_automation/transcode-cache/`, `*/MediaCover/`,
`jellyfin/cache/`, `monitoring/data/prometheus/`, `immich/postgres/`) and `/etc/` to the Synology.
Files it overwrites or deletes go to `Backups/ppf-server/changed/<date>/` and are kept 7 days (~4 GB/day).
All its rsyncs use `--inplace`: the Synology CIFS share loses the mtime on rsync's normal temp-file+rename, which made every file look new each night.
Then pulls p620 `/home/ocino` (minus models, venvs, CUDA, llama.cpp builds; ~10 GB) to `Backups/p620/home/`.
Writes `LAST_BACKUP.txt` and `/var/lib/node_exporter/textfile/backup.prom`; Prometheus alerts
`BackupFailed`, `BackupStale` (>26 h) and `BackupTargetFull` (>90%) fire from that. Log: `/var/log/ppf-backup.log`.
It refuses to write if the CIFS mount is missing. Everything is on the Synology in the same house: no offsite copy.
## Firewall (ufw)

Default deny incoming. Allowed: 22 (any); 8123 from LAN + 172.22/16;
8790 from LAN + 172.22/16. rpcbind/NFS (an old leftover on :111) is disabled. **Docker-published ports bypass ufw** (80/443/53/53443 are open because
docker publishes them) — bind to 127.0.0.1 if something must stay local.
Syncthing's 22000 is **not** opened: devices reach max via QUIC hole-punching or public relays.

## Home Assistant essentials

- Config: `/home/admin/homelab/homeassistant/config/` (root-owned; `.storage/` edits only with HA
  **stopped**). Restart: `sudo docker restart homeassistant` (compose has `stop_grace_period: 60s`
  because HA needs >10 s to shut down cleanly — keep it).
- Reach it at **http://192.168.100.15:8123** (or 127.0.0.1 from this host). `127.0.0.1` sat in
  `ip_bans.yaml` from 2026-08-14 until 2026-10-12, which silently broke jarvis-lab; if a local IP shows
  up there again, something on the host is failing HA auth.
- Integrations: tplink ×5, tuya, lg_thinq, androidtv_remote, cast, xbox, ipp, mobile_app ×2, wyoming ×4,
  ollama (gaming PC .23), met, sun, backup, epic_games_store, shopping_list, radio_browser.
- Wake-on-LAN switches: Herny pocitac – Petko / – Filipko, Televízor, **P620** (`switch.p620`,
  off = ssh poweroff with `/config/.ssh/ha_ai_box`), **dell (starý server)** (`switch.ai_box` —
  entity_id kept from the old "AI Box"; wakes dell by WoL; off = `shell_command.dell_shutdown` →
  ssh `umbrel@192.168.100.59` with key `ha_ai_box`, which dell restricts to `sudo -n systemctl poweroff`
  via `/etc/sudoers.d/ha-poweroff`. umbrelOS updates switch system slots, so that sudo rule may need
  re-adding after an umbrelOS update (the key in /home persists)).
- dell's umbrelOS also has an MCP server at `http://192.168.100.59/mcp` (bearer token from umbrel's
  settings; the current token is read-only: system info, resources, OS update check, apps, VMs).
- Phone pushes: `script.notify_push` → `notify.mobile_app_xiaomi13` (respects quiet hours
  22:30–07:00). ntfy was removed 2026-09-17.
- 6 automations: washing-machine start/end, backup-failed alert, PC-action confirmation timeout,
  keep-brain-awake (wakes the gaming PC when `input_boolean.jarvis_always_ready` is on), notify-bridge relay.
- Voice assistant details (pipeline, confirmation gate, memory file, quiet hours): `homeassistant/AGENT.md`.

## Rules for agents working here

1. **Never print or copy secrets**: `*/.env`, `homeassistant/config/secrets.yaml`, `/etc/synology.cred`,
   `~/.config/clothes/*`, `infra/letsencrypt/acme.json`, `vaultwarden/data/`,
   `space/data/space.sqlite` (HA token, sessions).
2. Ask the user before anything destructive or user-visible: deleting data, `docker compose down -v`,
   pruning volumes, changing router-facing ports, restarting HA during the day, powering hosts off.
3. Do not make `*.bak` copies: `git diff` / `git commit` in `~/homelab` instead (commit only your own changes,
   other agents may be mid-edit). Validate (`docker compose config -q`,
   YAML parse) before restarting a service.
4. Keep HA, voice ports and Prometheus off the public internet.
5. Prefer `sudo docker compose -f <dir>/docker-compose.yml …` over raw `docker run`.
6. Remember watchtower: a container may have changed version overnight; read its logs first.
7. Git: push only when the user asks, and then always to both Forgejo (`git.misaligned.dev`, remote usually `forgejo`)
   and GitHub (usually `origin`).

## Open items / leftovers (as of 2026-10-12)

- Jellyfin/*arr see empty media folders: the media was not migrated (user's choice) and dell, which
  had the only copy, was wiped on 2026-10-12. It is gone; *arr may re-download monitored titles.
- `homeassistant/AGENT.md` stale bits: `binary_sensor.jarvis_brain` + its automation were **removed**
  2026-10-11; ntfy (`127.0.0.1:8880`, topic `home`) no longer exists — pushes go via the HA mobile app.
  `infra/dynamic/homeassistant.yml` says Technitium answers ha.misaligned.dev with the LAN IP; on
  2026-10-12 it returned Cloudflare IPs (no LAN override).
- Gaming-PC telemetry sensors in HA log "could not convert 'None'" while that PC is off — expected.

## No rollback any more

dell (the old ppf) was wiped on 2026-10-12, so there is no fallback copy of the pre-move homelab.
The only other copies are the nightly Synology backup (`/mnt/synology/Backups/ppf-server/`, written by
this host since 2026-10-12, by ppf before that) and `_dumps/`. Migration scripts and logs for the record:
`~/cutover-jarvis.{sh,log}`, `~/jarvis-prep.{sh,log}`.

## Change log
- 2026-12-23 (T3 Code server + 5 providers): installed T3 Code nightly `0.1.18-nightly.20261223.6683` as ocino user unit `t3code.service` (active/enabled, `~/.local/bin` PATH drop-in, `0.0.0.0:3773`, T3 Connect ON, local network on with pairing code); enabled and signed in claude 2.1.346 (Claude Pro), codex 0.180.0 (ChatGPT Go), agy 1.5.30 (Google AI Pro), opencode 2.6.7 (GitHub Copilot), pi 1.11.0 (OpenRouter key copied from laptop); settings `~/.t3/userdata/settings.json`. Revert: `systemctl --user disable --now t3code.service`; `rm -f ~/.config/systemd/user/t3code.service ~/.config/systemd/user/t3code.service.d/path.conf; rmdir ~/.config/systemd/user/t3code.service.d; systemctl --user daemon-reload`; `rm -rf ~/.t3 ~/.local/bin/t3`; `npm uninstall -g @openai/codex @opencode/cli @earendil-works/pi-coding-agent`; optionally `claude auth logout`, `codex logout`, `agy` logout and remove `~/.pi/agent/auth.json`. Original settings.json had only providerDisplayNamesMigrated, githubStarPromptDismissed, idleCompaction.
- 2026-12-16 (Minecraft back): friends could not join atm.misaligned.dev (mc-router: "Unable to find registered backend"). Cause: the 2026-12-13 cleanup removed the stopped `atm10` and `minecraft` containers + images, and mc-router's auto-scale only starts containers that exist. Fix: `sudo docker compose up -d` in `minecraft-atm10/` (compose file is `compose.yml`); world data untouched (last save 2026-12-02). The 48 'Tried to load invalid item' errors at boot are old (same count in the 2026-12-02 logs). BMC5 (`minecraft/`) is still removed; same command in `minecraft/` brings it back. Guard: `bash-guard.sh` now blocks Claude from pruning stopped containers or removing the Minecraft ones.
- 2026-12-15 (hermes cron fix): "mail + slack watcher" (ef16f225c3c6) kept failing or ending [SILENT] without real checks: the agent made up its own queries, e.g. Gmail `newer_than:35m` (= 35 *months*) with full bodies and Slack searches that pulled the whole day, ~590 KB, and then tried execute_code (blocked in cron). Prompt now fixes the exact calls: FETCH_EMAILS `in:inbox newer_than:1d`, 20, verbose/include_payload false; SEARCH_MESSAGES `after:<yesterday>`, 30, no auto_paginate; then filters to the last 35 min itself. Edited with `docker exec hermes hermes cron edit … --prompt`; the old prompt is in any older `data/cron/output/ef16f225c3c6/*.md`. Test run: 1.3 KB result, clean.
- 2026-12-14 (Synology full): the Synology share (300 GB quota) hit 100 % in the 02:00 backup. Cause: the CIFS share drops mtimes on rsync's temp-file+rename, so every file was recopied nightly; since the 2026-12-13 `changed/` retention, that put a second copy of all of immich (123 GB) in `changed/2026-12-14/`. Fix: `--inplace` on all ppf-backup rsyncs (commit 2f46348), one-time `rsync -c` pass to repair the mirror's mtimes, `mkdir -p Backups/p620` (the p620 pull had failed on the missing parent).
- 2026-12-13 (cleanup, pre-reboot): removed `voice/` (models only; code in git history), stopped containers atm10/minecraft/n8n-sandbox-certs removed (data + compose kept: `docker compose up -d` in `minecraft/` or `minecraft-atm10/` restores), `docker image prune -a` + builder prune freed 71 GB. Container list before reboot: `/home/admin/reboot-check/`.
- 2026-12-13 (cleanup, problem 3): central logs. `monitoring/` now also runs `loki` (30-day retention, data `monitoring/data/loki`, port 3100 bound to 192.168.100.15 only for LAN pushes) and `alloy` (ships every container's logs + max's journal). Grafana has a `Loki` datasource: Explore -> Loki -> `{container="traefik"}` or `{host="max",unit="docker.service"}`. p620 forwards its whole journal via rsyslog (`/etc/rsyslog.d/90-loki.conf` on p620, disk queue) to Alloy's syslog listener 192.168.100.15:1514: `{host="p620",app="llama-swap"}`.
- 2026-12-13 (cleanup, problem 2): ppf-backup moved into git (`scripts/`), keeps overwritten/deleted files 7 days, now includes *arr configs and p620 home, fixed the Prometheus exclude (wrong path, ~0.5 GB/day mirrored). New alerts BackupFailed/BackupStale/BackupTargetFull via node-exporter textfile collector.
- 2026-12-13 (cleanup, problem 1): `~/homelab` put under git (whitelist `.gitignore`); 499 `*.bak*`/`*.pre-*` files and dirs archived to Synology `Backups/homelab-bak-archive-20261213.tar.gz` and deleted. Rule 3 now says commit, not `.bak`.
- 2026-12-13 (hermes, wave 4): Vex codes itself by default; hand-offs (user-requested, Claude Code + Antigravity CLI `agy`) via `/home/ocino/vex-handoff/{inbox,running,done,work}` (inbox/running/done mode 777, mounted rw into hermes at `/handoff`). User unit `vex-handoff.path` (ocino, DirectoryNotEmpty inbox) → `vex-handoff.service` → `~/bin/vex-handoff-run.py`: runs `claude -p` / `agy -p` with `--dangerously-skip-permissions` as ocino (passwordless sudo = root-equivalent), one at a time, 2 h timeout, result in `done/<id>.md`. Hermes cron "hand-off notifier" (every 1m, --no-agent, `data/scripts/handoff-watch.py`) pushes start/finish. Mail watcher renamed "mail + slack watcher" (Slack via Hermes Connections, DMs + mentions). Sources in the jarvis repo `hermes/`.
- 2026-12-13 (hermes, wave 3): event pings. Cron "school watcher" every 5m: pre-run script `data/scripts/events-watch.py` asks personal-bridge (hermes joined network `bigg`) for new EduPage updates, timetable changes and cancelled lessons; no news → `{"wakeAgent": false}` (no LLM call), else the agent judges and pushes. EduPage login in `data/credentials/vex-watch.json` (0600, typed by the user via `data/scripts/set-secret.py`); state `data/plugin-data/events-watch.json`. Cron "gmail watcher" `*/30 7-22 * * *` (--continuity): agent reads Gmail through the ChatGPT connector `connectors__gmail__FETCH_EMAILS` (comes with the openai-codex sign-in), pushes only mail from people/school/jobs, else [SILENT]. Slack: no connector visible to Vex yet.
- 2026-12-13 (hermes, wave 2): agent renamed **Vex** (personality in `hermes/data/SOUL.md`, source copy in the jarvis repo `hermes/SOUL.md`). Read-only mounts: `/home/ocino/ObsidianVault` → `/knowledge/vault`, `homelab/AGENTS.md` → `/knowledge/homelab-AGENTS.md` (keep editing AGENTS.md in place; replacing the file breaks the single-file mount). Web: `web.search_backend` searxng (`SEARXNG_URL=http://searxng:8080`), `web.extract_backend` firecrawl (`FIRECRAWL_API_URL=http://firecrawl-api-1:3002`). Homelab: new container `vex-dockerproxy` (tecnativa socket proxy, CONTAINERS=1 + ALLOW_RESTARTS=1, POST=0) on internal network `vex-docker` shared only with `hermes`; Hermes cron "homelab watchdog" every 5m runs `data/scripts/homelab-watch.py` (--no-agent): restarts unhealthy containers (max 3/h each), pushes to the phone only for crash loops or repeat failures; log `data/logs/homelab-watch.log`.
- 2026-12-13 (hermes, wave 1 of the Big G replacement): new `hermes/` stack = Hermes Agent (Nous) container `hermes`, image `hermes-agent-push:local` (official `nousresearch/hermes-agent` + pywebpush/dnspython via `hermes/Dockerfile`; watchtower off: rebuild after pulling a new upstream image). Brain: default `gpt-6-luna` via the user's ChatGPT Go sign-in (provider openai-codex, ~6 months; switch back to p620 when it ends); second provider `p620` = llama-swap `qwen4-35b` (uncensored use; `agent.reasoning_overrides` qwen4-35b: low, its template rejects medium). Public: `hermes.misaligned.dev` = gateway API :8642 (bearer `API_SERVER_KEY` in `data/.env`), `hermes-app.misaligned.dev` = webapp/dashboard :9120 (basic sign-in, user `lukas`; password set by the user, not stored on disk). Phone app: Ares (Play Store). Push: official `hermes-mobile-app-connector` → Ares push relay (plugin `data/plugins/ares-push-relay`, source `hermes/ares-src`) on 127.0.0.1:8651 inside the container, run by the s6 service `ares-relay` baked into the image (`hermes/ares-relay-run`); health `docker exec hermes curl -s 127.0.0.1:8651/health`. Phone paired from Ares Settings → Notifications. Community `mobile-push` plugin installed but disabled. ntfy was tried and removed the same day (user rejected it). Big G (n8n) + Open WebUI still run in parallel until the replacement passes a week.
- 2026-12-13 (online-firma -> max only): online-firma `LOCAL_URL` now `http://172.22.0.1:8400` (max llama-swap-sub, qwen38-27b-gsq-iq3xxs); `LOCAL2_URL` removed, so p620 is no longer used by online-firma (backup `online-firma/docker-compose.yml.bak-max-only-20261213`). `p620-tunnel` container still runs but is unused. Note: max has ~1/3 of p620 context; only 1 of 622 past local jobs had >8 pages. p620 llama-swap is being cut to qwen4-35b + comfyui (agentic eval 2026-12-13: qwen4 beat swift15).
- 2026-12-13 (firecrawl added, user request): new compose project `firecrawl/` (prebuilt images, upstream compose minus FoundationDB), api bound to 127.0.0.1:3002, search via searxng. Laptop Claude Code reaches it through MCP over ssh (`firecrawl/mcp`). Backup `AGENTS.md.bak-firecrawl-20261213`.
- 2026-12-13 (jarvis voice + lecture notes dropped, user request): removed `jarvis-lab` (compose down) and `jarvis-satellite` (compose down + image `jarvis-satellite:local`); dirs `jarvis-lab/` and `voice/satellite/` archived to `/mnt/synology/Backups/jarvis-voice-removed-20261213.tar.gz`, then deleted; ufw rules 8770 + 8099 (LAN) deleted. The rest of `voice/` (wyoming, already off) and HA's `conversation.jarvis` untouched. The `lecture-*` stack (lecture-notes/-whisper/-ollama) was already gone (no containers, dirs, images or volumes left). Backup `AGENTS.md.bak-jarvis-voice-removed`.
- 2026-12-12 (online-firma - p620-tunnel reconnect loop & Forgejo sync): wrapped `online-firma-p620-tunnel` `ssh -N` in `online-firma/docker-compose.yml` in a `sh` reconnect loop (`ConnectTimeout=5`, `TERM`/`INT` trap, single-line disconnect log, 30s silent retry; backup `docker-compose.yml.bak-tunnel-loop-20261212`) so powering off `p620` does not exit-255 crash-loop or spam Space Docker crash notifications; auto-reconnects within 30s when `p620` wakes. Committed all Dec 5-10 prod updates + tunnel fix in `online-firma` (`7c290d0`) and pushed to Forgejo `lunix/online-firma`.
- 2026-12-05 (max reboot + online-firma shared reading queue, user's OK): max rebooted 11:27 because NVIDIA userspace 595.112 did not match the loaded 595.99 module (nvidia-smi failed); afterwards GPU OK, same 66 containers, llama-swap-sub active. Then deployed `online-firma/server.js` + `CHANGELOG.md`: p620 and max take from one queue, documents over 8 pages only p620 (backups `*.bak-spolrad-20261205`, DB `data/online-firma.db.pred-spolrad-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - upload card with cancel): deployed `server.js`, `redesign/records.js`, `upload.js`, `app.js`, `index.html`, `CHANGELOG.md` (backups `*.bak-bublina-20261205`, DB `data/online-firma.db.pred-bublina-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - upload question cross centred): deployed `redesign/upload.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-stred-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - upload question cross circle): deployed `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-kruh-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - upload question cross): deployed `redesign/upload.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-krizik-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - reading queue order): deployed `redesign/records.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-rad-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - cut uploads to the receipt): new `redesign/crop.js`; deployed it with `redesign/upload.js`, `server.js`, `CHANGELOG.md` (backups `*.bak-crop-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - VAT payer row layout): deployed `redesign/company.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-riadok-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - VAT payer tick boxes): deployed `redesign/company.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-ck-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - VAT payer per company with a from-date): deployed `server.js`, `pohoda.js`, `invoicepdf.js`, `redesign/company.js`, `records.js`, `invoices.js`, `CHANGELOG.md` (backups `*.bak-dph-20261205`, DB `data/online-firma.db.pred-dph-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - original readings kept): table `reads` in the DB, report `online-firma/tools/opravy.mjs`; deployed `server.js`, `tools/opravy.mjs`, `CHANGELOG.md` (backups `*.bak-reads-20261205`, DB `data/online-firma.db.pred-reads-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - receipt number from 'c. bloku'): deployed `extract.js`, `CHANGELOG.md` (backups `*.bak-cislobloku-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - scan magnifier beside the form): deployed `redesign/records.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-lupa2-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - scan magnifier): deployed `redesign/records.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-lupa-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - number length check): deployed `receipt-check.js`, `redesign/records.js`, `index.html`, `CHANGELOG.md` (backups `*.bak-dlzka-20261205`, DB `data/online-firma.db.pred-dlzka-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - KV DPH list for received documents): deployed `redesign/connect.js`, `records.js`, `invoices.js`, `CHANGELOG.md` (backups `*.bak-kvprij-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - receipt VAT summary table): deployed `redesign/records.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-sumar-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - receipt VAT column + KV DPH A2ST): deployed `redesign/index.html`, `redesign/connect.js`, `CHANGELOG.md` (backups `*.bak-kv-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - upload asks): two or more files at once now ask 'one document or each separately'. Deployed `server.js`, `redesign/upload.js`, `redesign/index.html`, `CHANGELOG.md` (backups `*.bak-split-20261205`, DB `data/online-firma.db.pred-split-20261205`). Not committed to git yet.
- 2026-12-05 (online-firma - reading on p620 and max at once): new env `LOCAL2_URL=http://172.22.0.1:8400` (llama-swap-sub on max) is a second queue; JPG uploads are read on max, everything else on p620, max falls back to p620 if unreachable. Details `online-firma/CHANGELOG.md`. Deployed `server.js`, `extract.js`, `docker-compose.yml`, `CHANGELOG.md` (previous versions `*.bak-max-20261205` = git HEAD 8356c9e; DB copy taken after the deploy `data/online-firma.db.po-max-20261205`). Not committed to git yet.
- 2026-12-05 (voice - whole voice stack off, user request: no voice even when petko is on): `wyoming-whisper-router`, `wyoming-piper`, `wyoming-openwakeword` stopped and removed; all services in `voice/docker-compose.yml` now have `profiles: [off]` (backup `.bak-voice-off-20261205`, data and images kept). Do not start them without the user asking. HA Wyoming entries and the Jarvis pipeline STT/TTS are unavailable; text chat is not affected. Nothing was changed on petko itself. Back: `docker compose --profile off up -d` in `voice/`.
- 2026-12-05 (voice - wyoming-whisper switched off, user request): container `wyoming-whisper` (faster-whisper medium on the 5070 Ti, ~2 GB VRAM) stopped and removed; in `voice/docker-compose.yml` it now has `profiles: [off]` and `whisper-router` no longer `depends_on` it (backup `.bak-whisper-off-20261205`; data in `voice/whisper` and the image kept). The router still forwards to petko 192.168.100.23:10300, so HA Jarvis speech-to-text works only while petko is on. The HA Wyoming entry on 127.0.0.1:10300 (`stt.faster_whisper`, used by no pipeline) stays unavailable. Back: `docker compose --profile off up -d whisper`.
- 2026-12-04 (p620 - Qwen4 bigger quants + eval): added llama-swap ids `qwen4-35b-q4kxl` (UD-Q4_K_XL, port 8344, 201k ctx, 122 tok/s) and `qwen4-35b-q6kxl` (UD-Q6_K_XL, port 8345, 150k ctx, 107 tok/s): all MoE experts in RAM + GPU expert cache (`-cmoe --moe-cache-mib 14000/15000 -t 32`), same Q8_0 n-gram table + MTP-2 + vision as `qwen4-35b`. Config backup `config.yaml.bak-qwen4-big-20261204`. Eval (MMLU-Pro 140, MATH L5 40, bench-suite, KLD sk/en, Slovak by hand) in vault `Brain/AI/qwen4-35b-eval-2026-12-04.md`, raw in p620 `~/qwen4-eval/`. Verdict: IQ4_XS stays the default. `qwen4-35b-q6kxl` was then removed at the user's request (entry + 30 GB weights; config backup `config.yaml.bak-rm-q6kxl-20261204`).
- 2026-12-04 (POHODA agent alert): Prometheus rule `PohodaAgentSilent` (new group `business` in `monitoring/prometheus/alerts.yml`, warning, `for: 30m`): fires when `time() - onlinefirma_pohoda_agent_last_seen_seconds{agent="SRV01"} > 86400` or the series is absent. The metric is served by homelab-ops `GET /metrics` (no auth, only agent names + last_seen read from `online-firma/data` ro) and scraped as job `homelab-ops` (30 s). Delivery unchanged: Alertmanager receiver `whatsapp` -> n8n "Big G: server alerts" -> Big G -> Telegram. online-firma used to write `agents.last_seen` only on SSE connect/close, claim and result (a healthy stream stayed up 23.9 h on 2026-12-03/04), so with the user's OK `server.js` now refreshes it every 5 min for connected agents (commit 8356c9e on Forgejo `lunix/online-firma`; copy it to the Windows source too). Backups `*.bak-pohoda-alert` (homelab-ops app.py/test_app.py, prometheus.yml, alerts.yml, this file, online-firma/server.js).
- 2026-12-04 (online-firma POHODA number clash): import errors "Doklad so zadaným číslom už existuje" now settle themselves: the server asks POHODA for that agenda's documents, adopts its own earlier import (same number + date) or gives a not-yet-mailed issued invoice the next free number and resends. Stuck record 221 (TEST, s.r.o.) went in as 26004 (POHODA id 14); open POHODA errors 0. Details `online-firma/CHANGELOG.md`, commit 62d042d (Forgejo). Windows source copy C:\Projekty\online-firma needs this change pulled in before the next scp deploy.
- 2026-12-04 (TorrentByte): Prowlarr indexer TorrentByte (id 25, public DHT crawler, torrentbyte.cc) **disabled** (enable=false, synced to Sonarr/Radarr): its origin has been down since 2026-11-30 15:23 (behind Cloudflare: FlareSolverr solves the challenge, then the site answers 502 Bad gateway on / and an Apache 403 on search; 0 grabs). Cleared the "Indexers unavailable >6 h" warning in Sonarr, Radarr and Prowlarr. Re-enable in Prowlarr if the site comes back.
- 2026-12-04 (p620 - Qwen4-35B-A3B): New llama-swap id `qwen4-35b` on p620 (port 8340): unsloth UD-IQ4_XS (`/mnt/models3/new/qwen4-35b`, now `/mnt/models/llms/qwen4-35b` since the 2026-12-19 consolidation, SHA-256 checked) + Q8_0 n-gram/engram table loaded via `--ple` and kept in RAM (`-ot per_layer_token_embd=CPU`), built-in MTP head at depth 2, mmproj-F16 vision, `--fit` = 91k ctx at 23.2 GB VRAM. Needs the new build `~/llama.cpp-b12977` (macro `llama4`; Qwen4 = PR #33626); all other models stay on b12557. 158 tok/s / prefill 3.9k (qwen38-27b-gsq-iq3xxs: 74 / 1.2k). MTP sweep: none 120, depth 1 133/165, depth 2 127/179, depth 3 110/167 (prose/code). Config backup `config.yaml.bak-qwen4-20261204`. apt `aria2` installed on p620 (HF Xet downloads hit 429s on release day; aria2c -x16 on the resolve URLs ran at ~70 MB/s).
- 2026-12-02 (round 7 - online-firma non-breaking prod hardening): Applied zero-behavior-change prod upgrades to `online-firma/` (all existing backups preserved + new `*.bak-prod-opt-20261202`; full details in `online-firma/CHANGELOG.md`): Watchtower opt-out on `online-firma` & `online-firma-p620-tunnel`, pre-baked `Dockerfile.tunnel` (`online-firma-p620-tunnel:local`, no runtime `apk`), Docker healthcheck (`/api/version`) + Uptime Kuma monitor #26 (`https://online-firma.sk/api/version`, backup `kuma.db.bak-onlinefirma-20261202`), graceful `SIGTERM`/`SIGINT` shutdown with WAL checkpoint, `PRAGMA busy_timeout=5000` + `synchronous=NORMAL`, per-IP+email login throttling (10/10m -> 429) + 256-char scrypt DoS cap, SHA-256 hashed `sessions.token` with dual-lookup backward compatibility, in-memory static cache + `ETag`/`304`, prepared-statement cache + `jobs_status_created`/`sessions_expires` indexes, and a single 3s transient retry in `extract.js`. Verified `online-firma` healthy, `ETag`/`304` live, `p620-tunnel:18000` HTTP 200 (`qwen38-27b-gsq-iq3xxs`), and pushed to Forgejo `lunix/online-firma`.
- 2026-12-02 (round 6 - revert online-firma & p620 always-on): Reverted `online-firma/docker-compose.yml` byte-for-byte to pre-session prod (`docker-compose.yml.bak-bind-20261202`: `LOCAL_URL=http://p620-tunnel:18000`, `online-firma-p620-tunnel` sidecar, `8780:8780`; pushed `d818fa8` to Forgejo) and verified `http://p620-tunnel:18000/v1/models` (HTTP 200, `qwen38-27b-gsq-iq3xxs` present) + `https://online-firma.sk/` (HTTP 200). Removed `p620-idle-sleep.timer`, `p620-idle-sleep.service`, and `/usr/local/sbin/p620-idle-sleep` on `p620` (S3 suspend hung on resume) and masked `sleep.target`, `suspend.target`, `hibernate.target`, and `hybrid-sleep.target` so `p620` stays running 24/7.
- 2026-12-12: OmniRoute free providers: tested every keyless catalog entry via the REST API; only AI Horde (`aihorde`, anonymous key `0000000000`) answers chat. UncloseAI (public beta closed), Pollinations (now needs key), PublicAI, freemodel-dev, StepFun, Inference.net, Reka, SenseNova, SparkDesk, Liquid, Baichuan, MonsterAPI fail with 401 and were removed; scraper providers (DuckDuckGo-web, Cloudflare Playground, T3-web, Blackbox) skipped on ToS. Created OmniRoute API key `n8n`, stored in `omniroute/n8n-api-key` (600).
- 2026-12-02 (round 5 - OmniRoute, HA Jarvis & kernel reboot): Wired local LLM providers into OmniRoute (`max:20128`) via its REST API: `max-5070ti` (prefix `max`, `http://172.22.0.1:8400/v1`, active local connection) and `p620-3090` (prefix `p620`, `http://192.168.100.68:8000/v1`, active local connection). Migrated Home Assistant voice brain `conversation.jarvis` off petko Ollama (moved to `conversation.jarvis_petko_ollama`) onto max's always-on RTX 5070 Ti via HA's built-in `llama_cpp` integration (`http://127.0.0.1:8400/v1`, model `qwen38-27b-gsq-iq3xxs`, same Slovak Jarvis prompt + `llm_hass_api: ["assist"]`; backups `.bak-jarvis-5070ti-20261202`). Rebooted both p620 and max into kernel `7.0.0-44-generic` (cleared `reboot-required` on both; disabled obsolete `llama-cpu.service` on p620 so `systemctl --failed` is empty on both hosts). Verified post-reboot: all 8 models on p620 `:8000` (RTX 3090 persistence + 285W cap, `Wake-on: g`, `p620-idle-sleep.timer`), all 5 models on max `:8400`, 69/73 Docker containers healthy/running (only expected `minecraft`/`atm10`/`jarvis-satellite`/`n8n-sandbox-certs` exited, 11 GiB RAM used / 0 swap), OmniRoute + `online-firma` + HA Jarvis live GPU smoke test passed (~74 t/s on 5070 Ti alongside `wyoming-whisper`).
- 2026-12-02 (round 4 - AI lab): Dual-GPU optimization across max (RTX 5070 Ti) and p620 (RTX 3090). max: enabled NVIDIA persistence mode (`nvidia-persistenced-pm.service`); upgraded `llama-swap-sub` (`:8400`, bound `0.0.0.0` with ufw allow from `172.22.0.0/16` + `192.168.100.0/24`) to serve `qwen38-27b-gsq-iq3xxs` (**114 t/s** on 5070 Ti), `hauhau-gemma-e4b` (137 t/s, 2 slots, lossless f16 KV + vision), `spark-x26-4b` (188 t/s, 4 slots), plus CPU-only `bge-m3` (`/v1/embeddings`) and `bge-reranker-v2-m3` (`/v1/rerank`, 0 MiB VRAM); pruned unused Mellum/SenseNova GGUFs (13 GB); offloaded `online-firma` (`LOCAL_URL=http://172.22.0.1:8400`) and removed `online-firma-p620-tunnel` (backup `.bak-maxgpu-20261202`); verified `omniroute` reaches both `http://172.22.0.1:8400/v1` and `http://192.168.100.68:8000/v1` (HTTP 200). p620: pruned catalogue to 8 core models + `comfyui` (~600 GB freed), removed all aliases, unified on `llama.cpp-b12557`, tuned CUDA graphs / `--no-warmup` / `-b 4096 -ub 1024` / GPU-native MTP-4 + DRY sampling / `--parallel 4` (spark) & `--parallel 2` (gemma-e4b), verified PCIe Gen 4 x16, set 285W efficiency power cap + persistence mode (`nvidia-persistenced-pm.service`), enabled WoL on `enp1s0` (`wol-nic.service`), bound `llama-swap :8000` for max via ufw, and installed 60-min idle auto-sleep (`p620-idle-sleep.timer`, override `/tmp/no-sleep`).
- 2026-12-02 (round 3): Closed Vaultwarden public signups (`SIGNUPS_ALLOWED=false`, backup `.bak-nosignup-20261202`); bound `online-firma` :8780 and `technitium` :53443 to `127.0.0.1` (backups `.bak-bind-20261202`); retired legacy `banka-do-pohody.service` on :8781 and removed its ufw rule; installed and enabled `fail2ban` for host `sshd` (`/etc/fail2ban/jail.d/sshd-homelab.conf`, ufw banaction, LAN ignored); removed `minecraft-atm10/atm100.zip` (2.7 GB) and archived/pruned 27 `online-firma.db.pred-*` snapshots to `/mnt/synology/Backups/online-firma-pred-dbs-20261202.tar.gz`. Verified `mc-router` auto-scaled down both `minecraft` and `atm10` after 15 min idle (max RAM used dropped 33G -> 13G, 48G available).
- 2026-12-02 (round 2): Watchtower opt-outs + `mem_limit` caps added to `vaultwarden` (512m), `n8n` (2g), `mailserver` (1g), `technitium` (1g), `jellyfin` (4g), `prometheus` (2g), `grafana` (1g), `uptime-kuma` (512m), `minecraft` (15g), `atm10` (13g), plus `mem_limit` on `immich_machine_learning` (4g), `wyoming-whisper` (4g), `bigg-browser` (2g), `tdarr-server` (2g), `tdarr-node` (4g), `mc-router` (256m) (backups `*.bak-opt-20261202`). GPU RTX 5070 Ti enabled for `immich_machine_learning` (`v3-cuda`, TensorRT/CUDA), `wyoming-whisper` (`lscr.io/linuxserver/faster-whisper:gpu`, `medium` Slovak), and `clothes-rembg` (`onnxruntime-gpu` 1.32.0 + cu12 libs in uv tool venv; unit backup `.bak-gpu-20261202`). Minecraft `mc-router` switched to Docker discovery (`IN_DOCKER=true`, `AUTO_SCALE_UP/DOWN=true`, `AUTO_SCALE_DOWN_AFTER=15m`, `group_add: [108]`) with `mc-router.*` labels on `minecraft` (default) and `atm10`. p620 `llama-swap` idle TTL set to `1800s` (30 min; backup `config.yaml.bak-ttl-20261202`). Cleanup: archived & pruned 111 `online-firma.bak-*` items into `/mnt/synology/Backups/online-firma-bak-archive-20261202.tar.gz`, initialized git in `online-firma/` (strict `.gitignore`, pushed private repo to Forgejo `lunix/online-firma`), removed unused `code/`, `navidrome/`, `jellyfin_automation/`, `media_automation/data/jellystat/`, removed plaintext key files (`context7-key`, `github-token`, `openrouter`) from `/mnt/synology/Backups/`, tightened `uptime-kuma` retention 180d -> 30d and vacuumed `kuma.db` (223M -> 144M). OS updates: `apt upgrade` + `autoremove` completed on max and p620 (both have kernel `7.0.0-44` + `libc6` pending reboot at user's convenience).
- 2026-12-02: Homelab optimization pass across max, p620, and cachyT15. max: added `immich-egress` bridge network to `immich_machine_learning` so Immich v3 can download OCR/CLIP/face models (was blocked on `immich-internal: true`, causing HTTP 500 on every upload; backup `immich/docker-compose.yml.bak-ml-egress`); enabled `n8n` execution pruning (`EXECUTIONS_DATA_PRUNE=true`, `EXECUTIONS_DATA_MAX_AGE=72`, `EXECUTIONS_DATA_PRUNE_MAX_COUNT=2000`, `DB_SQLITE_VACUUM_ON_STARTUP=true`; backup `n8n/docker-compose.yml.bak-prune-20261202`); updated `/usr/local/sbin/ppf-backup` (backup `.bak-opt-20261202`) with WAL-safe `sqlite3 .backup` for `online-firma/data/online-firma.db` into `_dumps/online-firma-*.sqlite3`, excluded postfix sockets / `*.sock` / Minecraft spark tmp-client, and treated rsync rc 24 as non-fatal; tuned `/etc/sysctl.d/99-homelab.conf` (`vm.swappiness=10`, `vm.vfs_cache_pressure=50`) and flushed 7.9 GiB swap back to RAM; capped journald at 500M (`/etc/systemd/journald.conf.d/99-size.conf`, freed ~3.5 GB); pruned dangling Docker images, build cache (`--keep-storage=5GB`), and `space:v10`–`v33` (keeping `v34`–`v38` + `latest`), freeing ~79 GB on `/`; tightened secret permissions to `600` on `immich/.env`, `media_automation/.env`, `technitium/.env`, `space/data/space.sqlite`, and `homeassistant/config/secrets.yaml`. p620: stopped orphaned Nov 20 `coder-cpu` `llama-server` on `0.0.0.0:8080`, tuned `vm.swappiness=10` / `vm.vfs_cache_pressure=50`, flushed 8 GiB swap to 0, cleaned pip cache, enabled `ufw` (22/tcp + LAN-only 8777/9101). cachyT15: renamed `~/Pictures/nemec/nemec_bonnie\.webp` -> `nemec_bonnie.webp` (fixing nightly CIFS rc 23 in `laptop-backup.service`), pruned 2 GiB uv cache.
- 2026-12-01: Big G made quieter (user: briefing was a wall of text, same things repeated every ~30 min). Workflow "Big G: server alerts" got a Code node "Only new alerts" (static data per alert fingerprint: a warning reaches Big G once per 24 h, critical once per 2 h, resolves only when critical, flaps stay quiet; the TorrentByte ArrHealthIssue flapping had produced 8 hand-offs). homelab-ops: shared 'told' log (`/told`, `state/pings.json`, 3 days; ping priority `log` for briefings/alerts), normal pings 4 -> 3/day. Big G re-checks facts and reads the told log before any proactive message; briefings max 6 one-line emoji-labelled items; check-ins 5 -> 2/day (13:00, 19:00); journal question merged into the 20:00 preview (21:30 task disabled). Backup `AGENTS.md.bak-bigg-quiet`, `homelab-ops/*.bak-told-log`.
- 2026-11-29: Big G scouting round: Gmail sorting into the user's existing `Sorted/*` labels (labels only, junk archived as before), personal-bridge `/gmail/search` + label encoding fix (`Sorted/Codes & Security` used to fail), homelab-ops deal searches + opportunities list, event watcher node "Bazos deals", Big G tasks Job scout (Mon/Thu 17:00), Opportunity scout (Wed 16:00), Money watch (Mon 08:00), LinkedIn draft (Fri 18:00), Vinted searches in the 08:30 price check. Social posts and Bazos/Vinted listings are drafts only (no logins to those sites). Backups: `AGENTS.md.bak-bigg-scouting`, `personal-bridge/*.bak-gmail-search`, `homelab-ops/*.bak-deals-opps`.
- 2026-11-29: Big G proactive round. homelab-ops: journal, state note, research queue, prices, ping budget, HA context/control (5 WoL switches only), security digest, watchdog thread (see services table). New Big G tasks: evening journal 21:30, nightly state note 23:30, overnight research 01:30 (report saved to Drive), price check 08:30, security digest Sun 10:00, self-review Sun 18:00. New n8n workflow "Big G: event watcher" (every 5 min, read-only: Gmail unread, EduPage, Slack DMs/mentions, online-firma, Sonarr/Radarr imports; dedup in workflow static data, a source's first run is recorded silently) hands new items to Big G's API channel as `[EVENTS]`. Backup: `AGENTS.md.bak-bigg-proactive`.
- 2026-11-29: Alertmanager no longer pushes straight to the phone (notify-bridge hook removed from receiver `whatsapp`, backup `alertmanager.yml.bak-nopush`). Alerts go to Big G, which pushes via homelab-ops `/push` → notify-bridge `/notify` only for problems it can't fix; if Big G is unreachable, workflow "Big G: server alerts" (error branch) forwards the raw alert to notify-bridge `/alertmanager`. Space hook unchanged. Big G's slack_search now calls Slack `search.messages` directly (n8n's Slack search node needs Slack's newer granular search scopes).
- 2026-11-29: `ppf-backup` now takes a WAL-safe `sqlite3 .backup` of n8n's database into `_dumps/n8n-*.sqlite` (kept 7, like Vaultwarden) and runs the homelab rsync with `--no-specials` (mail's socket files caused rc 23 every night). Backup of the old script: `/usr/local/sbin/ppf-backup.bak-n8n-snapshot`.
- 2026-11-29: Alertmanager has a third webhook (receiver `whatsapp`) to n8n workflow "Big G: server alerts" (`/webhook/bigg-alerts-…`, bearer token file `monitoring/alertmanager/n8n-hook.token`, owner 1000, 600; backup `alertmanager.yml.bak-bigg`). The workflow posts the alert to Big G's API channel (`/agent-webhook/<agent>/responses`, header key = n8n credential "big-g-api"); Big G investigates, fixes what it may and DMs Lukas. HA phone pushes via notify-bridge unchanged.
- 2026-11-29: homelab-ops mounts `online-firma/data` read-only for `/business/onlinefirma` (counts only, emails masked); also `/business/menufy` (public GitHub API + site check) and `/brain/week`. Big G: Friday 17:00 project report, long-term (episodic) memory, browser trimmed to 12 tools, effort cap (~6 tool calls).
- 2026-11-29: personal-bridge got `/drive/read` (Bearer = user's Google OAuth token passed per request by n8n; only calls googleapis Drive). Big G got Drive search/read/save-note and Contacts lookup.
- 2026-11-29: Big G tools for school (EduPage), Gmail, Google Calendar/Tasks, student-company Slack (read-only) added to the draft; empty n8n credentials imported for the user to fill (OpenRouter, EduPage, Gmail, Google Calendar, Google Tasks, Slack (student company)).
- 2026-11-29: personal-bridge + bigg-browser added (see services table); n8n joined network `bigg`. Big G got the browser as an MCP server (blocked tools: run_code_unsafe, file_upload, drop). Telegram session resets after 30 idle min (free Gemini 250K tokens/min was exceeded by long chat history).
- 2026-11-29: homelab-ops mounts `n8n/data` read-only for `/gemini/usage` (Big G's Gemini requests/tokens per day from n8n's agent_execution table; optional env GEMINI_LIMITS).
- 2026-11-29: Claude plan usage for Big G: `~/.claude/usage-tap.py` is now Claude Code's statusLine on max (saves 5h/weekly % + model per session to `~/.claude/usage/`, mounted read-only into homelab-ops as `/claude-usage`; endpoint `/claude/usage`, per-task usage on `/claude/tasks` and the Telegram push).
- 2026-11-28: AI Inbox fix: `claude --bg` now hands sessions to an on-demand Claude daemon, which systemd killed when the oneshot `ai-inbox.service` exited, so tasks silently never ran. `KillMode=process` added (source `Brain/tools/systemd/ai-inbox.service`, copy in `~/.config/systemd/user/`, backup `.bak-killmode`). Big G got read-only homelab access + news (homelab-ops), model now Gemini 3.5 Flash-Lite (3.6 Flash free tier = 20 requests/day).
- 2026-11-28: homelab-ops added (see services table) + n8n Agent "Max assistant" (Telegram bot, draft). Its token was imported into n8n with `n8n import:credentials` (never printed). Interview answers and build waves: `Brain/memory/n8n-automations.md`.
- 2026-11-28: n8n-sandbox added (`n8n-sandbox/`, from n8n's get-n8n-compose.yml, sandbox service 1.16.0). n8n joined network `n8n-sandbox`, got `traefik.docker.network=homelab` and env_file `sandbox.env` (N8N_INSTANCE_AI_SANDBOX_*, N8N_SANDBOX_SERVICE_URL/API_KEY). n8n's DB setting (sandbox off) overrides env, so it is switched on in n8n's UI. Backup: n8n/docker-compose.yml.bak-sandbox.
- 2026-11-24: wiki.misaligned.dev added (`wiki/`, Otter Wiki 2.27, port 8080 in container). Pages seeded from this file. First registered account becomes admin; registration should be disabled afterwards (DISABLE_REGISTRATION in settings.cfg).
- 2026-11-20: online-firma POHODA agent installed on SRV01 (192.168.100.40): C:\ProgramData\online-firma-agent (agent.ps1, setup.ps1, install.ps1, config.json, secret.bin = token + POHODA login, DPAPI LocalMachine, ACL SYSTEM/Administrators only). Windows PowerShell 5.1, no Node there. Scheduled task 'Online firma agent' (SYSTEM, at startup, restarts every 1 min). Agent id 1 'SRV01' (agenttoken.mjs --list). Starts in DRY mode (config.json dryRun=true: imports are only saved to dry\, lists are real POHODA exports). POHODA user for the agent not set yet (setup.ps1 -Pohoda, run on SRV01). Source: online-firma/agent/ in the project.
- 2026-11-20: online-firma POHODA link, phase 1 (web side): page POHODA per company (switch on, default codes per document type), document type Bloček (= POHODA cash voucher, expense), codes per record (predkontácia, členenie DPH, číselný rad, pokladňa), 'Odoslať do POHODY' -> records.pohoda_state queued/sending/done/error (locked in the web while queued/sending/done). Agent API for SRV01: GET /api/agent/events (SSE, ping every 25 s, verified through Traefik), POST /api/agent/claim, POST /api/agent/result; auth 'Authorization: Bearer <token>' from `docker exec online-firma node agenttoken.mjs "<name>"` (--list, --revoke <id>; only sha256 stored). Lists back from POHODA: predkontácie, číselné rady, členenie DPH, pokladne, bankové účty (tables pohoda_lists, pohoda_refresh). The agent itself (phase 2) does not exist yet. Backup before deploy: online-firma.bak-20261120-pohoda1.
- 2026-11-20: online-firma: Traefik basic auth removed again (user's request; Chrome dropped it on every app 401 and asked twice). The app answers 403 instead of 401 for 'not signed in' / wrong password. adduser.mjs --reset sets a new password; generated passwords are letters only (no digits, y/z, l/I/O). Sign-in attempts are logged (time, IP, status, e-mail).
- 2026-11-20: online-firma sign-up closed (only the first account of an empty DB may register; env SIGNUP=open re-opens it). New accounts: `docker exec online-firma node adduser.mjs <email> "<Meno>" [--company <id>] [--owner]` prints a generated password once. Since the same day the UI has Môj účet (#/ucet: name, password) and Používatelia (#/pouzivatelia): an owner adds a member and, for a new e-mail, creates the account and sees its generated password once.
- 2026-11-20: online-firma public at https://online-firma.sk (DNS at webglobe -> WAN IP, Let's Encrypt for bare + www). Extra Traefik basic auth (user test, online-firma/credentials.txt) until testing is done; app sign-up closed the same day (see below). Container joined network homelab (plus its default network for p620-tunnel).
- 2026-11-20: renamed to online-firma (UI "Online firma", POHODA XML application="Online firma") so it is not confused with a competing product on SRV01. Folder online-firma/, containers online-firma + online-firma-p620-tunnel, DB data/online-firma.db. Pre-rename backups: online-firma.bak-20261118, online-firma.bak-20261120.
- 2026-11-18: online-firma: redesign is now the only UI, on :8780 (UI_PORT/:8782 dropped). Added Vystavovanie faktúr (issued invoices) and per-record page storage (data/pages) for the Overiť znova re-read.
- 2026-11-18: online-firma upgraded: multi-user/multi-company app with SQLite (online-firma/data), server-side reading queue, bank profiles + balance repair, camt.053, redesign UI on :8782 (UI_PORT). New sidecar `online-firma-p620-tunnel` forwards to p620's llama-swap (127.0.0.1-only there) with the existing banka_p620 key, so p620 stays closed. Old folder kept as online-firma.bak-20261118.
- 2026-11-17: at the user's request removed (Sonarr/Radarr delete with files + their qBittorrent torrents) The Irregular at Magic High School, Link Click, Cyberpunk: Edgerunners, Monster and every anime without an English audio track (Monogatari, Blue Exorcist, Dead Account, Fena, Strike the Blood, One Piece Heroines). Anime left: Black Torch, Black Butler, Lazarus, Ghost in the Shell. Freed ~240 GB (649 -> 888 GB free). Not re-added: series were deleted without import-list exclusion.
- 2026-11-17: CZ/SK TV for user telka: `sonarr-czsk` container (media_automation, config in `config/sonarr-czsk`, backup `docker-compose.yml.bak-sonarr-czsk`), Prowlarr tag `czsk` + app "Sonarr CZ/SK", Seerr server "Sonarr CZ/SK" (not default; choose it in the advanced request dialog; backup `seerr/settings.json.bak-sonarr-czsk`). Jellyfin library ShowsCZSK (`/czsk-shows`) is enabled for telka only. Off Campus (tvdb 455086) added and its S01 pack grabbed from Sk-CzTorrent. The sktorrent tracker gave no peers through the gluetun VPN, so the 8 episodes (18 GB, 2160p, CZ/EN) were downloaded once with a throwaway aria2 container outside the VPN (user approved), then imported by Sonarr manual import (quality id 18 WEBDL-2160p, Czech) and the torrent is seeded by qBittorrent (category sonarr-czsk). Gotcha: Sonarr quality ids are 16/17/18/19, not the profile-group ids 1002/1003; a bad id in EpisodeFiles/History makes /episodefile return 500 (fix with sqlite while the container is stopped; backup config/sonarr-czsk/sonarr.db.bak-bad-quality). Jellyfin lists the show as "Na vejšce" (Czech title). Also `~/.claude/hooks/bash-guard.sh` no longer blocks the bare word `r` (laptop alias only).
- 2026-11-16: Claude Code on max got a Prometheus MCP (`prometheus-mcp-server`, uv tool, read-only, http://127.0.0.1:9090), ffmpeg (apt) + yt-dlp (uv tool) and `~/.local/bin/reel-watch URL|FILE [outdir]` (yt-dlp -> faster-whisper small on CPU -> transcript.txt + ~12 frames; `REEL_COOKIES` for Instagram). HA and Forgejo MCPs pending tokens.
- 2026-11-16: omniroute added (`omniroute/`, LAN-closed, for n8n). Claude Code on max got plugins: security-guidance, context7, ponytail (full), i-have-adhd, last30days, agent-browser, taste-skill; skills grill-me/grilling, agent-reach (uv tool) and agent-browser (npm -g to ~/.local, Chrome in ~/.agent-browser).
- 2026-10-21: jellystat + jellystat-db removed (compose + Homepage entry; backups `*.bak-remove-jellystat`; data dir kept).
  Vault git history started (`~/ObsidianVault/.git`); `Brain/tools/push-to-forgejo.sh` pushes repos to Forgejo.
- 2026-10-21: Forgejo made public (traefik.enable=true, 3300 host port removed). Cleanuparr first-run setup done (by the user).
- 2026-10-20: user `brain` removed again; vault + Syncthing moved to ocino. Claude Code agent for ocino
  (Remote Control server, AI Inbox, nightly brain job). Forgejo added (`forgejo/`).
- 2026-10-20: second brain: user `brain`, `syncthing@brain`, folder `obsidianvault` shared with
  cachyT15 (phone + p620 to follow). Plan: laptop `~/.claude/plans/sequential-fluttering-hollerith.md`.

- 2026-10-15: space v11: 3D VMs use QEMU's D-Bus display (`<graphics type='dbus'>` + gl + `<audio type='dbus'>` + ich9 sound) instead of VNC + egl-headless, for 60 fps consoles with sound; space converts old-style 3D VMs (and adds a qemu-vdagent clipboard channel to q35 VMs) when it starts them. Needed a new AppArmor drop-in `/etc/apparmor.d/abstractions/libvirt-qemu.d/space-dbus-display` (libvirt runs a per-VM dbus-daemon under the VM's profile; Ubuntu's profile lacked it). space's Dashboard reads app stats with the API keys Homepage already has: it resolves `{{HOMEPAGE_VAR_*}}` from the homepage container's environment at runtime (memory only, never written anywhere). Settings > Notifications can add an Uptime Kuma HTTP monitor per app (stops Kuma, backs up kuma.db as kuma.db.bak-space-<stamp>, inserts rows, starts it) -- not run yet, the user clicks it.
- 2026-10-14: space v10: qBittorrent opens inside space (router space-embed-qbittorrent + middleware of the same name in space-routes.yml: qBittorrent's own CSP kept, only frame-ancestors swapped; no qBittorrent config change). Tdarr 3.0: health checks enabled on Movies/Shows/Anime via its API (v3 shows "Some library queues won't be processed" without them); before-state saved in media_automation/tdarr-library-settings.bak-space-20261014-215747.json.
- 2026-10-14: space v9: VM consoles stream as video (WebRTC). New helper `/app/bin/space-stream` in the space image runs per viewer in the host network namespace (`nsenter -t 1 -n`), encodes with ffmpeg VAAPI on the iGPU (image now has intel-media-va-driver). No ufw or router changes. The user deleted their own VM `arch` themselves (confirmed).
- 2026-10-14: space v8: VM catalog (24 systems), 3D-accelerated Linux desktops. Installed qemu-system-modules-opengl, libegl1, libegl-mesa0, libgbm1, libgl1-mesa-dri (virgl/egl-headless) and genisoimage (cloud-init seed discs).
- 2026-10-14: space v7 = Phase 2 (VMs). Installed qemu-system-x86, qemu-utils, libvirt-daemon-system/clients, ovmf, swtpm(-tools), dnsmasq-base (user approved). libvirt network `default` redefined without DNS (Technitium owns :53); backup /etc/libvirt/space-backups/net-default.xml.bak-space.
- 2026-10-14: space v6 (Phase 1 done: compose/.env editor, updates, per-app access control, HA, Machines, Prometheus history). Alertmanager now also posts to space (second webhook in receiver whatsapp); Uptime Kuma got a default webhook notification "space" (Kuma has no monitors yet). Backups: alertmanager.yml.bak-space, kuma.db.bak-space.
- 2026-10-14: space v5 (Umbrel-style Spotlight, lens-style glass refraction, icon packs, up to 8 widgets with drag-to-arrange). App-only change; no homelab config touched.
- 2026-10-13: space v4 (Monitor tabs for p620/dell via space-agent, widget picker, paged desktop).
- 2026-10-13: space v3 (desktop menu, shortcuts, file thumbnails, wallpaper library + Blender renders in /mnt/models2/render).
- 2026-10-13: space v2 (WebGL liquid glass, new wallpapers, versioned deploys); NVIDIA modules reloaded (595.91 -> 595.99, fixed "Driver/library version mismatch" without a reboot).
- 2026-10-12: space web desktop deployed (space.misaligned.dev, `/space`, `/mnt/models2/{home,vms,models}`, `infra/dynamic/space-routes.yml`).

- 2026-10-11: ppf → max cutover (scripts/logs `~/cutover-jarvis.*`, `~/jarvis-prep.*`).
- 2026-10-12: hostnames max / p620 / dell; dell Wake-on-LAN fixed in its BIOS (from Linux, dell-wmi-sysman);
  SSH keys-only; rpcbind off; HA's old power-off key for this host and `/etc/sudoers.d/ha-poweroff`
  removed; docker log caps + live-restore; HA 127.0.0.1 ban lifted; Traefik's stale `group_add: 102`
  dropped; every project recreated (`~/maint-2026-10-12.{sh,log}`).
- 2026-10-12: dell wiped to a bare Alpine (homelab data incl. the only media copy, docker, NFS/CIFS,
  Synology creds, keys and histories removed; OS, SSH, WoL and HA's on/off control kept).
- 2026-10-12: dell reinstalled remotely with umbrelOS 2.0.0 (raw image via bin456789/reinstall `dd`).
  Remote/phone access to umbrel (Tailscale vs public URL) postponed by the user.
- 2026-10-12: umbrel's dashboard made public at umbrel.misaligned.dev (user's request); protected by umbrel's own login.

## Virtual machines (libvirt, added 2026-10-14)
Managed from space (Virtual Machines app); plain libvirt underneath, so `sudo virsh list --all` etc. work.
- **Files:** disks `/mnt/models2/vms/disks/<vm>.qcow2`, installer ISOs `/mnt/models2/vms/isos/` (space downloads Ubuntu,
  Debian, Fedora, HAOS and Windows 11 there; Windows comes from Microsoft's official download API), scratch
  `/mnt/models2/vms/.space/`. UEFI vars in `/var/lib/libvirt/qemu/nvram/`, TPM state in `/var/lib/libvirt/swtpm/`.
- **Network:** NAT `default` (virbr0, 192.168.122.0/24). libvirt's own DNS is **disabled** because Technitium's
  docker-published :53 blocks dnsmasq; DHCP hands out 192.168.122.1 as DNS, which Docker DNATs to Technitium.
  libvirt uses the iptables backend and its LIBVIRT_FW* chains sit before DOCKER/ufw in FORWARD, so VMs have internet.
- **Domains** are defined by space: q35 + OVMF (`OVMF_CODE_4M.fd`, Windows: `OVMF_CODE_4M.ms.fd` + `OVMF_VARS_4M.ms.fd`
  Secure Boot + swtpm TPM 2.0), CPU **host-model** (not host-passthrough: the 270K Plus is hybrid and a passthrough guest
  crashed once), VNC on a per-domain **unix socket** (no TCP ports), space bridges it to the browser (noVNC).
  Metadata `<space:vm>` in the domain XML records the preset. Snapshots = internal qcow2 snapshots taken while off.
- **3D acceleration:** Linux desktop VMs get virtio-gpu with `accel3d` + `<graphics type='egl-headless'>` rendering on the
  Intel iGPU (`/dev/dri/by-path/pci-0000:00:02.0-render`, shared with Jellyfin QSV / Immich OpenVINO). `virsh screenshot`
  fails for those ("no surface"); space captures frames over the VNC socket instead.
- **Ready-made systems** (Ubuntu/Debian cloud images, Bedrock) boot with a cloud-init seed disc `disks/<vm>-seed.iso`
  (user + password from space, also stored in the domain's `<space:login>` metadata). Bedrock = Debian cloud image that runs
  the official hijack script on first boot. Retro systems (TempleOS, FreeDOS, ReactOS, 9front) use machine `pc` + SeaBIOS + IDE.
- **Console streaming (v9, v11):** 3D VMs: `space-stream` registers a D-Bus display listener on the VM's bus (`/run/libvirt/qemu/dbus/<id>-<vm>-dbus.sock`), imports each dmabuf frame into VAAPI and encodes it there; sound comes from the D-Bus audio listener as Opus. Other VMs: space opens one `space-stream` process per viewer: it reads the VM's VNC socket (~30 fps max, QEMU's VNC refresh), encodes H.264/H.265/AV1/VP9 with ffmpeg VAAPI on renderD129 (iGPU) and sends WebRTC over UDP from max's host netns, ephemeral ports **50000-50999**, srflx via stun.cloudflare.com. Direct path = hole punching (ufw lets the replies in as ESTABLISHED); if it fails the same video goes over the space WebSocket. It waits 600 ms before its first ICE check because some routers lock a port pair when the first packet comes from outside. Processes exit with the browser tab.
- The ISO cache in `vms/isos/` is shared by all VMs; deleting a cached ISO only means the next VM downloads it again.
- Rules: deleting a VM deletes its disk; ask the user first. Don't change the `default` network back to DNS-enabled.

## Minecraft (added 2026-10-12)
`minecraft/` = itzg/minecraft-server, TYPE=MODRINTH, pack better-mc-neoforge-bmc5 **v31** (MC 1.21.1, NeoForge), 12G heap, 5 slots, :25565 (ufw open). Data in minecraft/data. Watchtower disabled for it. Public name play.misaligned.dev must be a **DNS-only** (grey cloud) A record -> WAN IP; router needs TCP 25565 -> .15 (pending user).

**Hostname routing (added 2026-10-23):** `minecraft-router/` = itzg/mc-router, the only thing on host :25565. Maps `play.misaligned.dev` -> `minecraft` (BMC5, default for bare-IP joins) and `atm.misaligned.dev` -> `atm10` (All the Mods 10, NeoForge 21.1.228, 10G, data in `minecraft-atm10/data`, from the user's atm100.zip). Both servers join docker network `mcnet` and publish no ports. mc-router stops idle servers (it does not remove them) and starts them again on join, so **never `docker container prune` or remove the stopped `minecraft`/`atm10` containers**: without them nobody can join. Claude Code on max enforces this: `~/.claude/hooks/bash-guard.sh` blocks container/system prune and removing `atm10`/`minecraft` by name. Add a server = new container on `mcnet` + a MAPPING line. `atm.misaligned.dev` needs a DNS-only A record -> WAN IP. atm10 is still online-mode=true (pack default), no whitelist; BMC5 stays offline + whitelist.

## space (added 2026-10-12)
Web desktop for max at **https://space.misaligned.dev** (login = password + TOTP, single user). Source of truth:
the user's laptop repo `~/Projects/space`; deployed with its `deploy/deploy.sh` (rsync to `~/builds/space`, compose
build here). Don't hand-edit the deployed code or `space/docker-compose.yml` (deploy overwrites it, keeps `.bak-deploy`).
- Container `space` is **privileged + `pid: host`** on purpose: its Terminal app is a host shell (`nsenter` → `su - ocino`),
  it reads hwmon/GPU, manages containers via the docker socket and serves files from `/space` (the user's Home),
  `/mnt/models2/{home,vms,models}`, `homelab/data`, `/mnt/synology`, `homelab/`. Data (sqlite, account) in `space/data/`.
- It writes **`infra/dynamic/space-routes.yml`** (regenerated at start + every 10 min from Traefik's API):
  `space-embed-<app>` override routers (priority 1000, same service) that add middleware `space-embed` = strip
  X-Frame-Options + `CSP frame-ancestors https://space.misaligned.dev`, so apps open inside space windows; and
  `sp-<app>.misaligned.dev` routes for LAN-only apps (bazarr, tdarr, prometheus, alertmanager) behind
  forwardAuth to space. **Delete that file to undo all of it**; the original routers are untouched.
- **Versions:** every deploy is a git tag `vN` in the laptop repo and an image `space:vN` here (`space:latest` = running).
  Roll back: Settings > About in space, or `deploy/rollback.sh vN` from the laptop (= `docker tag space:vN space:latest`
  + `docker compose up -d --no-build` in `homelab/space`). Keep old `space:v*` images; they are the rollback points.
- **Wallpapers:** library in `space/data/wallpapers/{rendered,user}` (index.json each; user = uploads + Wallhaven
  downloads). `rendered` comes from Blender: workspace `/mnt/models2/render` (Blender 5.2.2 in `blender/`, NASA +
  Solar System Scope textures in `tex/`, scene scripts in `scripts/` = laptop repo `render/`, outputs in `out/`).
  Render: `scripts/run.sh earth saturn ...` (Cycles on the 5070 Ti via CUDA; OptiX lib not installed), publish:
  `sudo python3 scripts/publish.py`. Thumbnails (Files + wallpapers) are cached in `space/data/thumbs`.
- **space-agent** (laptop repo `agent/space-agent.py`, stdlib Python, port 9101, bearer token, allow-list
  192.168.100.15): p620 = system unit `space-agent` (/opt/space-agent, runs as nobody, token /etc/space-agent.env);
  dell = user unit of `umbrel` (~/.local/share/space-agent, token ~/.config/space-agent/token, linger enabled).
  space reads them via `SPACE_AGENTS` + `SPACE_AGENT_TOKEN` in `homelab/space/.env` (0600, not overwritten by deploys).
- **Compose editor (v6):** space can edit an app's `docker-compose.yml` / `.env` (app settings > Compose & .env). It validates with
  `docker compose config`, writes a timestamped backup next to the file (`<file>.bak-space-YYYYMMDD-HHMMSS`, newest 8 kept) and
  runs `docker compose up -d` only when the user clicks Apply. The watchtower toggle adds/removes
  `com.centurylinklabs.watchtower.enable=false` on the app's main service. Expect such edits and backups in project dirs.
- **Access per app (v6):** stored in space's DB and rendered into `space-routes.yml`: `space-embed-<app>` with `space-auth` (public host
  behind the space login, plus bridge router `space-bridge-<app>`) or `space-off-<app>` (host answers with a "turned off" page from space).
  Deleting `space-routes.yml` undoes it only until space regenerates the file (10 min); change the setting back in space instead.
- **Home Assistant token** (long-lived, created by the user) lives in `space/data/space.sqlite` (kv `ha`): treat that file as a secret.
- space-agent also reports p620's loaded llama-swap model (`llm` field, reads 127.0.0.1:8000/running).
- Notifications: docker events + webhooks `http://space:3000/hooks/<token>/{alertmanager,uptime,generic}` (token in space Settings).

## This laptop: cachyT15 (checked live 2026-10-19)

- ThinkPad T15, i5-10310U (4C/8T), 15G RAM, CachyOS, kernel 7.2.9-2-cachyos, swayfx 0.6 (sway 1.12) on Wayland, btrfs on one NVMe (`/` and `/home` share it: 237G, 66% used, 80G free). Docs elsewhere that say 84% are stale. Still mention it before anything that writes many GB.
- Login shell is **fish 4.9**. The agent Bash tool runs **zsh 5.9**: no word splitting on unquoted vars, unmatched globs error. Wrap real logic in `bash -c`.
- Aliases: `find`=`fd`, `ls`=`eza -al`, `vim`=`nvim`, `r`=`rm -rf` (never use). `command <name>` bypasses them.
- Packages: `paru` only. Python 3.14 + `uv`; never `pip install --user`. Node: v24 via Vite+ shim in fish, v26 at `/usr/bin/node` for non-fish parents; prefer `pnpm`. Also bun, deno, go, rustc (all `/usr/sbin`), `docker` at `/usr/local/bin/docker`. `paccache.timer` is enabled, btrfs scrub timer is not; no `swayidle` (no auto-lock).
- Dotfiles: **roost**. Edit `~/.roost/lunix/<app>/`, not the `~/.config` symlink. `~/.roost` has no git remote (last commit 2026-06-11). `~/.claude/` is not roost-managed.
- sudo has no tty: use `SUDO_ASKPASS` (zenity).
- Sway: `,` and `;` split commands even inside `exec`; single-quote them. `swaymsg -t get_config` does not prove a binding parses.
- Claude Code hooks in `~/.claude/hooks/`: `bash-guard.sh` (blocks `rm -rf`/`r`, warns when disk >= 85% before heavy installs/builds), `sway-check.sh` (runs `sway -C` after sway config edits). The GLiNER2.5 `decide-guard.sh` hook and `bin/decide` were removed 2026-12-13 (too noisy).
- Home Assistant MCP: `https://ha.misaligned.dev/api/mcp`, bearer token from env `HA_TOKEN` (the LAN IP is not reachable from here).
- This file is `~/Projects/jarvis/AGENTS.md`; `~/AGENTS.md` is a symlink to it. The same section is appended on max in `/home/admin/homelab/AGENTS.md`.

## lifeos (added 2026-11-18)
- 2026-12-23: Traefik basic auth replaced by per-user sign-in in the app (LIFEOS_USERS in the env file). Data ./data/data.db and ./data/users/<name>/. Shared cap LIFEOS_MONTHLY_CAP_USD=15.
- prototype.misaligned.dev → container `lifeos` (node:24-alpine, read-only, uid 1000) in ~/homelab/lifeos. Traefik basic auth (user lifeos, password in Vaultwarden), ratelimit, noindex.
- Code in ./app (copied from laptop ~/Projects/lifeos/prototype), data ./data/data.json, OpenRouter key in ./.env. Redeploy: scp server.mjs lib.mjs index.html artifacts.mjs to ./app, then docker restart lifeos.

## Wiki: update it when you finish (every agent, every machine)

wiki.misaligned.dev (Otter Wiki on max) is the source of truth for humans when no AI is around.
After any change to max, p620, dell, Home Assistant, the homelab repo or the jarvis repo
(skip only for read-only sessions):

Use `wiki` on cachyT15 (`~/.local/bin/wiki` -> `~/server/bin/wiki`, which safely quotes args and forwards `WIKI_AUTHOR` over SSH) or `~/bin/wiki` directly on max (do not `ssh max` from max). Sign entries with `--author <agent>@<host>` (works in fish, bash, and zsh) or `WIKI_AUTHOR=<agent>@<host>`.

1. **Commit** only your changes in the relevant git repo (`/home/admin/homelab` on max, `~/server` on the laptop) — don't sweep in unrelated WIP. Push only when asked.
2. **Agent log** (every change). The revert must be exact steps a human can follow without AI:
   `wiki --author <agent>@<host> log --machines "<machines changed, e.g. max, p620>" "<what changed>" "<how to revert>" "<why>"`
3. **Human pages**: bring the pages about what you touched up to date (`wiki ls`, `wiki cat "<Page>"`, edit, `wiki put "<Page>" "<msg>" < file.md` — always `cat` first so you don't wipe the page). For notable/user-visible changes (new service, machine/network/behavior change — skip tiny tweaks), add one plain-words line to `Changelog`:
   `wiki --author <agent>@<host> note "<what this is now, and why it is there>"`

If running from another machine without the `wiki` shim, call `ssh max 'WIKI_AUTHOR=<agent>@<host> ~/bin/wiki ...'` with `< file.md` outside the quotes and avoid unescaped `'`, `` ` ``, or `$` inside double quotes. When homelab architecture/services change on max, also keep `/home/admin/homelab/AGENTS.md` (and `~/server/docs/homelab-max.md`) in sync.
