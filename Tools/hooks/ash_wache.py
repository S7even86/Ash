"""Ash-Wache: Schutz-Hook für Claude Code.
Entwurf: docs/superpowers/specs/2026-11-11-schutz-hooks-design.md
Liest das Hook-Ereignis von stdin und entscheidet: sperren, fragen oder durchlassen.
Aufruf (aus .claude/settings.json): <Engine-Python> -I G:/Game/Tools/hooks/ash_wache.py"""
import json, os, re, subprocess, sys, time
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
    r"(^|[;&|]\s*|python\S*\"?\s+(-\w+\s+(\w+\s+)?)*|bash\s+(-\w+\s+)*|-File\s+)\S*"
    r"(ue_remote\.py|run_check\w*\.sh|run_look\.sh|run_fp_look\.sh|pruefrunde\w*\.(sh|py)|pie_\w+\.ps1|confirm_pie_dialog\.ps1)",
    re.M)

GIT = r"\bgit\b(?:\s+-[Cc]\s+\S+|\s+--\S+)*\s+"  # git mit Vorab-Schaltern wie -C <ordner> oder -c x=y
CHECKOUT_GRUND = "kein git checkout/restore auf Dateien oder Ordner, dort liegen fremde Änderungen (CLAUDE.md, Git)"
IMMER_SPERREN = [
    (re.compile(GIT + r"stash\b(?!\s+(list|show)\b)"), "kein git stash (CLAUDE.md, Git)"),
    (re.compile(GIT + r"reset\b[^|;&\n]*--hard"), "kein git reset --hard (CLAUDE.md, Git)"),
    (re.compile(GIT + r"checkout\b[^|;&\n]*\s--(\s|$)"), CHECKOUT_GRUND),
    (re.compile(GIT + r"checkout\s+\.(\s|$)"), CHECKOUT_GRUND),
    (re.compile(GIT + r"restore\b(?![^|;&\n]*--staged)"), CHECKOUT_GRUND),
    (re.compile(GIT + r"clean\b"), "kein git clean, er löscht unversionierte Dateien"),
]
GIT_FRAGEN = [
    (re.compile(GIT + r"push\b"), "Push nur nach Ja von S7even"),
    (re.compile(r"\bgh\s+pr\s+create\b"), "Pull Request nur nach Ja von S7even"),
    (re.compile(GIT + r"rm\b"), "Löschen nur nach Ja von S7even"),
]
ASSET_LOESCHEN = re.compile(r"\b(rm|del|rmdir|Remove-Item)\b[^|;&\n]*(\.(uasset|umap)\b|[/\\]Content[/\\])", re.I)
SKRIPT_LOESCHT = re.compile(r"delete_asset|delete_directory|delete_loaded_asset")
SKRIPT_RELOAD = re.compile(r"reload_packages")
CONTENT = re.compile(r"^(g:/game/ash/content|h:/ash/content)/", re.I)
NACHT_HINWEIS = (" Nachts gesperrt: vorsichtigsten Weg nehmen und die Frage in docs/STAND.md"
                 " unter „Fragen für morgens“ eintragen.")
VERWAIST = timedelta(minutes=45)
EIGENES_PLAY = timedelta(minutes=2)
PIE_START = "Created PIE world"
PIE_ENDE = "Shutting down PIE"
LOGZEIT = re.compile(r"^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d)")


def nacht(jetzt):
    stunde = jetzt.astimezone().hour
    return stunde >= 23 or stunde < 8


def ohne_heredoc(befehl):
    return re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$", "", befehl, flags=re.S | re.M)


def ohne_text(befehl):
    """Befehl ohne Heredoc-Inhalte und Zitate, damit Commit-Texte keine Regel auslösen."""
    return re.sub(r"\"[^\"]*\"|'[^']*'", '""', ohne_heredoc(befehl))


SHELLS = ("Bash", "PowerShell")


def editor_zugriff(tool, eingabe):
    if tool in SHELLS:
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


