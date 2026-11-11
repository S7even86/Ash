# Paket 2 Schritt 5 (Nacharbeit): Kampf-Kombos in den umgerechneten _MH-Animationen auf DT_AshAnimations_Player umstellen.
# BP_NotifyState_ContinueAttack verweist per InteractionHandle auf die nächste Kombo-Zeile in DT_Animations_Player
# (Jess-Animationen, falsches Skelett). NextMontage/NextAnim sollten schon auf _MH zeigen – wird geprüft.
import unreal

OUT = "/Game/Ash/Characters/Animations/Retargeted"
OLD_DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Animations_Player"
NEW_DT = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
reg = unreal.AssetRegistryHelpers.get_asset_registry()
changed, not_mh, touched = 0, [], []
for ad in reg.get_assets_by_path(OUT, recursive=True):
    if str(ad.asset_class_path.asset_name) not in ("AnimSequence", "AnimMontage"):
        continue
    anim = unreal.load_asset(str(ad.package_name))
    dirty = False
    for ev in unreal.AnimationLibrary.get_animation_notify_events(anim):
        obj = ev.get_editor_property("notify_state_class") or ev.get_editor_property("notify")
        if not obj or not obj.get_class().get_name().startswith(("BP_NotifyState_ContinueAttack", "BP_NotifyState_ContinueShooting")):
            continue
        for ref_prop in ("NextMontage", "NextAnim"):
            ref = obj.get_editor_property(ref_prop)
            text = ref.export_text() if hasattr(ref, "export_text") else (ref.get_path_name() if ref else "")
            if "/Game/EasySurvivalRPG/Characters/Jess/Animations" in text:
                not_mh.append(f"{ad.asset_name}.{ref_prop}={text[:120]}")
        try:
            h = obj.get_editor_property("InteractionHandle")
        except Exception:
            continue
        dt = h.get_editor_property("data_table")
        if dt and dt.get_path_name().startswith(OLD_DT):
            obj.set_editor_property("InteractionHandle", unreal.DataTableRowHandle(
                data_table=NEW_DT, row_name=h.get_editor_property("row_name")))
            changed += 1
            dirty = True
    if dirty:
        anim.modify()
        unreal.EditorAssetLibrary.save_loaded_asset(anim, only_if_is_dirty=False)
        touched.append(str(ad.asset_name))
print("ASH-FIXREF Kombo-Verweise umgestellt:", changed, "in", len(touched), "Animationen")
print("ASH-FIXREF Verweise noch nicht auf _MH:", len(not_mh), not_mh[:8])
