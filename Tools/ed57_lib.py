"""ed57: Hilfen für den UI-Bildsatz (Bildschirmfotos aller Fenster in sechs Größen + Rand-/Textprüfung).
Nur lesen und fotografieren. Läuft außerhalb des Editors (System-Python), spricht den Editor über ue_remote.py und den MCP-Server an.
Bild: Tools/pie_fenster_bild.ps1 (PrintWindow), Fenstergröße: Tools/pie_fenster_groesse.ps1 (Titel „NetMode“)."""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
Q = "H:/ASH/Saved/qa/ui57"
SG = "H:/ASH/Saved/SaveGames"
LOCK = "H:/ASH/Saved/ash_pie.lock"
MCP = "http://127.0.0.1:8000/mcp"
GROESSEN = ["1024x768", "1280x1024", "1280x720", "1920x1080", "2560x1080", "3440x1440"]
TOOLS = "G:/Game/Tools"


def editor(code, timeout=120):
    """Python im Editor ausführen, Ausgabe zurück. Direkt nach Play-Ende nimmt der Editor kurz nichts an: bis 5 Versuche."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
    try:
        r = None
        for _ in range(5):
            r = subprocess.run([sys.executable, f"{TOOLS}/ue_remote.py", f.name, "--project", "Ash", "--timeout", str(timeout)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0 or "Remote party failed" not in r.stderr:
                break
            time.sleep(5)
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        raise RuntimeError((r.stdout + r.stderr).strip()[-900:])
    return r.stdout


def ed(modcode, timeout=120):
    """Kurzform: Code mit geladenem Hilfsmodul ed57_ed (Namen w, pc, hud, E = Modul)."""
    pre = ("import sys, importlib\nsys.path.insert(0, 'G:/Game/Tools')\nimport ed57_ed as E\nimportlib.reload(E)\n"
           "import unreal\nw = E.welt()\n")
    return editor(pre + modcode, timeout)


class Mcp:
    def __init__(self):
        self.session, self.id = None, 10
        self.rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "ash-ed57", "version": "1"}}})
        self.rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, answer=False)

    def rpc(self, body, answer=True):
        h = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
        if self.session:
            h["mcp-session-id"] = self.session
        req = urllib.request.Request(MCP, data=json.dumps(body).encode(), headers=h, method="POST")
        with urllib.request.urlopen(req, timeout=180) as resp:
            self.session = self.session or resp.headers.get("mcp-session-id")
            text = resp.read().decode("utf-8", "replace")
        if answer:
            return json.loads(next((l[6:] for l in text.splitlines() if l.startswith("data: ")), text))

    def call(self, toolset, tool, args):
        self.id += 1
        res = self.rpc({"jsonrpc": "2.0", "id": self.id, "method": "tools/call",
                        "params": {"name": "call_tool", "arguments": {"toolset_name": toolset, "tool_name": tool, "arguments": args}}})
        if res.get("error") or res.get("result", {}).get("isError"):
            raise RuntimeError(f"{tool}: {json.dumps(res)[:400]}")
        return res

    def key(self, k, warte=1.2):
        self.call("SlateInspectorToolset.SlateInspectorToolset", "PressKey", {"key": k})
        time.sleep(warte)


def ps(script, *args, timeout=60):
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", f"{TOOLS}/{script}", *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return (r.stdout + r.stderr).strip()


def size(v):
    b, h = v.split("x")
    out = ps("pie_fenster_groesse.ps1", b, h, "NetMode")
    time.sleep(2.0)
    return out


def shot(name):
    ziel = f"{Q}/{name}.png"
    if os.path.exists(ziel):
        os.remove(ziel)
    out = ps("pie_fenster_bild.ps1", ziel, "NetMode")
    return out


def take_lock(name):
    for _ in range(180):
        if os.path.isfile(LOCK) and time.time() - os.path.getmtime(LOCK) < 900:
            time.sleep(5)
        else:
            break
    with open(LOCK, "w", encoding="utf-8") as f:
        f.write(f"ed57 {name} {os.getpid()} {time.strftime('%H:%M:%S')}\n")


def free_lock():
    try:
        os.remove(LOCK)
    except OSError:
        pass


SETUP = """import json, unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
old = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "NewWindowWidth", "NewWindowHeight", "NewWindowPosition"])))
old["cvars"] = {n: unreal.SystemLibrary.get_console_variable_string_value(n) for n in ("r.Lumen.DiffuseIndirect.Allow", "r.Lumen.Reflections.Allow")}
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "NewWindowWidth": %d, "NewWindowHeight": %d, "NewWindowPosition": {"x": 40, "y": 40}})))
for n in old["cvars"]:
    unreal.SystemLibrary.execute_console_command(None, n + " 0")
