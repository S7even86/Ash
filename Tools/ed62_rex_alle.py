"""Fuehrt eine Python-Datei auf ALLEN laufenden Ash-Knoten (Editor und Standalone) aus. Aufruf: ed62_rex_alle.py <skript.py>"""
import sys, time
sys.path.insert(0, r"G:\Unreal Engine\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex
s = rex.RemoteExecution(); s.start(); time.sleep(3)
for n in list(s.remote_nodes):
    s.open_command_connection(n["node_id"])
    try:
        r = s.run_command(sys.argv[1], exec_mode=rex.MODE_EXEC_FILE)
        print(n["node_id"][:6], r.get("success"), "".join(e.get("output", "") for e in r.get("output", []))[:300])
    finally:
        s.close_command_connection()
s.stop()
