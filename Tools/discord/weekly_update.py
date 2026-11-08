"""Wöchentliches Dev Update für den Discord-Server „Ash“.

Sammelt die Commits der letzten 7 Tage aus G:/Game, ordnet sie über THEMEN
englischen Bereichen zu (nur Name und Anzahl, keine Commit-Texte nach außen)
und schickt das Ergebnis nach #dev-diary.

Versand: bevorzugt als Bot „Ash Setup“ über post.py (Token in
%USERPROFILE%/.ash/discord_bot_token.txt), sonst per Webhook aus
%USERPROFILE%/.ash/discord_webhook.txt oder ASH_DISCORD_WEBHOOK.
Beides liegt außerhalb des Repos.

Tools/discord/wochen-notiz.md: kurzer englischer Text der Woche (S7even 08.11.:
Text oben, Themenliste darunter). Wenn die Datei in den letzten 7 Tagen
geändert wurde, steht ihr Inhalt oben im Beitrag.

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


# Thema (Text vor dem ersten Doppelpunkt) -> englischer Name für Spieler. Erster Treffer gilt.
# Nicht erfasste Themen (Stand, Pläne, Werkzeuge, Seiten) bleiben intern und erscheinen nicht.
THEMEN = [
    (r"Bau|Hausteil|Fahne|U3b|Kapitel 6", "Building"),
    (r"U4|Interface|Oberfläche|Maustaste|Stapel|Verschieben|Fenster|Menü|Inventar|HUD|Ladebild|Lobby|Koop", "Menus and game windows"),
    (r"Kleidung|Rüstung", "Clothing"),
    (r"Bogen|Schwert|Nahkampf|Kampf|Waffe|Pfeil|Schaden", "Combat"),
    (r"Charakter|Figur|MetaHuman", "Character"),
    (r"Tier|Zucht|Stall|Wolf|Huhn|Schwein", "Animals"),
    (r"Farming|Essen|Kochen|Pflanze", "Farming and food"),
    (r"Station|Werkbank|Alchemie|Crafting|Herstell|Glasflasche|Schneider", "Crafting"),
    (r"Rohstoff|Holz|Baum|Stein|Erz|U3a|U6a", "Resources"),
    (r"Werkzeug|Axt|Hacke|Hammer", "Tools"),
    (r"Himmel|Wetter|Wasser", "Sky, weather and water"),
    (r"Testkarte|Testgelände|Tal|Karte", "World and test map"),
    (r"Animation|Bewegung|GASP|Klettern", "Animation and movement"),
    (r"QA|Prüf-Team", "Bug fixing"),
    (r"UMPS|Umzug|U[1256]|M[012]|Tester-Build", "New game foundation"),
]


def build(subjects):
    counts = collections.Counter()
    for s in subjects:
        topic, _, rest = s.partition(":")
        if not rest:
            continue
        name = next((n for pat, n in THEMEN if re.search(pat, topic)), None)
        if name:
            counts[name] += 1

    lines = [f"**Weekly dev update — {time.strftime('%d %b %Y')}**", ""]
    if NOTIZ.exists() and time.time() - NOTIZ.stat().st_mtime < DAYS * 86400:
        lines += [NOTIZ.read_text(encoding="utf-8").strip(), ""]
    if counts:
        lines.append("Where the work went this week:")
        lines += [f"• **{n}** — {c} {'change' if c == 1 else 'changes'}" for n, c in counts.most_common(MAX_TOPICS)]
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
