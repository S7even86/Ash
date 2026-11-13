import unreal
da = unreal.load_asset("/Game/Ash/Core/DataAssets/SubtitledDialogues/DA_SubtitledDialogue_Male_AnimalKIll")
print("ED51P props", [n for n in ("DialogueSequences", "Dialogue Sequences") if True])
try:
    ds = da.get_editor_property("DialogueSequences")
    print("ED51P type", type(ds), len(ds) if hasattr(ds, "__len__") else "")
    e = ds[0] if isinstance(ds, (list, tuple)) or hasattr(ds, "__getitem__") else list(ds.values())[0]
    print("ED51P elem", type(e), [n for n in dir(e) if not n.startswith("_")][:30])
    print("ED51P", e)
except Exception as ex:
    print("ED51P Fehler", str(ex)[:300])
