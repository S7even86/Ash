import unreal, json
for p in json.load(open("H:/ASH/Saved/qa/hm/ed42_save.json")):
    print("ED42 save",p,unreal.EditorAssetLibrary.save_asset(p,only_if_is_dirty=False))
