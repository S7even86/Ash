# Schutz-Hooks und Editorsperre – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Ziel:** Ein Hook-Skript setzt Editorsperre, Play-Warten, Git- und Löschregeln für alle Claude-Chats in G:\Game technisch durch.

**Aufbau:** Ein Python-Skript `Tools/hooks/ash_wache.py` wird als `PreToolUse`- und `SessionEnd`-Hook in `.claude/settings.json` eingetragen. Es liest das Hook-Ereignis von stdin, entscheidet „sperren“, „fragen“ oder „durchlassen“ und schreibt ein Protokoll. Start im Probebetrieb (nur protokollieren).

**Technik:** Engine-Python 3.11 (`G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe -I`), nur Standardbibliothek. Selbsttest mit `assert`, ohne Testrahmen.

**Entwurf:** `docs/superpowers/specs/2026-11-11-schutz-hooks-design.md`

## Global Constraints

- Engine-Python mit `-I`, nur Standardbibliothek, keine Installation.
- Echte Pfade: Log `H:/ASH/Saved/Logs/Ash*.log` (ohne `-backup-`), Sperre `H:/ASH/Saved/ash_editor.lock`, Protokoll `H:/ASH/Saved/ash_wache.log`, Einstellungen `Tools/hooks/ash_wache.json`. Überschreibbar über `ASH_WACHE_LOGDIR`, `ASH_WACHE_SPERRE`, `ASH_WACHE_PROTOKOLL`, `ASH_WACHE_CONFIG`.
- Nacht = 23–8 Uhr Ortszeit (Systemzeitzone). Log- und Sperrzeiten in UTC.
- Verwaiste Sperre: 45 Minuten ohne Nutzung und kein `ue_remote.py`/`run_check` läuft. Eigenes Play: Play-Start höchstens 2 Minuten nach dem letzten Zugriff des Besitzers ohne Play.
- Start mit `"modus": "probe"`. Scharf schalten nur nach Ja von S7even.
- Die Wache lässt bei eigenem Fehler durch (fail-open) und protokolliert.
- Alle Texte Deutsch. `run_check.sh` wird nicht verändert.
- Git: vor jedem Commit `git fetch` und `git reflog -3`; nur eigene Dateien committen; Commit endet mit `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- Commit-Texte per Heredoc oder `-m "…"`, die „git stash“ o. ä. erwähnen, dürfen nichts auslösen → Test in Aufgabe 1.
- Skriptpfade im Git-Bash-Stil (`/g/Game/Tools/x.py`) müssen trotzdem gelesen werden → Test in Aufgabe 1.
- Ist `Ash_2.log` neuer als `Ash.log`, gilt `Ash_2.log` → Test in Aufgabe 2.
- Zwei Chats holen die Sperre gleichzeitig → exklusives Anlegen (`O_EXCL`), der zweite wird gesperrt. Nicht automatisch getestet (Wettlauf), Prüfung beim Durchsehen des Codes.
- Langsame Prozessabfragen (`tasklist`, PowerShell) → Hook-Zeitlimit 15 s, bei Ausnahme durchlassen → Test „kaputte Eingabe“ in Aufgabe 1.

---

### Aufgabe 1: Regelwerk ohne Editorzustand

**Dateien:**
- Neu: `Tools/hooks/ash_wache.py`
- Neu: `Tools/hooks/test_ash_wache.py`

**Schnittstellen:**
- Liefert: `entscheide(ereignis: dict, jetzt: datetime) -> tuple[str, str] | None` (art `"sperren"`/`"fragen"`, Grund), `gefahr(tool: str, eingabe: dict, cwd: str | None)`, `editor_zugriff(tool: str, eingabe: dict) -> bool`, `nacht(jetzt: datetime) -> bool`, `protokoll(jetzt, sid, was, grund, befehl)`, `main() -> int`, Modulvariablen `LOGDIR`, `SPERRE`, `PROTOKOLL`, `CONFIG`.

- [ ] **Schritt 1: Test schreiben**

`Tools/hooks/test_ash_wache.py`:

```python
"""Selbsttest der Ash-Wache. Aufruf: <Engine-Python> -I Tools/hooks/test_ash_wache.py
Arbeitet nur mit Testpfaden in einem Temp-Ordner, nie mit dem echten Log oder der echten Sperre."""
import json, os, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ash_wache as w

TMP = Path(tempfile.mkdtemp())
w.LOGDIR = TMP / "Logs"
w.LOGDIR.mkdir()
w.SPERRE = TMP / "ash_editor.lock"
w.PROTOKOLL = TMP / "ash_wache.log"
w.editor_laeuft = lambda: True
w.skript_laeuft = lambda: False