def editor_laeuft():
    try:
        aus = subprocess.run(["tasklist", "/FI", "IMAGENAME eq UnrealEditor.exe", "/NH"],
                             capture_output=True, text=True, timeout=5).stdout
        return "UnrealEditor.exe" in aus
    except Exception:
        return True  # im Zweifel als laufend werten


def skript_laeuft():
    # $_.ProcessId -ne $PID: die Abfrage selbst enthält das Suchmuster und darf sich nicht mitzählen
    cmd = ("@(Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -match "
           "'ue_remote\\.py|run_check' }).Count")
    try:
        aus = subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                             capture_output=True, text=True, timeout=6).stdout.strip()
        return aus not in ("", "0")
    except Exception:
        return True  # im Zweifel Sperre nicht übernehmen


def aktives_log():
    """Ash.log, oder Ash_2.log, wenn der Editor Ash.log beim Start nicht bekam (nie AshStandalone*.log)."""
    kandidaten = [p for p in (LOGDIR / "Ash.log", LOGDIR / "Ash_2.log") if p.exists()]
    return max(kandidaten, key=lambda p: p.stat().st_mtime, default=None)


def play_status():
    """(laeuft, start_utc) aus dem Ende des aktiven Editor-Logs (Logzeiten sind UTC)."""
    log = aktives_log()
    if log is None:
        return False, None
    groesse = log.stat().st_size
    for ab in (max(0, groesse - 2_000_000), 0):  # erst die letzten 2 MB, ohne Treffer die ganze Datei
        with open(log, "rb") as f:
            f.seek(ab)
            zeilen = f.read().decode("utf-8", "replace").splitlines()
        start = ende = None
        for i, zeile in enumerate(zeilen):
            if PIE_START in zeile:
                start = i
            elif PIE_ENDE in zeile:
                ende = i
        if start is not None or ende is not None or ab == 0:
            break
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


def sperre_kaputt():
    """Sperrdatei da, aber kein gültiges JSON und älter als 10 s (abgebrochener Hook)."""
    try:
        return SPERRE.exists() and lies_sperre() is None and time.time() - SPERRE.stat().st_mtime > 10
    except OSError:
        return False


