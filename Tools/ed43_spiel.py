# ed43: ed41_spiel.py mit zusaetzlichem Schritt {"op": "zuletzt"}: AshZuletzt des Server-Spielstands der laufenden Karte ausgeben (Aufgabe 6).
src = open("G:/Game/Tools/ed41_spiel.py", encoding="utf-8").read()
neu = '''    if op == "zuletzt":
        gm = unreal.GameplayStatics.get_game_mode(w)
        try:
            sv = None
            for n in ("BPI_ServerSaveSystem_GetServerSave", "BPIServerSaveSystemGetServerSave", "GetServerSave"):
                try:
                    sv = gm.call_method(n)
                    sv = sv[0] if isinstance(sv, tuple) else sv
                    break
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} zuletzt {n}: {str(e)[:80]}")
            print(f"{TAG} zuletzt t={st['t']:.1f} gm={gm.get_class().get_name()} AshZuletzt={sv.get_editor_property('AshZuletzt')} Spielzeit={sv.get_editor_property('AshSpielzeit')}")
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} zuletzt FEHLER gm={gm.get_class().get_name() if gm else None} {str(e)[:200]}")
        return True
'''
ziel = '    if op == "kget":'
assert ziel in src
exec(compile(src.replace(ziel, neu + ziel, 1), "ed41_spiel.py", "exec"))
