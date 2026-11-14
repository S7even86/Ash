import unreal
w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
a = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if x.get_class().get_name() == "Ultra_Dynamic_Sky_C"][0]
print([n for n in dir(a) if "time" in n.lower()][:40])
print(a.get_editor_property("Time of Day"), a.get_editor_property("Animate Time of Day"))