print("OLD" + json.dumps(old))
"""

RESTORE = """import json, unreal
old = json.loads(r'''%s''')
cvars = old.pop("cvars")
unreal.get_default_object(unreal.ConfigSettingsToolset).call_method("SetSectionProperties", ("Editor", "LevelEditor", "PlayIn", json.dumps(old)))
for n, v in cvars.items():
    unreal.SystemLibrary.execute_console_command(None, n + " " + v)
"""


def play_start(b=1280, h=720, warm=6):
    """Einstellungen merken/setzen, Play im eigenen Fenster starten. Gibt (mcp, alt) zurück."""
    out = editor(SETUP % (b, h))
    alt = next(l for l in out.splitlines() if l.startswith("OLD"))[3:]
    m = Mcp()
    m.call("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": warm}})
    return m, alt


def play_stop(m, alt):
    try:
        if m is not None:
            m.call("EditorToolset.EditorAppToolset", "StopPIE", {})
    except Exception as e:
        print("StopPIE:", e)
    time.sleep(4)
    try:
        editor(RESTORE % alt)
    except Exception as e:
        print("Restore:", e)


# ---------------------------------------------------------------- Größen und Aufnahmen
_OFF = {"dx": 6, "dy": 38}


def viewport():
    out = ed("print('VP', *[round(v) for v in E.ansicht(w)], round(E.skala(w), 4))")
    z = next(l for l in out.splitlines() if l.startswith("VP")).split()
    return int(z[1]), int(z[2]), float(z[3])


def setze_groesse(v):
    """Setzt das Play-Fenster so, dass die Ansicht (Viewport) genau BxH misst. Gibt (ist_b, ist_h, dpi) zurück."""
    b, h = (int(x) for x in v.split("x"))
    for _ in range(3):
        ps("pie_fenster_groesse.ps1", b + _OFF["dx"], h + _OFF["dy"], "NetMode")
        time.sleep(2.0)
        vb, vh, dpi = viewport()
        if (vb, vh) == (b, h):
            return vb, vh, dpi
        _OFF["dx"] += b - vb
        _OFF["dy"] += h - vh
    return vb, vh, dpi


def aufnahme(name, sizes=None, nach=None, de=False, dateiname="pruef", warte=1.5):
    """Je Größe: Fenster setzen, kurz warten, Prüfung (JSON-Datei <dateiname>.json), Bild <name>_<BxH>[_de].png in Viewport-Größe.
    nach(v): optionaler Code-String, der vor Prüfung und Bild im Editor läuft (z. B. Neuaufbau nach Größenwechsel)."""
    from PIL import Image
    erg = []
    for v in (sizes or GROESSEN):
        b, h = (int(x) for x in v.split("x"))
        vb, vh, dpi = setze_groesse(v)
        if nach:
            ed(nach)
        time.sleep(warte)
        bild = f"{name}_{v}" + ("_de" if de else "")
        code = (f"r = E.pruef(w, {bild!r}); r['groesse'] = {v!r}; r['ist'] = [{vb}, {vh}]; E.speichere(r, {Q + '/' + dateiname + '.json'!r});"
                "print('SUM', r['dpi'], r['sichtbar'], len(r['ueberstand']), len(r['text_eng']), len(r['text_klein']), len(r['ueberdeckt']))")
        out = ed(code)
        sm = next((l for l in out.splitlines() if l.startswith("SUM")), "SUM ?")
        pfad = f"{Q}/{bild}.png"
        shot_raw(bild, vb, vh)
        print(f"  {bild}: ist {vb}x{vh} {sm}", flush=True)
        erg.append((v, vb, vh, sm))
    return erg


def shot_raw(bild, b, h):
    ziel = f"{Q}/{bild}.png"
    tmp = f"{Q}/_roh_{bild}.png"
    if os.path.exists(tmp):
        os.remove(tmp)
    out = ps("pie_fenster_bild.ps1", tmp, "NetMode")
    from PIL import Image
    try:
        im = Image.open(tmp)
        cw, ch = im.size
        left = (cw - b) // 2
        top = ch - h - left
        if left < 0 or top < 0:
            print(f"  WARNUNG Bild {cw}x{ch} kleiner als {b}x{h}: {out}")
            im.save(ziel)
        else:
            im.crop((left, top, left + b, top + h)).save(ziel)
        im.close()
        os.remove(tmp)
    except Exception as e:
        print(f"  BILDFEHLER {bild}: {e} {out}")
