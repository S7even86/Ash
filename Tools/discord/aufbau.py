"""Baut den Ash-Discord-Server auf: Rollen, Kategorien, Kanäle, Rechte, Regel- und Willkommenstext.

Nur Standardbibliothek, spricht direkt mit der Discord-REST-API (v10).

Vorbereitung (einmalig, geht nur über dein Konto):
  1. discord.com -> leeren Server anlegen, Server-ID kopieren (Entwicklermodus: Rechtsklick auf Server -> ID kopieren).
  2. discord.com/developers/applications -> New Application -> Bot -> Reset Token (Token merken, nie committen).
  3. OAuth2 -> URL Generator: scope "bot", Permission "Administrator" -> Link öffnen, Bot auf den Server einladen.
  4. Server-Einstellungen -> Community aktivieren (nötig für Ankündigungs- und Forum-Kanäle).

Aufruf:
  set DISCORD_BOT_TOKEN=...            (PowerShell: $env:DISCORD_BOT_TOKEN="...")
  python Tools/discord/aufbau.py <SERVER_ID>
  python Tools/discord/aufbau.py <SERVER_ID> --trocken     (zeigt nur den Plan, braucht kein Token)

Mehrfach aufrufbar: Vorhandene Rollen und Kanäle (gleicher Name) werden übersprungen.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://discord.com/api/v10"

# Discord-Rechte-Bits
ADMIN = 1 << 3
VIEW = 1 << 10
SEND = 1 << 11
MANAGE_MSG = 1 << 13
ATTACH = 1 << 15
READ_HISTORY = 1 << 16
MENTION_ALL = 1 << 17
KICK, BAN = 1 << 1, 1 << 2
MANAGE_CHANNELS, MANAGE_ROLES = 1 << 4, 1 << 28
MANAGE_THREADS = 1 << 34
PUBLIC_THREADS = 1 << 35
SEND_IN_THREADS = 1 << 38
MODERATE = 1 << 40
MOD_PERMS = KICK | BAN | MANAGE_MSG | MANAGE_THREADS | MODERATE | MENTION_ALL

TEXT, VOICE, CATEGORY, ANNOUNCE, FORUM = 0, 2, 4, 5, 15

# name, Farbe, hoist, Rechte
ROLES = [
    ("Admin", 0xE74C3C, True, ADMIN),
    ("Moderator", 0xE67E22, True, MOD_PERMS),
    ("Developer", 0x3498DB, True, MANAGE_CHANNELS | MANAGE_MSG | MENTION_ALL),
    ("Tester", 0x9B59B6, True, 0),
    ("Supporter", 0xF1C40F, True, 0),
    ("Member", 0x2ECC71, False, 0),
    ("Bot", 0x95A5A6, False, 0),
]
TEAM = ("Admin", "Moderator", "Developer")

# Sichtbarkeit je Kategorie: None = alle; sonst nur diese Rollen
CATEGORIES = [
    ("📌 INFO", None, "readonly", [
        ("welcome", TEXT, "Start here: what Ash is and how this server works"),
        ("rules", TEXT, "Server rules"),
        ("announcements", ANNOUNCE, "Official news about Ash"),
        ("roadmap", TEXT, "What we are building next"),
        ("faq", TEXT, "Frequently asked questions"),
    ]),
    ("💬 COMMUNITY", None, "open", [
        ("general", TEXT, "Talk about anything Ash"),
        ("introductions", TEXT, "Say hi"),
        ("off-topic", TEXT, "Everything that is not Ash"),
        ("media", TEXT, "Screenshots, clips, fan art"),
        ("suggestions", FORUM, "One idea per post"),
        ("bug-reports", FORUM, "One bug per post: what happened, what you expected, steps"),
    ]),
    ("🎮 ASH", None, "open", [
        ("dev-diary", TEXT, "Behind the scenes of development"),
        ("showcase", TEXT, "New features shown by the team"),
        ("game-questions", TEXT, "Questions about mechanics, crafting, survival"),
    ]),
    ("🧪 TESTING", ("Tester",) + TEAM, "open", [
        ("test-info", TEXT, "Current test round, what to look at"),
        ("test-builds", TEXT, "Download links and version notes"),
        ("test-feedback", TEXT, "Your findings from the current build"),
    ]),
    ("🛠️ TEAM", TEAM, "open", [
        ("team-chat", TEXT, "Internal"),
        ("tasks", TEXT, "What is open, who does it"),
        ("assets", TEXT, "Models, sounds, licences"),
        ("mod-log", TEXT, "Moderation log (bots post here)"),
    ]),
    ("🔊 VOICE", None, "open", [
        ("Lobby", VOICE, None),
        ("Play Together", VOICE, None),
        ("Team Meeting", VOICE, None),
        ("AFK", VOICE, None),
    ]),
    ("🤖 BOTS", None, "open", [
        ("bot-commands", TEXT, "Use bot commands here, not in chat"),
    ]),
]
FORUM_TAGS = ["open", "accepted", "in progress", "done", "declined", "duplicate"]

RULES = """**Ash – Server Rules**
1. **Be respectful.** No insults, harassment, hate speech or discrimination.
2. **Stay on topic.** Use the right channel; off-topic goes to #off-topic.
3. **No spam, no advertising**, no unsolicited DMs.
4. **Keep it safe for work.** No NSFW content, no gore beyond the game itself.
5. **Bugs and ideas** go to the forums #bug-reports and #suggestions, one post per topic.
6. **No leaks.** Test builds and team content stay on this server.
7. **Follow Discord's Terms of Service and Community Guidelines.**
8. **Moderators have the final say.** Breaking the rules can lead to a mute, kick or ban.

