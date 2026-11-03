"""Wöchentliches Dev Update für den Discord-Server „Ash“.

Sammelt die Commits der letzten 7 Tage aus G:/Game, fasst sie nach Thema
(Text vor dem ersten Doppelpunkt) zusammen und schickt das Ergebnis über
einen Discord-Webhook nach #dev-diary.

Versand: bevorzugt als Bot „Ash Setup“ über post.py (Token in
%USERPROFILE%/.ash/discord_bot_token.txt), sonst per Webhook aus
%USERPROFILE%/.ash/discord_webhook.txt oder ASH_DISCORD_WEBHOOK.
Beides liegt außerhalb des Repos.

Optional: Tools/discord/wochen-notiz.md. Wenn die Datei in den letzten
7 Tagen geändert wurde, steht ihr Inhalt oben im Beitrag.

Aufruf:  python weekly_update.py            schickt
         python weekly_update.py --dry-run  zeigt nur an
"""
import collections
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NOTIZ = Path(__file__).with_name("wochen-notiz.md")
WEBHOOK_FILE = Path.home() / ".ash" / "discord_webhook.txt"
IGNORE = re.compile(r"^(Reihenfolge|STAND|Stand|Lizenzliste)\b")
MAX_TOPICS = 10
DAYS = 7


def commits():
    out = subprocess.run(
        ["git", "-C", str(REPO), "log", f"--since={DAYS} days ago", "--format=%s"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout.splitlines()
    return [s for s in out if s.strip() and not IGNORE.match(s)]


def build(subjects):
    topics = collections.OrderedDict()
    for s in subjects:  # neueste zuerst
        topic, _, rest = s.partition(":")
        topic = topic.strip() if rest else "Sonstiges"
        topics.setdefault(topic, []).append(re.sub(r"\s*[–-]?\s*https?://\S+", "", rest or s).strip())  # keine Links nach außen
    ranked = sorted(topics.items(), key=lambda kv: -len(kv[1]))[:MAX_TOPICS]

    lines = [f"**Weekly dev update — {time.strftime('%d %b %Y')}**", ""]
    if NOTIZ.exists() and time.time() - NOTIZ.stat().st_mtime < DAYS * 86400:
        lines += [NOTIZ.read_text(encoding="utf-8").strip(), ""]
    lines.append(f"{len(subjects)} commits in the last {DAYS} days. Where the work went:")
    for topic, items in ranked:
        lines.append(f"• **{topic}** ({len(items)}): {items[0]}")
    lines += ["", "_Commit lines are in German, that is how we work. Ask in #game-questions if you want one translated._"]
    text = "\n".join(lines)
    return text[:1990] + "…" if len(text) > 2000 else text  # Discord-Grenze 2000 Zeichen


def webhook():
    url = os.environ.get("ASH_DISCORD_WEBHOOK") or (
        WEBHOOK_FILE.read_text(encoding="utf-8").strip() if WEBHOOK_FILE.exists() else ""
    )
    if not url.startswith("https://discord.com/api/webhooks/"):
        sys.exit(f"Keine Webhook-Adresse: {WEBHOOK_FILE} fehlt oder ist leer.")
    return url


def send(text):
    sys.path.insert(0, str(Path(__file__).parent))  # -I lässt den Skriptordner weg
    import post  # Bot „Ash Setup“ zuerst: kommt als fremder Beitrag an (ungelesen, Meldung)
    if os.environ.get("DISCORD_BOT_TOKEN") or post.TOKEN_FILE.exists() and post.TOKEN_FILE.read_text(encoding="utf-8").strip():
        post.send("dev-diary", text)
        return "bot"
    body = json.dumps({"content": text, "username": "Ash Dev Log"}).encode("utf-8")
    req = urllib.request.Request(webhook(), data=body, headers={"Content-Type": "application/json", "User-Agent": "AshWeekly/1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


if __name__ == "__main__":
    subjects = commits()
    if not subjects:
        sys.exit("Keine Commits diese Woche, nichts zu posten.")
    text = build(subjects)
    if "--dry-run" in sys.argv:
        print(text)
    else:
        print("Discord:", send(text))