TAG = datetime(2026, 11, 11, 12, 0, tzinfo=timezone.utc)     # 13:00 Ortszeit
NACHT = datetime(2026, 11, 11, 23, 30, tzinfo=timezone.utc)  # 00:30 Ortszeit
REMOTE = '"G:/py/python.exe" G:/Game/Tools/ue_remote.py "print(1)"'
PIE_START = "[2026.11.11-12.00.30:000][  1]LogPlayLevel: PIE: Created PIE world by copying editor world from /Game/X to /Game/Y"
PIE_ENDE = "[2026.11.11-12.05.00:000][  2]LogPlayLevel: Display: Shutting down PIE online subsystems"


def bash(cmd, sid="A"):
    return {"hook_event_name": "PreToolUse", "session_id": sid, "cwd": str(TMP),
            "tool_name": "Bash", "tool_input": {"command": cmd}}


def schreiben(pfad):
    return {"hook_event_name": "PreToolUse", "session_id": "A", "cwd": str(TMP),
            "tool_name": "Write", "tool_input": {"file_path": pfad}}


def mcp(tool="read_graph_dsl", sid="A"):
    return {"hook_event_name": "PreToolUse", "session_id": sid, "cwd": str(TMP),
            "tool_name": "mcp__unreal-mcp__call_tool", "tool_input": {"tool_name": tool}}


def art(ereignis, jetzt=TAG):
    e = w.entscheide(ereignis, jetzt)
    return e[0] if e else None


def log_schreiben(*zeilen):
    (w.LOGDIR / "Ash.log").write_text("\n".join(zeilen) + "\n", encoding="utf-8")


def frisch():
    w.SPERRE.unlink(missing_ok=True)
    log_schreiben("[2026.11.11-11.00.00:000][  0]LogInit: Start")


def test_editor_zugriff():
    assert w.editor_zugriff("Bash", {"command": REMOTE})
    assert w.editor_zugriff("Bash", {"command": "Tools/run_check.sh Tools/check_x.py TAG"})
    assert w.editor_zugriff("Bash", {"command": "cd /g/Game && Tools/run_look.sh"})
    assert w.editor_zugriff("Bash", {"command": "powershell -NoProfile -File G:/Game/Tools/pie_taste.ps1 E"})
    assert not w.editor_zugriff("Bash", {"command": "cat Tools/run_check.sh"})
    assert not w.editor_zugriff("Bash", {"command": "grep ue_remote.py Tools/*.sh"})
    assert not w.editor_zugriff("Bash", {"command": "powershell -NoProfile -File G:/Game/Tools/nachtwache_editor.ps1"})
    assert w.editor_zugriff("mcp__unreal-mcp__call_tool", {})
    assert not w.editor_zugriff("mcp__unreal-mcp__list_toolsets", {})
    assert not w.editor_zugriff("Write", {"file_path": "x"})


def test_gefahr():
    assert art(bash("git stash")) == "sperren"
    assert art(bash("git stash list")) is None
    assert art(bash("git reset --hard HEAD")) == "sperren"
    assert art(bash("git checkout -- docs/")) == "sperren"
    assert art(bash("git checkout .")) == "sperren"
    assert art(bash("git checkout main")) is None
    assert art(bash("git clean -fd")) == "sperren"
    assert art(bash('git commit -m "kein git stash benutzt"')) is None
    assert art(bash("git commit -F - <<'EOF'\nkein git stash, kein git push\nEOF")) is None
    assert art(bash("git push origin phase0-fundament")) == "fragen"
    assert art(bash("git push origin phase0-fundament"), NACHT) == "sperren"
    assert "Fragen für morgens" in w.entscheide(bash("git push"), NACHT)[1]
    assert art(bash("gh pr create --base main")) == "fragen"
    assert art(bash("git rm docs/x.md")) == "fragen"
    assert art(bash('rm "H:/ASH/Content/Ash/X.uasset"')) == "fragen"
    assert art(bash("Remove-Item H:/ASH/Content/Maps/L_X.umap")) == "fragen"
    assert art(bash("rm /tmp/notiz.txt")) is None
    assert art(bash("git status && git diff")) is None
    assert art(schreiben("H:\\ASH\\Content\\Ash\\liste.csv")) == "sperren"
    assert art(schreiben("G:/Game/Ash/Content/Ash/notiz.md")) == "sperren"
    assert art(schreiben("G:/Game/Ash/Content/Ash/x.json")) == "fragen"
    assert art(schreiben("G:/Game/Ash/Content/Ash/x.json"), NACHT) == "sperren"
    assert art(schreiben("G:/Game/docs/x.md")) is None
    assert w.nacht(NACHT) and not w.nacht(TAG)


