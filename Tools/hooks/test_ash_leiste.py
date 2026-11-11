"""Selbsttest der Ash-Leiste. Aufruf: <Engine-Python> -I Tools/hooks/test_ash_leiste.py
Arbeitet nur in einem Temp-Ordner."""
import json, os, struct, subprocess, sys, tempfile, zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ash_leiste as al
import ash_wache as w

TMP = Path(tempfile.mkdtemp())
w.LOGDIR = TMP / "Logs"
w.LOGDIR.mkdir()
w.PROTOKOLL = TMP / "ash_wache.log"
al.STAND = TMP / "STAND.md"
al.BILDER = TMP / "Screenshots"
al.ABLAGE = TMP / "ash_leiste"
LOG = w.LOGDIR / "Ash.log"
KOPF = "Log file open, 11/11/26 13:02:01\n"


def png(pfad, breite, hoehe):
    roh = b"".join(b"\x00" + b"\x80\x40\x20" * breite for _ in range(hoehe))

    def chunk(typ, daten):
        return struct.pack(">I", len(daten)) + typ + daten + struct.pack(">I", zlib.crc32(typ + daten) & 0xFFFFFFFF)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(roh)) + chunk(b"IEND", b""))


def test_log():
    LOG.write_text(KOPF
                   + "[2026.11.11-12.02.15:066][  0]LogX: Error: Read 12 bytes at 0x00ff\n"
                   + "[2026.11.11-12.05.00:000][  4]LogX: Error: Read 7 bytes at 0x0a0b\n"
                   + "[2026.11.11-12.03.00:000][  1]LogAudio: Warning: Sample rate 48000\n"
                   + "LogCoreRedirects: Warning: ReadRedirectsFromIni deprecated\n"
                   + "[2026.11.11-12.04.00:000][  2]LogTemp: Display: nur Info\n", encoding="utf-8")
    t = al.log_teil()
    assert t["summe_fehler"] == 2 and t["summe_warnungen"] == 2
    assert len(t["nur_fehler"]) == 1
    g = t["nur_fehler"][0]
    assert g == {"art": "Fehler", "kategorie": "LogX", "text": "Read 12 bytes at 0x00ff", "anzahl": 2,
                 "erst": "2026-11-11T12:02:15+00:00", "zuletzt": "2026-11-11T12:05:00+00:00"}
    assert [x["kategorie"] for x in t["alle"]] == ["LogX", "LogAudio", "LogCoreRedirects"]  # ohne Zeit zuletzt
    # nur neue Zeilen lesen: Anfang bleibt gleich, eine alte Zeile wird verfälscht, eine neue kommt dazu
    text = LOG.read_text(encoding="utf-8").replace("LogAudio: Warning", "LogAudio: Warnixx")
    LOG.write_text(text + "[2026.11.11-12.06.00:000][  5]LogX: Error: Read 99 bytes at 0x1\n"
                   + "[2026.11.11-12.07.00:000][  6]LogX: Error: halbe Zei", encoding="utf-8")
    t = al.log_teil()
    assert t["nur_fehler"][0]["anzahl"] == 3 and t["summe_warnungen"] == 2   # alte Gruppen aus dem Zwischenstand
    assert t["nur_fehler"][0]["zuletzt"] == "2026-11-11T12:06:00+00:00"       # halbe Zeile noch nicht gezählt
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("le\n")
    assert len(al.log_teil()["nur_fehler"]) == 2                              # jetzt ist sie ganz
    # neue Logdatei (Editor neu gestartet): andere erste Zeile -> Neubeginn
    LOG.write_text("Log file open, 11/11/26 15:00:00\n[2026.11.11-14.00.00:000][  0]LogY: Error: neu\n", encoding="utf-8")
    t = al.log_teil()
    assert t["summe_fehler"] == 1 and t["nur_fehler"][0]["kategorie"] == "LogY"
    # kein Log
    LOG.unlink()
    assert "fehler" in al.log_teil()


def test_wache():
    w.PROTOKOLL.unlink(missing_ok=True)
    assert al.wache_teil() == {"eintraege": []}
    zeilen = [f"2026-11-11 12:{i:02d}:00Z\tchat{i:04d}\tWÜRDE SPERREN\tGrund {i}\t'git stash'" for i in range(25)]
    w.PROTOKOLL.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    e = al.wache_teil()["eintraege"]
    assert len(e) == 20 and e[0]["chat"] == "chat0024" and e[-1]["chat"] == "chat0005"
    assert e[0] == {"zeit": "2026-11-11T12:24:00+00:00", "chat": "chat0024", "was": "WÜRDE SPERREN",
                    "grund": "Grund 24", "befehl": "'git stash'"}


def test_offen():
    al.STAND.unlink(missing_ok=True)
    assert "fehler" in al.offen_teil()
    al.STAND.write_text("# Stand\n## Läuft gerade\n- **Nicht gemeint:** x\n## Wartet auf S7even\n"
                        "- **Ash-Wache Live-Test (11.11.):** neuen Chat öffnen\n- ohne Fettdruck " + "y" * 100 + "\n"
                        "## Fragen für morgens\n\n## Fertig\n- **Alt:** z\n", encoding="utf-8")
    assert al.offen_teil() == {"abschnitte": [
        {"name": "Wartet auf S7even", "punkte": ["Ash-Wache Live-Test (11.11.)", "ohne Fettdruck " + "y" * 65]},
        {"name": "Fragen für morgens", "punkte": []}]}


def test_bilder():
    assert "fehler" in al.bilder_teil()
    png(al.BILDER / "WindowsEditor" / "alt.png", 640, 360)
    os.utime(al.BILDER / "WindowsEditor" / "alt.png", (1_700_000_000, 1_700_000_000))
    png(al.BILDER / "neu.png", 640, 360)
    (al.BILDER / "kaputt.png").write_bytes(b"kein png")
    liste = al.bilder_teil()["liste"]
    assert [b["name"] for b in liste] == ["kaputt.png", "neu.png", "alt.png"]
    assert liste[0]["vorschau"] is None
    v = liste[1]["vorschau"]
    assert v["breite"] == 320 and v["hoehe"] == 180 and v["jpeg"].startswith("/9j/")
    jpgs = sorted(al.ABLAGE.glob("neu_*.jpg"))
    stempel = jpgs[0].stat().st_mtime
    al.bilder_teil()
    assert sorted(al.ABLAGE.glob("neu_*.jpg")) == jpgs and jpgs[0].stat().st_mtime == stempel   # nur einmal erzeugt


def test_main():
    LOG.write_text(KOPF + "[2026.11.11-12.02.15:066][  0]LogX: Error: a\n", encoding="utf-8")
    env = dict(os.environ, ASH_WACHE_LOGDIR=str(w.LOGDIR), ASH_WACHE_PROTOKOLL=str(w.PROTOKOLL),
               ASH_LEISTE_STAND=str(al.STAND), ASH_LEISTE_BILDER=str(al.BILDER), ASH_LEISTE_ABLAGE=str(al.ABLAGE))
    r = subprocess.run([sys.executable, "-I", str(Path(al.__file__))], capture_output=True, env=env, timeout=120)
    daten = json.loads(r.stdout.decode("utf-8"))
    assert r.returncode == 0 and set(daten) == {"log", "wache", "offen", "bilder"}
    assert daten["log"]["summe_fehler"] == 1


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"OK, {len(tests)} Testgruppen")
