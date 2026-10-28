# Kapitel 15 Farming: ersetzt in der offenen Karte die im Editor platzierten ESRPG-Beete und -Komposter durch die Ash-Klassen
# (Tools/farming_klassen.py) – gleiche Lage, Größe, Beschriftung, Weltordner, Tabellen-Handle, Built. Speichert nur die
# Karten-Pakete, die dabei schmutzig werden (fremde offene Änderungen bleiben unangetastet und ungespeichert).
# Aufruf: ue_remote.py "G:/Game/Tools/farming_beete_tauschen.py [--dry]"   (Editor offen, kein Play)
import sys

import unreal

TAG = "ASH-FARMTAUSCH"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
dry = "--dry" in sys.argv
ES = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects"
TAUSCH = {f"{ES}/Farming/BP_Building_CropPlot_{g}": f"/Game/Ash/Systems/Farming/BP_AshCropPlot_{g}" for g in ("Small", "Medium", "Large")}
TAUSCH[f"{ES}/Placeable/BP_Building_CompostBin"] = "/Game/Ash/Systems/Farming/BP_AshCompostBin"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
vorher = {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()}
neu_cls = {k: unreal.load_asset(v).generated_class() for k, v in TAUSCH.items()}
alt_cls = {k: unreal.load_asset(k).generated_class() for k in TAUSCH}
treffer = []
for a in eas.get_all_level_actors():
    for k, c in alt_cls.items():
        if a.get_class() == c:   # nur genau die ESRPG-Klasse, keine Ash-Kinder
            treffer.append((a, k))
print(f"{TAG} {len(treffer)} ESRPG-Objekte: " + ", ".join(f"{a.get_actor_label()} ({str(a.get_folder_path())})" for a, _ in treffer))
if dry or not treffer:
    raise SystemExit(0)
for a, k in treffer:
    t = a.get_actor_transform()
    b = eas.spawn_actor_from_class(neu_cls[k], t.translation, t.rotation.rotator())
    b.set_actor_scale3d(t.scale3d)
    for prop in ("BuildingObjectHandle", "Built"):
        b.set_editor_property(prop, a.get_editor_property(prop))
    label, ordner = a.get_actor_label(), a.get_folder_path()
    eas.destroy_actor(a)
    b.set_actor_label(label)
    b.set_folder_path(ordner)
    print(f"{TAG} {label} -> {b.get_class().get_name()}")
eigen = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() not in vorher]
unreal.EditorLoadingAndSavingUtils.save_packages(eigen, True)
print(f"{TAG} gespeichert: {len(eigen)} Pakete; vorher schon offen (nicht gespeichert): {sorted(vorher)}")
