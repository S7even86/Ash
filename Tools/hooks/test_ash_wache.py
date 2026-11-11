"""Selbsttest der Ash-Wache. Aufruf: <Engine-Python> -I Tools/hooks/test_ash_wache.py
Arbeitet nur mit Testpfaden in einem Temp-Ordner, nie mit dem echten Log oder der echten Sperre."""
import json, os, subprocess, sys, tempfile, time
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
    assert w.editor_zugriff("PowerShell", {"command": "& G:/Game/Tools/pie_taste.ps1 E; python G:/Game/Tools/ue_remote.py x.py"})


def test_powershell():
    ps = {"hook_event_name": "PreToolUse", "session_id": "A", "cwd": str(TMP), "tool_name": "PowerShell",
          "tool_input": {"command": "git stash"}}
    assert art(ps) == "sperren"
    ps["tool_input"] = {"command": "Remove-Item H:/ASH/Content/Maps/L_X.umap"}
    assert art(ps) == "fragen"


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


def test_befunde():
    frisch()
    # Python-Schalter vor ue_remote.py
    assert w.editor_zugriff("Bash", {"command": '"G:/py/python.exe" -I G:/Game/Tools/ue_remote.py x.py'})
    assert w.editor_zugriff("Bash", {"command": "python -u -X utf8 Tools/ue_remote.py x.py"})
    # Suchen und Commit-Texte lösen nichts aus
    assert art(bash("grep -rn reload_packages Tools/")) is None
    assert art(bash('git commit -m "kein reload_packages mehr"')) is None
    assert art(bash("rg delete_asset Tools/"), NACHT) is None
    # weitere Git-Formen
    assert art(bash("git checkout HEAD -- Tools/x")) == "sperren"
    assert art(bash("git checkout main -- docs/")) == "sperren"
    assert art(bash("git restore .")) == "sperren"
    assert art(bash("git restore --staged docs/x.md")) is None
    assert art(bash("git -C G:/Game stash")) == "sperren"
    assert art(bash("git -c core.x=y reset --hard")) == "sperren"
    assert art(bash("git checkout -b neu")) is None
    # Ordner in Content löschen
    assert art(bash("rm -rf G:/Game/Ash/Content/Ash/Dev/Drall_Test")) == "fragen"
    assert art(bash("Remove-Item -Recurse H:\\ASH\\Content\\Ash\\Dev")) == "fragen"
    # Code in MCP-Argumenten
    e = mcp("execute_python")
    e["tool_input"]["arguments"] = {"code": "unreal.EditorLoadingAndSavingUtils.reload_packages([])"}
    assert art(e) == "sperren"


def test_sperre_robust():
    # kaputte, ältere Sperrdatei wird ersetzt
    frisch()
    w.SPERRE.write_text("", encoding="utf-8")
    os.utime(w.SPERRE, (time.time() - 60, time.time() - 60))
    assert art(bash(REMOTE, sid="A")) is None
    assert json.loads(w.SPERRE.read_text(encoding="utf-8"))["chat"] == "A"

    # Übernahme-Wettlauf: während B prüft, holt C die verwaiste Sperre -> B gesperrt, C behält sie
    def c_kommt_zuvor():
        w.SPERRE.write_text(json.dumps({"chat": "C", "ordner": "x", "geholt": TAG.isoformat(),
                                        "zuletzt": (TAG + timedelta(minutes=60)).isoformat()}), encoding="utf-8")
        return False
    w.skript_laeuft = c_kommt_zuvor
    assert art(bash(REMOTE, sid="B"), TAG + timedelta(minutes=60)) == "sperren"
    w.skript_laeuft = lambda: False
    assert json.loads(w.SPERRE.read_text(encoding="utf-8"))["chat"] == "C"

    # paralleler Aufruf desselben Chats legt die Sperre zwischen Lesen und Schreiben an
    frisch()
    echt = w.play_status

    def a_parallel():
        w.SPERRE.write_text(json.dumps({"chat": "A", "ordner": "x", "geholt": TAG.isoformat(),
                                        "zuletzt": TAG.isoformat()}), encoding="utf-8")
        return False, None
    w.play_status = a_parallel
    assert art(bash(REMOTE, sid="A")) is None
    w.play_status = echt


