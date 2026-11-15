"""Wöchentliches Dev Update für den Discord-Server „Ash“.

Sammelt die Commits der letzten 7 Tage aus G:/Game, ordnet sie über THEMEN
Bereichen zu (nur Name und Anzahl, keine Commit-Texte nach außen) und schickt
das Ergebnis englisch nach #dev-diary und deutsch nach #dev-diary-de
(S7even 08.11.: je ein Kanal pro Sprache).

Versand: bevorzugt als Bot „Ash Setup“ über post.py (Token in
%USERPROFILE%/.ash/discord_bot_token.txt), sonst per Webhook aus
%USERPROFILE%/.ash/discord_webhook.txt oder ASH_DISCORD_WEBHOOK.
Beides liegt außerhalb des Repos.

Tools/discord/wochen-notiz.md (englisch) und wochen-notiz-de.md (deutsch):
kurzer Text der Woche (S7even 08.11.: Text oben, Bereichsliste darunter).
Wenn die Datei in den letzten 7 Tagen geändert wurde, steht ihr Inhalt oben.

Aufruf:  python weekly_update.py            zeigt nur den Entwurf an
         python weekly_update.py --senden   schickt (nur nach Freigabe durch S7even, 15.11.)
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


# Thema (Text vor dem ersten Doppelpunkt) -> Name für Spieler (englisch, deutsch). Erster Treffer gilt.
# Nicht erfasste Themen (Stand, Pläne, Werkzeuge, Seiten) bleiben intern und erscheinen nicht.
THEMEN = [
    (r"Bau|Hausteil|Fahne|U3b|Kapitel 6", "Building", "Bauen"),
    (r"U4|Interface|Oberfläche|Maustaste|Stapel|Verschieben|Fenster|Menü|Inventar|HUD|Ladebild|Lobby|Koop", "Menus and game windows", "Menüs und Spielfenster"),
    (r"Kleidung|Rüstung", "Clothing", "Kleidung"),
    (r"Bogen|Schwert|Nahkampf|Kampf|Waffe|Pfeil|Schaden", "Combat", "Kampf"),
    (r"Charakter|Figur|MetaHuman", "Character", "Figur"),
    (r"Tier|Zucht|Stall|Wolf|Huhn|Schwein", "Animals", "Tiere"),
    (r"Farming|Essen|Kochen|Pflanze", "Farming and food", "Anbau und Essen"),
    (r"Station|Werkbank|Alchemie|Crafting|Herstell|Glasflasche|Schneider", "Crafting", "Herstellen"),
    (r"Rohstoff|Holz|Baum|Stein|Erz|U3a|U6a", "Resources", "Rohstoffe"),
    (r"Werkzeug|Axt|Hacke|Hammer", "Tools", "Werkzeuge"),
    (r"Himmel|Wetter|Wasser", "Sky, weather and water", "Himmel, Wetter und Wasser"),
    (r"Testkarte|Testgelände|Tal|Karte", "World and test map", "Welt und Testkarte"),
    (r"Animation|Bewegung|GASP|Klettern", "Animation and movement", "Animation und Bewegung"),
    (r"QA|Prüf-Team", "Bug fixing", "Fehlerbehebung"),
    (r"UMPS|Umzug|U[1256]|M[012]|Tester-Build", "New game foundation", "Neues Spielgerüst"),
]


SPRACHEN = {
    "en": dict(kanal="dev-diary", notiz="wochen-notiz.md", titel="Weekly dev update — {d}",
               kopf="Where the work went this week:", eins="change", viele="changes", datum="%d %b %Y"),
    "de": dict(kanal="dev-diary-de", notiz="wochen-notiz-de.md", titel="Wochenbericht — {d}",
               kopf="Daran haben wir diese Woche gearbeitet:", eins="Änderung", viele="Änderungen", datum="%d.%m.%Y"),
}


def build(subjects, lang="en"):
    L = SPRACHEN[lang]
    counts = collections.Counter()
    for s in subjects:
        topic, _, rest = s.partition(":")
        if not rest:
            continue
        hit = next((t for t in THEMEN if re.search(t[0], topic)), None)
        if hit:
            counts[hit[1] if lang == "en" else hit[2]] += 1

    lines = ["**" + L["titel"].format(d=time.strftime(L["datum"])) + "**", ""]
    notiz = Path(__file__).with_name(L["notiz"])
    # 6 statt 7 Tage: sonst kommt die Notiz der Vorwoche beim nächsten Lauf nochmal (15.11.)
    if notiz.exists() and time.time() - notiz.stat().st_mtime < (DAYS - 1) * 86400:
        lines += [notiz.read_text(encoding="utf-8").strip(), ""]
    if counts:
        lines.append(L["kopf"])
        lines += [f"• **{n}** — {c} {L['eins'] if c == 1 else L['viele']}" for n, c in counts.most_common(MAX_TOPICS)]
    text = "\n".join(lines)
    return text[:1990] + "…" if len(text) > 2000 else text  # Discord-Grenze 2000 Zeichen


def webhook():
    url = os.environ.get("ASH_DISCORD_WEBHOOK") or (
        WEBHOOK_FILE.read_text(encoding="utf-8").strip() if WEBHOOK_FILE.exists() else ""
    )
    if not url.startswith("https://discord.com/api/webhooks/"):
        sys.exit(f"Keine Webhook-Adresse: {WEBHOOK_FILE} fehlt oder ist leer.")
    return url


def send(texte):
    sys.path.insert(0, str(Path(__file__).parent))  # -I lässt den Skriptordner weg
    import post  # Bot „Ash Setup“ zuerst: kommt als fremder Beitrag an (ungelesen, Meldung)
    if os.environ.get("DISCORD_BOT_TOKEN") or post.TOKEN_FILE.exists() and post.TOKEN_FILE.read_text(encoding="utf-8").strip():
        for lang, text in texte.items():
            post.send(SPRACHEN[lang]["kanal"], text)
        return "bot"
    # Webhook hängt fest an #dev-diary: nur die englische Fassung
    body = json.dumps({"content": texte["en"], "username": "Ash Dev Log"}).encode("utf-8")
    req = urllib.request.Request(webhook(), data=body, headers={"Content-Type": "application/json", "User-Agent": "AshWeekly/1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


if __name__ == "__main__":
    subjects = commits()
    if not subjects:
        sys.exit("Keine Commits diese Woche, nichts zu posten.")
    texte = {lang: build(subjects, lang) for lang in SPRACHEN}
    if "--senden" in sys.argv:
        print("Discord:", send(texte))
    else:
        print("\n\n".join(texte.values()))
