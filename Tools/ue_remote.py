"""Führt eine Python-Datei im laufenden Unreal Editor aus (Python Remote Execution).
Aufruf: <Engine-Python> ue_remote.py <skript.py> [--project Ash]
Exit-Code 0 bei Erfolg, 1 bei Fehler; die Ausgabe des Skripts wird durchgereicht."""
import sys, time, argparse
sys.path.insert(0, r"G:\Unreal Engine\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--project", default="Ash", help="Projektname des Ziel-Editors")
    ap.add_argument("--timeout", type=float, default=8.0)
    args = ap.parse_args()

    session = rex.RemoteExecution()
    session.start()
    deadline = time.time() + args.timeout
    node = None
    while time.time() < deadline and node is None:
        for n in session.remote_nodes:
            if n.get("project_name") == args.project:
                node = n
        time.sleep(0.2)
    if node is None:
        print(f"Ash: kein laufender Editor mit Projekt '{args.project}' gefunden", file=sys.stderr)
        session.stop()
        return 1
    session.open_command_connection(node["node_id"])
    try:
        result = session.run_command(args.script, exec_mode=rex.MODE_EXEC_FILE)
    finally:
        session.close_command_connection()
        session.stop()
    for entry in result.get("output", []):
        stream = sys.stderr if entry.get("type") in ("Error", "Warning") else sys.stdout
        print(entry.get("output", ""), file=stream, end="")
    if not result.get("success"):
        print(f"Ash: Skript fehlgeschlagen: {result.get('result')}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
