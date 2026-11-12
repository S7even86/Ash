import unreal, os
for f in os.listdir("H:/ASH/Saved/SaveGames"):
    if f.endswith(".sav"):
        slot=f[:-4]
        try:
            sg=unreal.GameplayStatics.load_game_from_slot(slot,0)
            if sg and "Custom" in sg.get_class().get_name():
                print("ED18 slot",slot,sg.get_class().get_name(),[str(x) for x in sg.get_editor_property("AshFigurCode")])
        except Exception as e: print("ED18 err",slot,str(e)[:80])
