"""Mehrere ganze Packs in einem Commandlet-Lauf einsortieren (je Pack lager_sort_pack.py, unverändert).
Aufruf headless: UnrealEditor-Cmd AshLager.uproject -run=pythonscript -script="G:/Game/Tools/lager_sort_many.py Pack1 Pack2 ..." -unattended -nullrhi"""
import runpy
import sys

import unreal

packs = sys.argv[1:]
for pack in packs:
    sys.argv = ["lager_sort_pack.py", pack]
    try:
        runpy.run_path("G:/Game/Tools/lager_sort_pack.py", run_name="__main__")
        unreal.log_warning(f"ASH-LAGERMANY OK {pack}")
    except Exception as e:
        unreal.log_warning(f"ASH-LAGERMANY FEHLER {pack}: {e}")
