"""Fuehrt ein Skript nur auf dem Editor-Knoten aus (Standalone ohne ToolsetRegistry wird uebersprungen, wenn beide laufen). Aufruf: ed65_ue.py <skript.py>"""
import sys, time
sys.path.insert(0, r"G:\Unreal Engine\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex
s = rex.RemoteExecution(); s.start(); time.sleep(2.5)
rc = 1
for n in list(s.remote_nodes):
    s.open_command_connection(n["node_id"])
    try:
        r = s.run_command(sys.argv[1], exec_mode=rex.MODE_EXEC_FILE)
    finally:
        s.close_command_connection()
    txt = "".join(e.get("output", "") for e in r.get("output", []))
    if "ED65_NICHT_EDITOR" in str(r) or "ED65_NICHT_EDITOR" in txt:
        continue
    print(txt, end="")
    if not r.get("success"):
        print("FEHLER:", str(r.get("result"))[:1500], file=sys.stderr)
    rc = 0 if r.get("success") else 1
s.stop(); sys.exit(rc)