def test_skripte():
    frisch()
    s = TMP / "mit_reload.py"
    s.write_text("import unreal\nunreal.EditorLoadingAndSavingUtils.reload_packages([])\n", encoding="utf-8")
    assert art(bash(f'"G:/py/python.exe" G:/Game/Tools/ue_remote.py {s.as_posix()}')) == "sperren"
    git_bash_pfad = "/" + s.as_posix()[0].lower() + s.as_posix()[2:]  # C:/x -> /c/x
    assert art(bash(f'"G:/py/python.exe" G:/Game/Tools/ue_remote.py {git_bash_pfad}')) == "sperren"
    assert art(bash('"G:/py/python.exe" G:/Game/Tools/ue_remote.py "import unreal; unreal.EditorLoadingAndSavingUtils.reload_packages([])"')) == "sperren"
    d = TMP / "loescht.py"
    d.write_text("unreal.EditorAssetLibrary.delete_asset('/Game/X')\n", encoding="utf-8")
    assert art(bash(f'"G:/py/python.exe" G:/Game/Tools/ue_remote.py {d.as_posix()}')) == "fragen"
    assert art(bash(f'"G:/py/python.exe" G:/Game/Tools/ue_remote.py {d.as_posix()}'), NACHT) == "sperren"
    assert art(mcp("delete_asset")) == "fragen"
    assert art(mcp("read_graph_dsl")) is None


def lauf(ereignis_text, modus):
    cfg = TMP / "cfg.json"
    cfg.write_text(json.dumps({"modus": modus}), encoding="utf-8")
    env = dict(os.environ, ASH_WACHE_CONFIG=str(cfg), ASH_WACHE_PROTOKOLL=str(TMP / "lauf.log"),
               ASH_WACHE_SPERRE=str(TMP / "lauf.lock"), ASH_WACHE_LOGDIR=str(w.LOGDIR))
    r = subprocess.run([sys.executable, "-I", str(Path(w.__file__))], input=ereignis_text.encode("utf-8"),
                       capture_output=True, env=env, timeout=60)
    return r.returncode, r.stdout.decode("utf-8")


def test_main():
    stash = json.dumps(bash("git stash"))
    code, out = lauf(stash, "probe")
    assert code == 0 and out == ""
    assert "WÜRDE SPERREN" in (TMP / "lauf.log").read_text(encoding="utf-8")
    code, out = lauf(stash, "scharf")
    antwort = json.loads(out)["hookSpecificOutput"]
    assert code == 0 and antwort["permissionDecision"] == "deny" and "git stash" in antwort["permissionDecisionReason"]
    code, out = lauf("{kaputt", "scharf")
    assert code == 0 and out == ""
    assert "FEHLER" in (TMP / "lauf.log").read_text(encoding="utf-8")
    code, out = lauf(json.dumps(bash("git status")), "scharf")
    assert code == 0 and out == ""


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"OK, {len(tests)} Testgruppen")
```

- [ ] **Schritt 2: Test ausführen, er muss scheitern**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_wache.py`
Erwartet: `ModuleNotFoundError: No module named 'ash_wache'`

- [ ] **Schritt 3: Skript schreiben**

`Tools/hooks/ash_wache.py`:

```python
"""Ash-Wache: Schutz-Hook für Claude Code.
Entwurf: docs/superpowers/specs/2026-11-11-schutz-hooks-design.md
Liest das Hook-Ereignis von stdin und entscheidet: sperren, fragen oder durchlassen.
Aufruf (aus .claude/settings.json): <Engine-Python> -I G:/Game/Tools/hooks/ash_wache.py"""
import json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HIER = Path(__file__).resolve().parent
LOGDIR = Path(os.environ.get("ASH_WACHE_LOGDIR", "H:/ASH/Saved/Logs"))
SPERRE = Path(os.environ.get("ASH_WACHE_SPERRE", "H:/ASH/Saved/ash_editor.lock"))
PROTOKOLL = Path(os.environ.get("ASH_WACHE_PROTOKOLL", "H:/ASH/Saved/ash_wache.log"))
CONFIG = Path(os.environ.get("ASH_WACHE_CONFIG", str(HIER / "ash_wache.json")))

MCP = "mcp__unreal-mcp__"
MCP_FREI = {"list_toolsets", "describe_toolset"}
# Editorzugriff nur, wenn das Skript ausgeführt wird (Befehlsanfang, nach ; & |, nach python/bash/-File), nicht beim Lesen.
EDITOR_BEFEHL = re.compile(
    r"(^|[;&|]\s*|python\S*\"?\s+|bash\s+|-File\s+)\S*"
    r"(ue_remote\.py|run_check\w*\.sh|run_look\.sh|run_fp_look\.sh|pruefrunde\w*\.(sh|py)|pie_\w+\.ps1|confirm_pie_dialog\.ps1)",
    re.M)

IMMER_SPERREN = [
    (re.compile(r"\bgit\s+stash\b(?!\s+(list|show)\b)"), "kein git stash (CLAUDE.md, Git)"),
    (re.compile(r"\bgit\s+reset\b[^|;&]*--hard"), "kein git reset --hard (CLAUDE.md, Git)"),
    (re.compile(r"\bgit\s+checkout\s+(--\s|\.(\s|$))"), "kein git checkout auf Dateien oder Ordner, dort liegen fremde Änderungen (CLAUDE.md, Git)"),
    (re.compile(r"\bgit\s+clean\b"), "kein git clean, er löscht unversionierte Dateien"),
]
GIT_FRAGEN = [
    (re.compile(r"\bgit\s+push\b"), "Push nur nach Ja von S7even"),
    (re.compile(r"\bgh\s+pr\s+create\b"), "Pull Request nur nach Ja von S7even"),
    (re.compile(r"\bgit\s+rm\b"), "Löschen nur nach Ja von S7even"),
]
ASSET_LOESCHEN = re.compile(r"\b(rm|del|Remove-Item)\b[^|;&\n]*\.(uasset|umap)\b", re.I)
SKRIPT_LOESCHT = re.compile(r"delete_asset|delete_directory|delete_loaded_asset")
SKRIPT_RELOAD = re.compile(r"reload_packages")
CONTENT = re.compile(r"^(g:/game/ash/content|h:/ash/content)/", re.I)
NACHT_HINWEIS = (" Nachts gesperrt: vorsichtigsten Weg nehmen und die Frage in docs/STAND.md"
                 " unter „Fragen für morgens“ eintragen.")


def nacht(jetzt):
    stunde = jetzt.astimezone().hour
    return stunde >= 23 or stunde < 8


def ohne_heredoc(befehl):
    return re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$", "", befehl, flags=re.S | re.M)


def ohne_text(befehl):
    """Befehl ohne Heredoc-Inhalte und Zitate, damit Commit-Texte keine Regel auslösen."""
    return re.sub(r"\"[^\"]*\"|'[^']*'", '""', ohne_heredoc(befehl))


def editor_zugriff(tool, eingabe):
    if tool == "Bash":
        return bool(EDITOR_BEFEHL.search(eingabe.get("command", "")))
    return tool.startswith(MCP) and tool[len(MCP):] not in MCP_FREI


def skripte(befehl, cwd):
    """Inhalt der .py-Dateien, die ein Editorbefehl ausführt (ohne ue_remote.py selbst)."""
    texte = []
    for name in re.findall(r"[\w:./\\-]+\.py\b", befehl):
        if name.endswith("ue_remote.py"):
            continue
        name = re.sub(r"^/([a-zA-Z])/", r"\1:/", name)  # Git-Bash-Pfad /g/x -> g:/x
        pfad = Path(name) if Path(name).is_absolute() else Path(cwd or ".") / name
        try:
            texte.append(pfad.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            pass
    return "\n".join(texte)


def gefahr(tool, eingabe, cwd):
    """Regeln ohne Editorzustand. Rückgabe (art, grund) oder None; art 'sperren' oder 'fragen'."""
    if tool == "Bash":
        befehl = eingabe.get("command", "")
        ohne = ohne_text(befehl)
        for rx, grund in IMMER_SPERREN:
            if rx.search(ohne):
                return "sperren", grund
        text = befehl + "\n" + (skripte(befehl, cwd) if editor_zugriff(tool, eingabe) else "")
        if SKRIPT_RELOAD.search(text):
            return "sperren", "kein reload_packages, lieber S7even den Editor neu starten lassen (CLAUDE.md, Editor)"
        for rx, grund in GIT_FRAGEN:
            if rx.search(ohne):
                return "fragen", grund
        if ASSET_LOESCHEN.search(ohne_heredoc(befehl)) or SKRIPT_LOESCHT.search(text):
            return "fragen", "Assets löschen nur nach Ja von S7even"
    elif tool in ("Write", "Edit"):
        pfad = str(eingabe.get("file_path", "")).replace("\\", "/")
        if CONTENT.match(pfad):
            if pfad.lower().endswith((".csv", ".md", ".txt")):
                return "sperren", "keine CSV-Dateien und Notizen in Ash/Content (CLAUDE.md, Inhalte)"
            return "fragen", "vor Ablage in Ash/Content S7even fragen (CLAUDE.md, Inhalte)"
    elif tool == MCP + "call_tool" and "delete" in str(eingabe.get("tool_name", "")).lower():
        return "fragen", "Assets löschen nur nach Ja von S7even"
    return None


def entscheide(ereignis, jetzt):
    """Hauptregel. jetzt: Zeit mit Zeitzone (UTC). Rückgabe (art, grund) oder None."""
    tool = ereignis.get("tool_name", "")
    eingabe = ereignis.get("tool_input") or {}
    ergebnis = gefahr(tool, eingabe, ereignis.get("cwd"))
    if ergebnis and ergebnis[0] == "fragen" and nacht(jetzt):
        ergebnis = ("sperren", ergebnis[1] + "." + NACHT_HINWEIS)
    return ergebnis


def protokoll(jetzt, sid, was, grund, befehl):
    try:
        PROTOKOLL.parent.mkdir(parents=True, exist_ok=True)
        with open(PROTOKOLL, "a", encoding="utf-8") as f:
            f.write(f"{jetzt:%Y-%m-%d %H:%M:%S}Z\t{(sid or '?')[:8]}\t{was}\t{grund}\t{befehl[:160]!r}\n")
    except OSError:
        pass


def kurz(ereignis):
    e = ereignis.get("tool_input") or {}
    return str(e.get("command") or e.get("file_path") or e.get("tool_name") or "")


def modus():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8")).get("modus", "probe")
    except (OSError, ValueError):
        return "probe"


def main():
    jetzt = datetime.now(timezone.utc)
    try:
        ereignis = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
        ergebnis = entscheide(ereignis, jetzt)
    except Exception as fehler:  # Die Wache darf die Arbeit nie anhalten.
        protokoll(jetzt, "?", "FEHLER", f"{type(fehler).__name__}: {fehler}", "")
        return 0
    if not ergebnis:
        return 0
    art, grund = ergebnis
    sid = ereignis.get("session_id", "?")
    if modus() != "scharf":
        protokoll(jetzt, sid, "WÜRDE " + art.upper(), grund, kurz(ereignis))
        return 0
    protokoll(jetzt, sid, art.upper(), grund, kurz(ereignis))
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny" if art == "sperren" else "ask",
        "permissionDecisionReason": "Ash-Wache: " + grund}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Schritt 4: Test ausführen, er muss bestehen**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_wache.py`
