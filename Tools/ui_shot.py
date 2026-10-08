"""Bild eines Interface-Bildschirms für S7even (Interface Paket 13, ab Task 2).
Aufruf (Git Bash, Editor offen, kein Play):
  "<Engine-Python>" Tools/ui_shot.py <name> [--open <Fenster>] [--res BxH] [--py "<Python>"] [--wait s]
  z. B. Tools/ui_shot.py hud-leer   ·   Tools/ui_shot.py inventar-probe --open Inventar
  --py: Python im Editor nach dem Start (Namen w = PIE-Welt, pc, pawn, hud = WBP_AshHUD), danach --wait Sekunden (Standard 2,5);
        mehrfach möglich (nacheinander),
        z. B. --py "hud.call_method('AshPreviewDensity', (1,))" für das HUD in der Dichte „Schlank“ (Interface Task 3)
Ablauf: Play mit 1 Spieler in einem eigenen Fenster der Größe --res (Standard 1920x1080; MCP EditorAppToolset.StartPIE mit
PlayMode_InEditorFloating – aus Python lässt sich der Fenster-Modus nicht wählen), Lumen aus (Grafikspeicher, Regel 07.10.),
optional WBP_AshHUD.AshOpenWindow(<Fenster>) (Name wie in E_AshWindow, öffnet wie die Taste), dann „shot showui“ (HighResShot
nimmt das UMG nicht mit), Play beenden, Einstellungen zurück, Bild nach docs/tests/bilder/interface/<name>.png.
Ausgabe: ASH-UISHOT PASSED <Pfad> <B>x<H> bzw. ASH-UISHOT FAILED: <Grund>."""
import argparse
import json
import os
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

TAG = "ASH-UISHOT"
LOCK = "G:/Game/Ash/Saved/ash_pie.lock"  # Play-Schloss: nur eine Play-Sitzung zugleich (mehrere Chats/Agenten am selben Editor, 08.10.)


def take_lock(name):
    """Wartet (bis 15 min), solange ein anderes Skript Play hält; ein Schloss älter als 15 min gilt als verwaist."""
    for _ in range(180):
        if os.path.isfile(LOCK) and time.time() - os.path.getmtime(LOCK) < 900:
            time.sleep(5)
        else:
            break
    with open(LOCK, "w", encoding="utf-8") as f:
        f.write(f"ui_shot {name} {os.getpid()} {time.strftime('%H:%M:%S')}\n")


def free_lock():
    try:
        os.remove(LOCK)
    except OSError:
        pass
MCP = "http://127.0.0.1:8000/mcp"
SHOTS = "G:/Game/Ash/Saved/Screenshots/WindowsEditor"
OUT = "G:/Game/docs/tests/bilder/interface"


def editor(code):
    """Python im laufenden Editor (Tools/ue_remote.py); gibt die Ausgabe zurück. Direkt nach dem Beenden von Play nimmt der Editor
    kurz keine Verbindung an („Remote party failed …“, 07.10.) – dann bis zu viermal neu versuchen."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
    try:
        for attempt in range(5):
            r = subprocess.run([sys.executable, "G:/Game/Tools/ue_remote.py", f.name, "--project", "Ash", "--timeout", "60"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0 or "Remote party failed" not in r.stderr:
                break
            time.sleep(5)
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        raise RuntimeError((r.stdout + r.stderr).strip()[-600:])
    return r.stdout


class Mcp:
    def __init__(self):
        self.session, self.id = None, 10
        self.rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "ash-uishot", "version": "1"}}})
        self.rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, answer=False)

    def rpc(self, body, answer=True):
        headers = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
        if self.session:
            headers["mcp-session-id"] = self.session
        req = urllib.request.Request(MCP, data=json.dumps(body).encode(), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=120) as resp:
            self.session = self.session or resp.headers.get("mcp-session-id")
            text = resp.read().decode("utf-8", "replace")
        if not answer:
            return None
        data = next((l[6:] for l in text.splitlines() if l.startswith("data: ")), text)
        return json.loads(data)

    def call(self, toolset, tool, args):
        self.id += 1
        res = self.rpc({"jsonrpc": "2.0", "id": self.id, "method": "tools/call",
                        "params": {"name": "call_tool", "arguments": {"toolset_name": toolset, "tool_name": tool, "arguments": args}}})
        if res.get("error") or res.get("result", {}).get("isError"):
            raise RuntimeError(f"{tool}: {json.dumps(res)[:400]}")
        return res


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--open", default="")
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--py", action="append", default=[])
    ap.add_argument("--wait", type=float, default=2.5)
    a = ap.parse_args()
    w, h = (int(v) for v in a.res.lower().split("x"))
    shot = f"ash_{a.name}"
    target = f"{SHOTS}/{shot}.png"
    if os.path.exists(target):
        os.remove(target)
    # 1) Einstellungen merken und für das Bild setzen (1 Spieler, eigenes Fenster in Bildgröße, Lumen aus)
    before = json.loads(editor(f"""import json, unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
old = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "NewWindowWidth", "NewWindowHeight", "NewWindowPosition"])))
old["cvars"] = {{n: unreal.SystemLibrary.get_console_variable_string_value(n) for n in ("r.Lumen.DiffuseIndirect.Allow", "r.Lumen.Reflections.Allow")}}
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({{"PlayNumberOfClients": 1, "NewWindowWidth": {w}, "NewWindowHeight": {h}, "NewWindowPosition": {{"x": 60, "y": 60}}}})))
for n in old["cvars"]:
    unreal.SystemLibrary.execute_console_command(None, n + " 0")
print(json.dumps(old))
""").strip().splitlines()[-1])
    restore = f"""import json, unreal
old = json.loads(r'''{json.dumps(before)}''')
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
cvars = old.pop("cvars")
cfg.call_method("SetSectionProperties", ("Editor", "LevelEditor", "PlayIn", json.dumps(old)))
for n, v in cvars.items():
    unreal.SystemLibrary.execute_console_command(None, n + " " + v)
"""
    mcp = None
    try:
        # 2) Play im eigenen Fenster; StartPIE kehrt nach BeginPlay + Aufwärmzeit zurück
        mcp = Mcp()
        mcp.call("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 8}})
        world = "unreal.EditorLevelLibrary.get_pie_worlds(False)[0]"
        if a.open:
            editor(f"""import unreal
w = {world}
unreal.GameplayStatics.get_player_controller(w, 0).get_hud().get_editor_property("HUD").call_method("AshOpenWindow", ("{a.open}",))
""")
            time.sleep(2.5)
        for code in a.py:   # mehrere --py nacheinander, jeweils --wait Sekunden danach
            editor(f"""import unreal
w = {world}
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
hud = pc.get_hud().get_editor_property("HUD")
""" + code + "\n")
            time.sleep(a.wait)
        # 3) Bild mit UMG
        editor(f"""import unreal
unreal.SystemLibrary.execute_console_command({world}, "shot showui filename={shot} -nosuffix")
""")
        for _ in range(40):
            if os.path.exists(target) and os.path.getsize(target) > 0:
                break
            time.sleep(0.5)
        time.sleep(1.0)
    finally:
        # Einstellungen und Lumen auf jedem Weg zurück (auch wenn der MCP-Server nicht antwortet oder StartPIE scheitert)
        try:
            if mcp is not None:
                mcp.call("EditorToolset.EditorAppToolset", "StopPIE", {})
        except Exception as e:
            print(f"{TAG} StopPIE: {e}")
        time.sleep(3)
        editor(restore)
    if not os.path.exists(target):
        print(f"{TAG} FAILED: kein Bild {target}")
        return 1
    os.makedirs(OUT, exist_ok=True)
    dest = f"{OUT}/{a.name}.png"
    # „shot showui“ nimmt das ganze PIE-Fenster samt Rahmen und Titelleiste (z. B. 1926x1120 bei 1920x1080 Ansicht):
    # auf die Ansicht zuschneiden (Rahmen links/rechts/unten gleich breit, Rest oben = Titelleiste)
    iw, ih = png_size(target)
    border = (iw - w) // 2
    left, top = border, ih - h - border
    if left < 0 or top < 0:
        print(f"{TAG} FAILED: Bild {iw}x{ih} kleiner als {w}x{h}")
        return 1
    crop = (f"Add-Type -AssemblyName System.Drawing; $i=[System.Drawing.Image]::FromFile('{target}'); "
            f"$b=$i.Clone((New-Object System.Drawing.Rectangle({left},{top},{w},{h})), $i.PixelFormat); "
            f"$b.Save('{dest}', [System.Drawing.Imaging.ImageFormat]::Png); $i.Dispose(); $b.Dispose()")
    subprocess.run(["powershell", "-NoProfile", "-Command", crop], check=True)
    os.remove(target)
    print(f"{TAG} zugeschnitten: Fenster {iw}x{ih}, Ansicht ab ({left},{top})")
    size = png_size(dest)
    if size != (w, h):
        print(f"{TAG} FAILED: {dest} ist {size[0]}x{size[1]}, erwartet {w}x{h}")
        return 1
    print(f"{TAG} PASSED {dest} {size[0]}x{size[1]}")
    return 0


if __name__ == "__main__":
    take_lock(sys.argv[1] if len(sys.argv) > 1 else "?")
    try:
        sys.exit(main())
    except Exception as e:   # jede Ausnahme endet mit einer Urteilszeile
        print(f"{TAG} FAILED: {e}")
        sys.exit(1)
    finally:
        free_lock()
