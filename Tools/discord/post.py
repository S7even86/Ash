"""Schickt eine Nachricht als Bot „Ash Setup“ in einen Kanal des Ash-Servers.

Nachrichten vom Bot zählen für S7even als fremde Beiträge: Der Kanal wird
fett und ungelesen, bei Einstellung „Alle Nachrichten“ gibt es die Meldung.
Eigene Beiträge über das Konto markiert Discord dagegen sofort als gelesen.

Token: Datei %USERPROFILE%/.ash/discord_bot_token.txt (eine Zeile, aus
discord.com/developers → Ash Setup → Bot → Reset Token) oder Umgebungs-
variable DISCORD_BOT_TOKEN. Liegt außerhalb des Repos, nie committen.

Aufruf:  python post.py dev-diary "Text"                 Kanal per Name
         python post.py dev-diary --datei a.md           Text aus Datei
         python post.py media "Text" --bild a.png        Text mit Bild-Anhang (bis 10 MB, Discord-Grenze ohne Boost)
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


def send_bild(channel, text, bild):
    """Eine Nachricht mit Bild-Anhang (multipart/form-data, payload_json + files[0])."""
    bild = Path(bild)
    nl = bytes([13, 10])
    grenze = b"----AshPost" + os.urandom(8).hex().encode()
    kopf1 = b'Content-Disposition: form-data; name="payload_json"' + nl + b"Content-Type: application/json"
    kopf2 = b'Content-Disposition: form-data; name="files[0]"; filename="' + bild.name.encode() + b'"' + nl + b"Content-Type: application/octet-stream"
    nutz = json.dumps({"content": text[:2000], "attachments": [{"id": 0, "filename": bild.name}]}).encode("utf-8")
    body = nl.join([b"--" + grenze, kopf1, b"", nutz, b"--" + grenze, kopf2, b"", bild.read_bytes(), b"--" + grenze + b"--", b""])
    req = urllib.request.Request(API + f"/channels/{channel_id(channel)}/messages", data=body, method="POST", headers={
        "Authorization": f"Bot {token()}", "Content-Type": f"multipart/form-data; boundary={grenze.decode()}", "User-Agent": "AshPost/1",
    })
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    text = Path(sys.argv[3]).read_text(encoding="utf-8") if sys.argv[2] == "--datei" else sys.argv[2]
    if "--bild" in sys.argv:
        send_bild(sys.argv[1], text, sys.argv[sys.argv.index("--bild") + 1])
    else:
        send(sys.argv[1], text)
    print("gesendet nach #" + sys.argv[1].lstrip("#"))