Erwartet: `OK, 4 Testgruppen`

- [ ] **Schritt 5: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -3 --format='%h %gs'
git add Tools/hooks/ash_wache.py Tools/hooks/test_ash_wache.py
git commit -m "Ash-Wache: Regelwerk für Git, Löschen, Ash/Content und Skriptinhalte (Schutz-Hooks Aufgabe 1)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/hooks/ash_wache.py Tools/hooks/test_ash_wache.py
```

---

### Aufgabe 2: Play-Erkennung und Editorsperre

**Dateien:**
- Ändern: `Tools/hooks/ash_wache.py` (neue Funktionen nach `skripte`, `entscheide` ersetzen)
- Ändern: `Tools/hooks/test_ash_wache.py` (drei Testgruppen ergänzen)

**Schnittstellen:**
- Nutzt: `entscheide`, `gefahr`, `editor_zugriff`, `nacht`, `protokoll` aus Aufgabe 1.
- Liefert: `play_status() -> tuple[bool, datetime | None]`, `editor_regel(sid: str, cwd: str | None, jetzt: datetime) -> tuple[str, str] | None`, `editor_laeuft() -> bool`, `skript_laeuft() -> bool`, `aktives_log() -> Path | None`. Sperrdatei-JSON: `{"chat", "ordner", "geholt", "zuletzt", "ohne_play"}` (ISO-Zeiten UTC). Spätere Teilprojekte (Statuszeile, Seitenleiste) lesen diese Datei und das Protokoll.

- [ ] **Schritt 1: Tests ergänzen**

In `Tools/hooks/test_ash_wache.py` vor dem Block `if __name__ == "__main__":` einfügen:

```python
def test_sperre():
    frisch()
    assert art(bash(REMOTE, sid="A")) is None                       # A holt die Sperre
    assert json.loads(w.SPERRE.read_text(encoding="utf-8"))["chat"] == "A"
    assert art(bash(REMOTE, sid="B")) == "sperren"                  # B wird abgewiesen
    assert "Editor gehört Chat A" in w.entscheide(mcp(sid="B"), TAG)[1]
    assert art(bash("git status", sid="B")) is None                 # ohne Editor frei
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=10)) is None
    # 46 Minuten ohne Nutzung, kein Skript läuft -> B übernimmt
    assert art(bash(REMOTE, sid="B"), TAG + timedelta(minutes=56)) is None
    assert json.loads(w.SPERRE.read_text(encoding="utf-8"))["chat"] == "B"
    # verwaist, aber ein Editorskript läuft noch -> keine Übernahme
    w.skript_laeuft = lambda: True
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=120)) == "sperren"
    w.skript_laeuft = lambda: False
    # Chat-Ende: fremdes Ende gibt nicht frei, eigenes schon
    w.entscheide({"hook_event_name": "SessionEnd", "session_id": "A"}, TAG)
    assert w.SPERRE.exists()
    w.entscheide({"hook_event_name": "SessionEnd", "session_id": "B"}, TAG)
    assert not w.SPERRE.exists()
    assert "SPERRE FREI" in w.PROTOKOLL.read_text(encoding="utf-8")


