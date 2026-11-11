"""Selbsttest von ash_morgen. Aufruf: <Engine-Python> -I Tools/hooks/test_ash_morgen.py (nur Temp-Ordner)."""
import json, os, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ash_morgen as am
import ash_wache as w

TMP = Path(tempfile.mkdtemp())
am.REPO = TMP
am.STAND = TMP / "STAND.md"
am.ARCHIV = TMP / "archiv" / "fragen-antworten.md"
am.NACHTLOG = TMP / "nachtwache-log.md"
am.AUTOSAVES = TMP / "Autosaves"
am.CHATS = TMP / "ash_chats"
w.LOGDIR = TMP / "Logs"
w.PROTOKOLL = TMP / "ash_wache.log"
JETZT = datetime(2026, 11, 12, 7, 5, tzinfo=timezone.utc)   # 08:05 Ortszeit

STAND = ("# Stand\r\n## Läuft gerade\r\n- **X:** nicht gemeint\r\n## Fragen für morgens\r\n\r\n"
         "Nachts fragt kein Chat, Einleitung.\r\n\r\n**Allgemein**\r\n"
         "- **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. [Chat: local_abc-123]\r\n\r\n"
         "**U5 Figur (Nacht 09./10.11.)**\r\n"
         "- Frau in U5 oder später? Vorläufig später. Danach mehr.\r\n  Folgezeile mit Details\r\n"
         "- Ohne vorläufigen Weg\r\n## Fertig\r\n- **Alt:** z\r\n")


def test_fragen():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    f = am.sammeln(JETZT)["fragen"]
    assert len(f) == 3
    assert f[0] == {"id": am.kennung("- **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. [Chat: local_abc-123]"),
                    "gruppe": "Allgemein", "text": "**Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen.",
                    "vorlaeufig": "nur vorschlagen.", "chat": "local_abc-123"}
    assert f[1]["gruppe"] == "U5 Figur (Nacht 09./10.11.)" and f[1]["vorlaeufig"] == "später."
    assert f[1]["text"].endswith("Folgezeile mit Details") and f[1]["chat"] == ""
    assert f[2]["vorlaeufig"] == "" and f[2]["text"] == "Ohne vorläufigen Weg"
    assert am.sammeln(JETZT)["fragen"][0]["id"] == f[0]["id"]   # Kennung stabil


def test_uebernehmen():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    am.ARCHIV.unlink(missing_ok=True)
    f = am.sammeln(JETZT)["fragen"]
    r = am.uebernehmen([{"id": f[0]["id"], "wahl": "bestaetigt", "text": ""},
                        {"id": f[1]["id"], "wahl": "anders", "text": "gleich in U5"},
                        {"id": "gibtsnicht", "wahl": "bestaetigt", "text": ""}], JETZT)
    assert r[0] == {"id": f[0]["id"], "gefunden": True, "chat": "local_abc-123", "frage": f[0]["text"],
                    "antwort": "bestätigt (vorläufiger Weg)"}
    assert r[1]["antwort"] == "anders: gleich in U5" and r[2] == {"id": "gibtsnicht", "gefunden": False}
    erwartet = STAND.replace(
        "- **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. [Chat: local_abc-123]\r\n", "").replace(
        "- Frau in U5 oder später? Vorläufig später. Danach mehr.\r\n  Folgezeile mit Details\r\n", "")
    assert am.STAND.read_bytes() == erwartet.encode("utf-8")
    archiv = am.ARCHIV.read_text(encoding="utf-8")
    assert archiv.startswith("# Beantwortete Fragen für morgens")
    assert "- 12.11.2026 · Allgemein · **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. → **bestätigt (vorläufiger Weg)**" in archiv
    assert "· U5 Figur (Nacht 09./10.11.) · Frau in U5" in archiv and "→ **anders: gleich in U5**" in archiv
    # nichts gefunden -> nichts geändert
    vorher = am.STAND.read_bytes()
    assert am.uebernehmen([{"id": "gibtsnicht", "wahl": "bestaetigt", "text": ""}], JETZT) == [{"id": "gibtsnicht", "gefunden": False}]
    assert am.STAND.read_bytes() == vorher