By staying on this server you accept these rules."""

WELCOME = """**Welcome to Ash!** 🔥
Ash is a co-op survival RPG built in Unreal Engine 5: heavy, cinematic combat, a believable world, little UI.

**Where to go**
• #announcements – official news  •  #roadmap – what comes next
• #general – chat  •  #media – screenshots and clips
• #suggestions and #bug-reports – forums, one post per topic
• #dev-diary – behind the scenes

**Roles**
🟥 Admin  🟧 Moderator  🟦 Developer  🟪 Tester (closed test rounds)  🟨 Supporter  🟩 Member

Read #rules, then say hi in #introductions."""


class Discord:
    def __init__(self, token):
        self.token = token

    def call(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(API + path, data=data, method=method, headers={
            "Authorization": "Bot " + self.token,
            "Content-Type": "application/json",
            "User-Agent": "AshDiscordSetup (https://github.com, 1.0)",
        })
        for _ in range(5):
            try:
                with urllib.request.urlopen(req) as r:
                    return json.loads(r.read() or b"null")
            except urllib.error.HTTPError as e:
                if e.code == 429:  # Rate-Limit: warten und noch einmal
                    time.sleep(float(json.loads(e.read()).get("retry_after", 1)) + 0.2)
                    continue
                sys.exit(f"Discord-Fehler {e.code} bei {method} {path}: {e.read().decode()}")
        sys.exit(f"Zu oft gedrosselt bei {method} {path}")


def overwrites(guild_id, roles, visible_to, readonly):
    """Rechte je Kanal: @everyone = Server-ID. type 0 = Rolle."""
    ow = []
    if visible_to:
        ow.append({"id": guild_id, "type": 0, "allow": "0", "deny": str(VIEW)})
        for name in visible_to:
            ow.append({"id": roles[name], "type": 0, "allow": str(VIEW), "deny": "0"})
    if readonly:
        ow.append({"id": guild_id, "type": 0, "allow": "0",
                   "deny": str(SEND | PUBLIC_THREADS | SEND_IN_THREADS)})
        for name in TEAM:
            ow.append({"id": roles[name], "type": 0, "allow": str(SEND), "deny": "0"})
    return ow


def plan_text():
    out = ["Rollen: " + ", ".join(r[0] for r in ROLES)]
    for cat, visible, mode, channels in CATEGORIES:
        wer = "alle" if not visible else "nur " + "/".join(visible)
        out.append(f"\n{cat}  ({wer}{', nur lesen' if mode == 'readonly' else ''})")
        for name, typ, _ in channels:
            art = {TEXT: "text", VOICE: "voice", ANNOUNCE: "announcement", FORUM: "forum"}[typ]
            out.append(f"  {'🔊' if typ == VOICE else '#'} {name}  [{art}]")
    return "\n".join(out)


def build(guild_id, token):
    d = Discord(token)
    guild = d.call("GET", f"/guilds/{guild_id}")
    community = "COMMUNITY" in guild.get("features", [])
    if not community:
        print("Hinweis: Community-Modus ist aus. Ankündigungs-/Forum-Kanäle werden als Text-Kanäle angelegt.")

    # Rollen (vorhandene übernehmen)
    roles = {r["name"]: r["id"] for r in d.call("GET", f"/guilds/{guild_id}/roles")}
    for name, color, hoist, perms in ROLES:
        if name in roles:
            print(f"Rolle vorhanden: {name}")
            continue
        r = d.call("POST", f"/guilds/{guild_id}/roles", {
            "name": name, "color": color, "hoist": hoist, "mentionable": name in TEAM,
            "permissions": str(perms)})
        roles[name] = r["id"]
        print(f"Rolle angelegt: {name}")

    existing = {(c["name"], c.get("parent_id")): c for c in d.call("GET", f"/guilds/{guild_id}/channels")}
    cats = {c["name"]: c["id"] for c in existing.values() if c["type"] == CATEGORY}
    made = {}
    for cat, visible, mode, channels in CATEGORIES:
        ow = overwrites(guild_id, roles, visible, mode == "readonly")
        if cat not in cats:
            cats[cat] = d.call("POST", f"/guilds/{guild_id}/channels", {
                "name": cat, "type": CATEGORY, "permission_overwrites": ow})["id"]
            print(f"Kategorie angelegt: {cat}")
        for name, typ, topic in channels:
            if (name, cats[cat]) in existing:
                made[name] = existing[(name, cats[cat])]["id"]
                print(f"  Kanal vorhanden: {name}")
                continue
            if typ in (ANNOUNCE, FORUM) and not community:
                typ = TEXT
            body = {"name": name, "type": typ, "parent_id": cats[cat], "permission_overwrites": ow}
            if topic:
                body["topic"] = topic
            if typ == FORUM:
                body["available_tags"] = [{"name": t} for t in FORUM_TAGS]
                body["default_reaction_emoji"] = {"emoji_name": "👍"}
            if typ == TEXT and mode != "readonly":
                body["rate_limit_per_user"] = 3  # Spam-Bremse: 3 s zwischen Nachrichten
            made[name] = d.call("POST", f"/guilds/{guild_id}/channels", body)["id"]
            print(f"  Kanal angelegt: {name}")
            if name == "rules":
                d.call("POST", f"/channels/{made[name]}/messages", {"content": RULES})
            if name == "welcome":
                d.call("POST", f"/channels/{made[name]}/messages", {"content": WELCOME})

    # Server-Einstellungen: AFK-Kanal, System-Kanal, Prüfstufe "niedrig"
    patch = {"verification_level": 1, "default_message_notifications": 1,
             "system_channel_id": made.get("general"), "afk_channel_id": made.get("AFK"), "afk_timeout": 900}
    if community:
        patch["rules_channel_id"] = made.get("rules")
    d.call("PATCH", f"/guilds/{guild_id}", patch)
    print("Fertig. Von Hand noch: Server-Bild, Banner, Reaktions-Rollen (Carl-bot), 2FA-Pflicht für Moderation.")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    guild_id = sys.argv[1]
    if "--trocken" in sys.argv:
        print(plan_text())
        return
    token = os.environ.get("DISCORD_BOT_TOKEN")
    if not token:
        sys.exit("DISCORD_BOT_TOKEN fehlt in der Umgebung.")
    build(guild_id, token)


if __name__ == "__main__":
    # Selbstprüfung: Kanalnamen eindeutig, alle Sichtbarkeits-Rollen existieren
    names = [n for *_, chs in CATEGORIES for n, _, _ in chs]
    assert len(names) == len(set(names)), "doppelter Kanalname"
    known = {r[0] for r in ROLES}
    assert all(r in known for _, vis, _, _ in CATEGORIES for r in (vis or ())), "unbekannte Rolle"
    main()