def test_play():
    # S7even spielt: Play läuft, kein Chat hat kurz davor zugegriffen
    frisch()
    log_schreiben(PIE_START)
    assert "Play läuft seit" in w.entscheide(bash(REMOTE, sid="A"), TAG + timedelta(minutes=1))[1]
    assert not w.SPERRE.exists()
    # eigener Play-Start: A greift 12:00:00 ohne Play zu, Play startet 12:00:30 -> A darf weiter, B nicht
    frisch()
    assert art(bash(REMOTE, sid="A"), TAG) is None
    log_schreiben(PIE_START)
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=1)) is None
    assert art(mcp(sid="B"), TAG + timedelta(minutes=1)) == "sperren"
    # Play beendet
    log_schreiben(PIE_START, PIE_ENDE)
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=6)) is None
    # Play laut Log, aber kein Editor mehr (Absturz) -> kein Play
    frisch()
    log_schreiben(PIE_START)
    w.editor_laeuft = lambda: False
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=1)) is None
    w.editor_laeuft = lambda: True
    # Backup-Logs zählen nicht
    frisch()
    (w.LOGDIR / "Ash-backup-2026.11.11-10.00.00.log").write_text(PIE_START + "\n", encoding="utf-8")
    assert art(bash(REMOTE, sid="A"), TAG) is None


def test_log_wahl():
    # Ash_2.log ist neuer als Ash.log -> Ash_2.log gilt
    frisch()
    os.utime(w.LOGDIR / "Ash.log", (1, 1))
    (w.LOGDIR / "Ash_2.log").write_text(PIE_START + "\n", encoding="utf-8")
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=1)) == "sperren"
    (w.LOGDIR / "Ash_2.log").unlink()
```

- [ ] **Schritt 2: Tests ausführen, sie müssen scheitern**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_wache.py`
Erwartet: `AssertionError` in `test_log_wahl` (Editorzugriffe werden noch nicht geprüft)

- [ ] **Schritt 3: Funktionen einfügen**

In `Tools/hooks/ash_wache.py` unter den Konstanten (nach `NACHT_HINWEIS`) einfügen:

```python
VERWAIST = timedelta(minutes=45)
EIGENES_PLAY = timedelta(minutes=2)
PIE_START = "Created PIE world"
PIE_ENDE = "Shutting down PIE"
LOGZEIT = re.compile(r"^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d)")
```

Nach der Funktion `skripte` einfügen:

```python
def editor_laeuft():
    try:
        aus = subprocess.run(["tasklist", "/FI", "IMAGENAME eq UnrealEditor.exe", "/NH"],
                             capture_output=True, text=True, timeout=5).stdout
        return "UnrealEditor.exe" in aus
    except Exception:
        return True  # im Zweifel als laufend werten


def skript_laeuft():
    cmd = ("(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "
           "'ue_remote\\.py|run_check' }).Count")
    try:
        aus = subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        return aus not in ("", "0")
    except Exception:
        return True  # im Zweifel Sperre nicht übernehmen


def aktives_log():
    kandidaten = [p for p in LOGDIR.glob("Ash*.log") if "-backup-" not in p.name]
    return max(kandidaten, key=lambda p: p.stat().st_mtime, default=None)


def play_status():
    """(laeuft, start_utc) aus dem Ende des aktiven Editor-Logs (Logzeiten sind UTC)."""
    log = aktives_log()
    if log is None:
        return False, None
    with open(log, "rb") as f:
        f.seek(max(0, log.stat().st_size - 2_000_000))
        zeilen = f.read().decode("utf-8", "replace").splitlines()
    start = ende = None
    for i, zeile in enumerate(zeilen):
        if PIE_START in zeile:
            start = i
        elif PIE_ENDE in zeile:
            ende = i
    if start is None or (ende is not None and ende > start) or not editor_laeuft():
        return False, None
    m = LOGZEIT.match(zeilen[start])
    return True, (datetime(*map(int, m.groups()), tzinfo=timezone.utc) if m else None)


def lies_sperre():
    try:
        return json.loads(SPERRE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def schreibe_sperre(daten, neu):
    text = json.dumps(daten, ensure_ascii=False)
    if neu:  # exklusiv anlegen: FileExistsError, wenn ein anderer Chat schneller war
        fd = os.open(SPERRE, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        tmp = SPERRE.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, SPERRE)


def uhr(iso_oder_zeit):
    t = datetime.fromisoformat(iso_oder_zeit) if isinstance(iso_oder_zeit, str) else iso_oder_zeit
    return t.astimezone().strftime("%H:%M")


def editor_regel(sid, cwd, jetzt):
    """Play- und Sperrprüfung für einen Editorzugriff; holt oder erneuert die Sperre."""
    sperre = lies_sperre()
    eigen = sperre is not None and sperre.get("chat") == sid
    if sperre and not eigen:
        if jetzt - datetime.fromisoformat(sperre["zuletzt"]) >= VERWAIST and not skript_laeuft():
            protokoll(jetzt, sid, "SPERRE ÜBERNOMMEN", f"verwaist von {sperre['chat'][:8]}", "")
            SPERRE.unlink(missing_ok=True)
            sperre = None
        else:
            return "sperren", (f"Editor gehört Chat {sperre['chat'][:8]} seit {uhr(sperre['geholt'])} Uhr."
                               " Nur ohne Editor vorbereiten (Entscheidung 0010)")
    laeuft, start = play_status()
    if laeuft:
        ohne_play = datetime.fromisoformat(sperre["ohne_play"]) if eigen and sperre.get("ohne_play") else None
        if not (ohne_play and start and timedelta(0) <= start - ohne_play <= EIGENES_PLAY):
            seit = uhr(start) if start else "?"
            return "sperren", (f"Play läuft seit {seit} Uhr und wurde nicht von diesem Chat gestartet."
                               " Warten, bis Play beendet ist (CLAUDE.md, Editor und Play)")
    daten = sperre if eigen else {"chat": sid, "ordner": cwd, "geholt": jetzt.isoformat()}
    daten["zuletzt"] = jetzt.isoformat()
    if not laeuft:
        daten["ohne_play"] = jetzt.isoformat()
    try:
        schreibe_sperre(daten, neu=not eigen)
    except FileExistsError:
        return "sperren", "Ein anderer Chat hat den Editor gerade übernommen. Nur ohne Editor vorbereiten"
    if not eigen:
        protokoll(jetzt, sid, "SPERRE GEHOLT", "", cwd or "")
    return None
```