def test_bericht():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    am.AUTOSAVES.mkdir(parents=True, exist_ok=True)
    (am.AUTOSAVES / "PackageRestoreData_nachtwache_20261112_013000.json").write_text("{}", encoding="utf-8")
    (am.AUTOSAVES / "PackageRestoreData_nachtwache_20261111_120000.json").write_text("{}", encoding="utf-8")
    w.PROTOKOLL.write_text("2026-11-11 23:30:00Z\tA\tWÜRDE SPERREN\tg\t'x'\n2026-11-11 10:00:00Z\tA\tWÜRDE SPERREN\tg\t'x'\n"
                           "2026-11-12 01:00:00Z\tB\tSPERRE GEHOLT\t\t'x'\n", encoding="utf-8")
    am.NACHTLOG.write_text("".join(f"0{i % 10}:00 | WACHE OK | geweckt: - | neu gestartet: -\n" for i in range(30)), encoding="utf-8")
    am.CHATS.mkdir(parents=True, exist_ok=True)
    (am.CHATS / "a.json").write_text(json.dumps({"titel": "Alt", "zustand": "beendet", "aktualisiert": "2026-11-10T10:00:00.000Z"}), encoding="utf-8")
    (am.CHATS / "b.json").write_text(json.dumps({"titel": "Bau", "zustand": "fertig", "aktualisiert": "2026-11-12T05:00:00.000Z"}), encoding="utf-8")
    (am.CHATS / "kaputt.json").write_text("{halb", encoding="utf-8")
    b = am.sammeln(JETZT)["bericht"]
    assert b["fenster_ab"].startswith("2026-11-11T23:00:00")
    assert b["neustarts"] == 1
    assert b["wache"] == {"WÜRDE SPERREN": 1, "SPERRE GEHOLT": 1}
    assert len(b["nachtwache"]) == 27
    assert b["chats"] == [{"titel": "Bau", "zustand": "fertig", "aktualisiert": "2026-11-12T05:00:00.000Z"}]
    assert isinstance(b["commits"], list)        # kein Git im Temp-Ordner: leere Liste
    assert "fehler" in b["log"]                    # kein Ash.log: nur dieser Teil meldet fehler


def test_ohne_vorlaeufig():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    f = am.sammeln(JETZT)["fragen"]
    r = am.uebernehmen([{"id": f[2]["id"], "wahl": "bestaetigt", "text": ""}], JETZT)
    assert r[0]["antwort"] == "bestätigt"      # kein vorläufiger Weg: nur „bestätigt“


def test_main():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    env = dict(os.environ, ASH_MORGEN_REPO=str(TMP), ASH_MORGEN_STAND=str(am.STAND), ASH_MORGEN_ARCHIV=str(am.ARCHIV),
               ASH_MORGEN_NACHTLOG=str(am.NACHTLOG), ASH_MORGEN_AUTOSAVES=str(am.AUTOSAVES), ASH_MORGEN_CHATS=str(am.CHATS),
               ASH_WACHE_LOGDIR=str(w.LOGDIR), ASH_WACHE_PROTOKOLL=str(w.PROTOKOLL))
    r = subprocess.run([sys.executable, "-I", str(Path(am.__file__)), "--sammeln"], capture_output=True, env=env, timeout=60)
    daten = json.loads(r.stdout.decode("utf-8"))
    assert r.returncode == 0 and len(daten["fragen"]) == 3
    antworten = TMP / "antworten.json"
    antworten.write_text(json.dumps([{"id": daten["fragen"][2]["id"], "wahl": "bestaetigt", "text": ""}]), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(Path(am.__file__)), "--uebernehmen", str(antworten)], capture_output=True, env=env, timeout=60)
    assert r.returncode == 0 and json.loads(r.stdout.decode("utf-8"))[0]["gefunden"] is True


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"OK, {len(tests)} Testgruppen")
