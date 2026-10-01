"""Meldet, welcher Editor antwortet und ob Parameter ankommen. Aufruf: ue_remote.py "lager_probe.py a b" --project <Name>"""
import sys
import unreal
print("ASH-LAGER project=", unreal.Paths.get_project_file_path())
print("ASH-LAGER argv=", sys.argv[1:])
if len(sys.argv) < 2:
    print("ASH-LAGER FAILED: keine Parameter angekommen")
    raise RuntimeError("keine Parameter")