Die Funktion `entscheide` vollständig ersetzen durch:

```python
def entscheide(ereignis, jetzt):
    """Hauptregel. jetzt: Zeit mit Zeitzone (UTC). Rückgabe (art, grund) oder None."""
    sid = ereignis.get("session_id", "?")
    if ereignis.get("hook_event_name") == "SessionEnd":
        sperre = lies_sperre()
        if sperre and sperre.get("chat") == sid:
            SPERRE.unlink(missing_ok=True)
            protokoll(jetzt, sid, "SPERRE FREI", "Chat beendet", "")
        return None
    tool = ereignis.get("tool_name", "")
    eingabe = ereignis.get("tool_input") or {}
    cwd = ereignis.get("cwd")
    ergebnis = editor_regel(sid, cwd, jetzt) if editor_zugriff(tool, eingabe) else None
    ergebnis = ergebnis or gefahr(tool, eingabe, cwd)
    if ergebnis and ergebnis[0] == "fragen" and nacht(jetzt):
        ergebnis = ("sperren", ergebnis[1] + "." + NACHT_HINWEIS)
    return ergebnis
```

- [ ] **Schritt 4: Tests ausführen, sie müssen bestehen**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_wache.py`
Erwartet: `OK, 7 Testgruppen`

- [ ] **Schritt 5: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -3 --format='%h %gs'
git add Tools/hooks/ash_wache.py Tools/hooks/test_ash_wache.py
git commit -m "Ash-Wache: Play-Erkennung aus Ash.log und Editorsperre (Schutz-Hooks Aufgabe 2)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/hooks/ash_wache.py Tools/hooks/test_ash_wache.py
```

---

### Aufgabe 3: Einbau im Probebetrieb

**Dateien:**
- Neu: `Tools/hooks/ash_wache.json`
- Neu: `.claude/settings.json` (Projekt-Einstellungen, wird committet)
- Ändern: `CLAUDE.md` (eine Zeile unter „Git“), `docs/README.md` (Landkarte)

**Schnittstellen:**
- Nutzt: `ash_wache.py` aus Aufgabe 1 und 2.

- [ ] **Schritt 1: Prüfen, dass `.claude/settings.json` nicht existiert und nicht ignoriert wird**

Ausführen: `cd /g/Game && ls .claude/settings.json; git check-ignore -v .claude/settings.json`
Erwartet: „No such file“ und keine Ausgabe von `check-ignore`. Existiert die Datei doch, nur den Block `"hooks"` ergänzen, nichts überschreiben.

- [ ] **Schritt 2: Einstellungen anlegen**

`Tools/hooks/ash_wache.json`:

```json
{ "modus": "probe" }
```

`.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Write|Edit|mcp__unreal-mcp__.*",
        "hooks": [
          {
            "type": "command",
            "command": "\"G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe\" -I G:/Game/Tools/hooks/ash_wache.py",
            "timeout": 15
          }
        ]
      }
    ],
    "SessionEnd": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "\"G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe\" -I G:/Game/Tools/hooks/ash_wache.py",
            "timeout": 15
          }
        ]
      }
    ]
  }
}
```

- [ ] **Schritt 3: Trockenlauf mit echten Pfaden (ohne Editorzugriff)**

```bash
cd /g/Game
printf '%s' '{"hook_event_name":"PreToolUse","session_id":"trocken01","cwd":"G:/Game","tool_name":"Bash","tool_input":{"command":"git clean -n"}}' \
 | "/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/ash_wache.py; echo "exit=$?"
tail -1 /h/ASH/Saved/ash_wache.log
```

