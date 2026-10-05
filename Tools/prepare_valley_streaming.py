"""Brushify-Tal fürs World-Partition-Streaming vorbereiten (05.10., S7even: "Streaming ja, aber die Fernmodelle (HLOD) erst,
wenn die Ressourcen feststehen").
Ohne Fernmodelle verschwindet alles, was außerhalb des Laderadius liegt. Deshalb immer geladen (nicht räumlich geladen):
  - die 4 Landschaftsteile (LandscapeStreamingProxy) – sonst fehlt das Gelände in der Ferne
  - Fluss und Seen (WaterBody*) – sonst endet das Wasser am Laderadius
  - die Hintergrundberge (S_FantasyMountain_*, liegen bis 70 km entfernt am Horizont)
Schon immer geladen: Himmel, Nebel, Wasser-Schwimmbereiche, Lager-Verwalter, Kartenvolumen/-bild, Startpunkte.
Alles andere (Felsen, Klippen, Häuser, Lagerteile, Wege) streamt mit dem Laderadius.
Speichert nur die geänderten Actors (offene Änderungen von S7even bleiben unangetastet).
Den Schalter "Enable Streaming" und den Laderadius gibt es nur in den World Settings (kein Python-Zugriff).
Aufruf: ue_remote.py "G:/Game/Tools/prepare_valley_streaming.py" --project Ash   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-STREAMPREP"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
# Hintergrundberge liegen außerhalb des Ladebereichs -> erst laden
wpl = unreal.WorldPartitionBlueprintLibrary
far = [d.get_editor_property("guid") for d in wpl.get_actor_descs() if str(d.get_editor_property("label")).startswith("S_FantasyMountain")]
if far:
    wpl.load_actors(far)


def always(a):
    if isinstance(a, (unreal.LandscapeStreamingProxy, unreal.WaterBody)):
        return True
    return isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith("S_FantasyMountain")


changed = []
for a in eas.get_all_level_actors():
    if always(a) and a.get_editor_property("is_spatially_loaded"):
        a.modify()
        a.set_editor_property("is_spatially_loaded", False)
        changed.append(a)
names = sorted({a.get_class().get_name() for a in changed})
ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in changed], False) if changed else "nichts zu tun"
print(f"{TAG} {len(changed)} Actors jetzt immer geladen ({names}), gespeichert {ok}")
