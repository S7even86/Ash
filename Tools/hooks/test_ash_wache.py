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