Erwartet: keine Ausgabe vom Skript, `exit=0`, letzte Protokollzeile enthält `trocken0` und `WÜRDE SPERREN`.

- [ ] **Schritt 4: Echter Hook-Test in einem neuen Chat**

S7even öffnet einen neuen Chat in G:\Game (Hooks werden beim Chat-Start geladen) und lässt dort `git clean -n` ausführen; der Befehl löscht nichts, er listet nur. Danach im Protokoll prüfen:

```bash
tail -3 /h/ASH/Saved/ash_wache.log
```

Erwartet: eine Zeile `WÜRDE SPERREN … kein git clean …` mit der Kennung des neuen Chats. Fehlt sie, ist der Hook nicht aktiv: Einstellungen in der App prüfen (Hook-Freigabe), nicht scharf schalten.

- [ ] **Schritt 5: Regel und Landkarte nachtragen**

In `CLAUDE.md` unter „## Git“ als letzte Zeile ergänzen:

```markdown
- Die Ash-Wache (`Tools/hooks/ash_wache.py`, Protokoll `H:/ASH/Saved/ash_wache.log`) setzt Editorsperre, Play-Warten, Git- und Löschregeln durch. Sperren nicht umgehen. Die Editorsperre `H:/ASH/Saved/ash_editor.lock` löscht nur ihr Besitzer-Chat oder S7even.
```

In `docs/README.md` beim passenden Abschnitt für Werkzeuge eine Zeile ergänzen:

```markdown
- `superpowers/specs/2026-11-11-schutz-hooks-design.md` – Ash-Wache: Schutz-Hooks und Editorsperre (Entwurf), Plan `superpowers/plans/2026-11-11-schutz-hooks.md`, Skript `Tools/hooks/ash_wache.py`
```

- [ ] **Schritt 6: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -3 --format='%h %gs'
git add Tools/hooks/ash_wache.json .claude/settings.json CLAUDE.md docs/README.md
git commit -m "Ash-Wache im Probebetrieb eingebaut (Hooks in .claude/settings.json, Regel in CLAUDE.md)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/hooks/ash_wache.json .claude/settings.json CLAUDE.md docs/README.md
```

Vor dem Commit mit `git diff -- CLAUDE.md docs/README.md` prüfen, dass nur die eigene Zeile drin ist; fremde ungespeicherte Änderungen in diesen Dateien nicht mitnehmen (dann nur die eigene Zeile per `git add -p` aufnehmen).

---

### Aufgabe 4: Probetag auswerten und scharf schalten (frühestens 12.11.)

**Dateien:**
- Ändern: `Tools/hooks/ash_wache.json`, bei Fehlalarmen `Tools/hooks/ash_wache.py` und `Tools/hooks/test_ash_wache.py`

- [ ] **Schritt 1: Protokoll auswerten**

```bash
grep -a -E "WÜRDE|FEHLER|SPERRE" /h/ASH/Saved/ash_wache.log | tail -100
```

Jede Zeile einordnen: richtig erkannt, Fehlalarm, Fehler der Wache. Zusätzlich die offenen Fragen des Entwurfs beantworten: Wurde eine Sperre wegen 45 Minuten zu früh übernommen? Lief die Nachtwache ungehindert?

- [ ] **Schritt 2: Fehlalarme beheben**

Für jeden Fehlalarm zuerst einen Fall in `test_ash_wache.py` ergänzen, der scheitert, dann das Muster in `ash_wache.py` anpassen, Test bestehen lassen. Keine Regel abschwächen, die im Entwurf steht, ohne S7even zu fragen.

- [ ] **Schritt 3: S7even die Auswertung zeigen und um Ja zum Scharfschalten bitten**

Kurzer Bericht: Anzahl Treffer je Regel, Fehlalarme und Behebung, Fehler. Erst nach Ja weiter.

- [ ] **Schritt 4: Scharf schalten**

`Tools/hooks/ash_wache.json`:

```json
{ "modus": "scharf" }
```

Danach in einem neuen Chat `git clean -n` ausführen lassen. Erwartet: Claude Code meldet „Ash-Wache: kein git clean …“ und führt den Befehl nicht aus.

- [ ] **Schritt 5: Commit und STAND**

```bash
cd /g/Game && git fetch -q && git reflog -3 --format='%h %gs'
git add Tools/hooks/
git commit -m "Ash-Wache scharf geschaltet nach Probetag (Freigabe S7even)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/hooks/
```

In `docs/STAND.md` den Punkt „Ash-Wache Probebetrieb“ nach „Fertig“ verschieben.

## Abschluss

- Teilprojekt 1 ist fertig, wenn die Wache scharf läuft, der Selbsttest besteht und ein echter Sperrfall im neuen Chat gesehen wurde.
- Danach folgt Teilprojekt 2 (Zustandsquelle und Statuszeile). Es liest `ash_editor.lock`, `ash_wache.log` und `play_status()`.