def test_play_lang():
    # AshStandalone-Log ist neuer, zählt aber nicht
    frisch()
    log_schreiben(PIE_START)
    os.utime(w.LOGDIR / "Ash.log", (1, 1))
    (w.LOGDIR / "AshStandalone.log").write_text("nichts\n", encoding="utf-8")
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=1)) == "sperren"
    (w.LOGDIR / "AshStandalone.log").unlink()
    # lange Play-Sitzung: Startzeile liegt mehr als 2 MB vor dem Ende
    frisch()
    log_schreiben(PIE_START, *(["[2026.11.11-12.01.00:000][  5]LogTemp: viel Text " + "x" * 100] * 25000))
    assert art(bash(REMOTE, sid="A"), TAG + timedelta(minutes=1)) == "sperren"


def test_zustand():
    # S7even spielt, keine Sperre, kein Protokoll
    frisch()
    w.PROTOKOLL.unlink(missing_ok=True)
    log_schreiben(PIE_START)
    z = w.zustand(TAG + timedelta(minutes=1))
    assert z["editor"] is True and z["sperre"] is None
    assert z["play"] == {"laeuft": True, "seit": "2026-11-11T12:00:30+00:00", "von": "S7even", "chat": None}
    assert z["wache"]["letzte"] is None and z["wache"]["nacht"] is False
    assert not w.SPERRE.exists() and not w.PROTOKOLL.exists()   # Lesemodus ändert nichts
    # Chat A startet Play selbst
    frisch()
    assert art(bash(REMOTE, sid="A"), TAG) is None
    log_schreiben(PIE_START)
    vorher = w.SPERRE.read_text(encoding="utf-8")
    zeilen = w.PROTOKOLL.read_text(encoding="utf-8")
    z = w.zustand(TAG + timedelta(minutes=1))
    assert z["play"]["von"] == "chat" and z["play"]["chat"] == "A"
    assert z["sperre"]["chat"] == "A" and set(z["sperre"]) == {"chat", "geholt", "zuletzt"}
    assert w.SPERRE.read_text(encoding="utf-8") == vorher
    assert w.PROTOKOLL.read_text(encoding="utf-8") == zeilen
    # letzte Meldung: Sperrwechsel zählen nicht, Probe-Treffer schon
    w.protokoll(TAG, "B", "WÜRDE SPERREN", "kein git stash (CLAUDE.md, Git)", "git stash")
    w.protokoll(TAG + timedelta(minutes=2), "B", "SPERRE GEHOLT", "", "G:/Game")
    letzte = w.zustand(TAG)["wache"]["letzte"]
    assert letzte == {"zeit": "2026-11-11T12:00:00+00:00", "chat": "B", "was": "WÜRDE SPERREN",
                      "grund": "kein git stash (CLAUDE.md, Git)"}
    # kein Play: von und chat leer
    log_schreiben(PIE_START, PIE_ENDE)
    assert w.zustand(TAG)["play"] == {"laeuft": False, "seit": None, "von": None, "chat": None}
    # Fehler wird als JSON gemeldet
    echt = w.editor_laeuft
    w.editor_laeuft = lambda: 1 / 0
    assert "fehler" in json.loads(w.zustand_json(TAG))
    w.editor_laeuft = echt
    # Kommandozeile
    env = dict(os.environ, ASH_WACHE_LOGDIR=str(w.LOGDIR), ASH_WACHE_SPERRE=str(w.SPERRE),
               ASH_WACHE_PROTOKOLL=str(w.PROTOKOLL))
    r = subprocess.run([sys.executable, "-I", str(Path(w.__file__)), "--zustand"], capture_output=True, env=env, timeout=60)
    assert r.returncode == 0 and "wache" in json.loads(r.stdout.decode("utf-8"))


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"OK, {len(tests)} Testgruppen")