def beiseite(gelesen, sid):
    """Verwaiste Sperre atomar beiseiteschieben. True nur, wenn genau die gelesene Sperre entfernt wurde."""
    alt = SPERRE.with_name(f"ash_editor.alt.{sid[:8]}")
    try:
        os.replace(SPERRE, alt)
    except FileNotFoundError:
        return False
    try:
        inhalt = json.loads(alt.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        inhalt = None
    if inhalt != gelesen:  # ein anderer Chat war schneller: seine Sperre zurücklegen
        try:
            os.rename(alt, SPERRE)
        except OSError:
            alt.unlink(missing_ok=True)
        return False
    alt.unlink(missing_ok=True)
    return True


def uhr(iso_oder_zeit):
    t = datetime.fromisoformat(iso_oder_zeit) if isinstance(iso_oder_zeit, str) else iso_oder_zeit
    return t.astimezone().strftime("%H:%M")


def play_gehoert(sperre, start):
    """Gehört das laufende Play dem Chat mit der Sperre? Start höchstens 2 Minuten nach dessen letztem Zugriff ohne Play."""
    ohne_play = datetime.fromisoformat(sperre["ohne_play"]) if sperre and sperre.get("ohne_play") else None
    return bool(ohne_play and start and timedelta(0) <= start - ohne_play <= EIGENES_PLAY)


MELDUNG = re.compile(r"^(WÜRDE )?(SPERREN|FRAGEN)$")


def letzte_meldung():
    """Letzte Sperre oder Rückfrage der Wache (auch Probe-Treffer) aus dem Protokoll, sonst None."""
    try:
        zeilen = PROTOKOLL.read_text(encoding="utf-8").splitlines()[-500:]
    except OSError:
        return None
    for zeile in reversed(zeilen):
        teile = zeile.split("\t")
        if len(teile) >= 4 and MELDUNG.match(teile[2]):
            zeit = datetime.strptime(teile[0], "%Y-%m-%d %H:%M:%SZ").replace(tzinfo=timezone.utc)
            return {"zeit": zeit.isoformat(), "chat": teile[1], "was": teile[2], "grund": teile[3]}
    return None


def zustand(jetzt):
    """Lesemodus für Anzeigen: ändert nichts (keine Sperre, kein Protokoll)."""
    sperre = lies_sperre()
    laeuft, start = play_status()
    eigen = laeuft and play_gehoert(sperre, start)
    return {
        "editor": editor_laeuft(),
        "play": {"laeuft": laeuft, "seit": start.isoformat() if laeuft and start else None,
                 "von": ("chat" if eigen else "S7even") if laeuft else None,
                 "chat": sperre["chat"] if eigen else None},
        "sperre": {k: sperre.get(k) for k in ("chat", "geholt", "zuletzt")} if sperre else None,
        "wache": {"modus": modus(), "nacht": nacht(jetzt), "letzte": letzte_meldung()},
    }


def zustand_json(jetzt):
    try:
        return json.dumps(zustand(jetzt))
    except Exception as fehler:
        return json.dumps({"fehler": f"{type(fehler).__name__}: {fehler}"})


def editor_regel(sid, cwd, jetzt):
    """Play- und Sperrprüfung für einen Editorzugriff; holt oder erneuert die Sperre."""
    if sperre_kaputt():
        protokoll(jetzt, sid, "SPERRE KAPUTT", "unlesbare Sperrdatei entfernt", "")
        SPERRE.unlink(missing_ok=True)
    sperre = lies_sperre()
    eigen = sperre is not None and sperre.get("chat") == sid
    if sperre and not eigen:
        if jetzt - datetime.fromisoformat(sperre["zuletzt"]) >= VERWAIST and not skript_laeuft():
            if not beiseite(sperre, sid):
                return "sperren", "Ein anderer Chat hat den Editor gerade übernommen. Nur ohne Editor vorbereiten"
            protokoll(jetzt, sid, "SPERRE ÜBERNOMMEN", f"verwaist von {sperre['chat'][:8]}", "")
            sperre = None
        else:
            return "sperren", (f"Editor gehört Chat {sperre['chat'][:8]} seit {uhr(sperre['geholt'])} Uhr."
                               " Nur ohne Editor vorbereiten (Entscheidung 0010)")
    laeuft, start = play_status()
    if laeuft:
        if not (eigen and play_gehoert(sperre, start)):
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
        neu = lies_sperre()
        if neu and neu.get("chat") == sid:  # paralleler Aufruf desselben Chats war schneller
            return None
        return "sperren", "Ein anderer Chat hat den Editor gerade übernommen. Nur ohne Editor vorbereiten"
    if not eigen:
        protokoll(jetzt, sid, "SPERRE GEHOLT", "", cwd or "")
    return None


def gefahr(tool, eingabe, cwd):
    """Regeln ohne Editorzustand. Rückgabe (art, grund) oder None; art 'sperren' oder 'fragen'."""
    if tool in SHELLS:
        befehl = eingabe.get("command", "")
        ohne = ohne_text(befehl)
        for rx, grund in IMMER_SPERREN:
            if rx.search(ohne):
                return "sperren", grund
        # reload_packages/delete_asset wirken nur im Editor: nur bei echtem Editorzugriff prüfen (nicht bei grep, Commit-Texten)
        text = befehl + "\n" + skripte(befehl, cwd) if editor_zugriff(tool, eingabe) else ""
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
    elif tool == MCP + "call_tool":
        text = json.dumps(eingabe)  # auch Code in den Argumenten prüfen
        if SKRIPT_RELOAD.search(text):
            return "sperren", "kein reload_packages, lieber S7even den Editor neu starten lassen (CLAUDE.md, Editor)"
        if "delete" in str(eingabe.get("tool_name", "")).lower() or SKRIPT_LOESCHT.search(text):
            return "fragen", "Assets löschen nur nach Ja von S7even"
    return None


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
    if "--zustand" in sys.argv:
        print(zustand_json(jetzt))
        return 0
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
