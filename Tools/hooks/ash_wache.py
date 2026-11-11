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
