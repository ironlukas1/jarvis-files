"""Type the watcher logins yourself; nothing is echoed. Enter = keep the current value."""
import getpass, json, os

P = "/opt/data/credentials/vex-watch.json"
FIELDS = [("edupage_user", "EduPage username", False), ("edupage_pass", "EduPage password", True),
          ("gmail_user", "Gmail address", False), ("gmail_app_password", "Gmail app password (16 letters)", True),
          ("slack_token", "Slack user token (xoxp-...)", True)]
os.makedirs(os.path.dirname(P), exist_ok=True)
try:
    data = json.load(open(P))
except (OSError, ValueError):
    data = {}
for key, label, hidden in FIELDS:
    have = " [set]" if data.get(key) else ""
    v = (getpass.getpass if hidden else input)(f"{label}{have}: ").strip()
    if v:
        data[key] = v.replace(" ", "") if key == "gmail_app_password" else v
fd = os.open(P, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as f:
    json.dump(data, f)
print("saved:", ", ".join(k for k, *_ in FIELDS if data.get(k)))
