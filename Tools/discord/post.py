"""Schickt eine Nachricht als Bot „Ash Setup“ in einen Kanal des Ash-Servers.

Nachrichten vom Bot zählen für S7even als fremde Beiträge: Der Kanal wird
fett und ungelesen, bei Einstellung „Alle Nachrichten“ gibt es die Meldung.
Eigene Beiträge über das Konto markiert Discord dagegen sofort als gelesen.

Token: Datei %USERPROFILE%/.ash/discord_bot_token.txt (eine Zeile, aus
discord.com/developers → Ash Setup → Bot → Reset Token) oder Umgebungs-
variable DISCORD_BOT_TOKEN. Liegt außerhalb des Repos, nie committen.

Aufruf:  python post.py dev-diary "Text"          Kanal per Name
         python post.py dev-diary --datei a.md    Text aus Datei
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

GUILD = "1566500106914762863"
API = "https://discord.com/api/v10"
TOKEN_FILE = Path.home() / ".ash" / "discord_bot_token.txt"


def token():
    t = os.environ.get("DISCORD_BOT_TOKEN") or (
        TOKEN_FILE.read_text(encoding="utf-8").strip() if TOKEN_FILE.exists() else ""
    )
    if not t:
        sys.exit(f"Kein Bot-Token: {TOKEN_FILE} fehlt oder ist leer.")
    return t


def call(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        "Authorization": f"Bot {token()}", "Content-Type": "application/json", "User-Agent": "AshPost/1",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def channel_id(name):
    name = name.lstrip("#")
    for c in call("GET", f"/guilds/{GUILD}/channels"):
        if c["name"] == name:
            return c["id"]
    sys.exit(f"Kanal #{name} nicht gefunden.")


def send(channel, text):
    for i in range(0, len(text), 2000):  # Discord-Grenze je Nachricht
        call("POST", f"/channels/{channel_id(channel)}/messages", {"content": text[i:i + 2000]})


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    text = Path(sys.argv[3]).read_text(encoding="utf-8") if sys.argv[2] == "--datei" else sys.argv[2]
    send(sys.argv[1], text)
    print("gesendet nach #" + sys.argv[1].lstrip("#"))
