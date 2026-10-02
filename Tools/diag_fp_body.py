# Fehlersuche "in der Ich-Sicht ist beim Blick nach unten kein Körper zu sehen" (02.10.2026): Play auf L_AshTests,
# Ich-Sicht an, Blick nach unten; liest für jedes Figur-Bauteil Sichtbarkeit, OwnerNoSee, HiddenInGame, Tags.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "done": False}


def host():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    pc = unreal.GameplayStatics.get_player_controller(ws[0], 0)
    return pc, pc.get_controlled_pawn()


def tick(dt):
    st["t"] += dt
    try:
        if 12.0 < st["t"] and "fp" not in st:
            pc, pawn = host()
            comps = {c.get_name(): c for c in pawn.get_components_by_class(unreal.ActorComponent)}
            comps["AshCameraMode"].call_method("SetFirstPerson", (True, False))
            pc.set_control_rotation(unreal.Rotator(roll=0, pitch=-60, yaw=0))
            st["fp"] = True
        if 15.0 < st["t"] and not st["done"]:
            st["done"] = True
            pc, pawn = host()
            cam = pc.player_camera_manager.get_camera_location()
            print("ASH-DIAGFP Kamera", cam, "Figur", pawn.get_actor_location())
            for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
                if isinstance(c, unreal.SkeletalMeshComponent) or isinstance(c, unreal.StaticMeshComponent):
                    m = c.skeletal_mesh_asset.get_name() if isinstance(c, unreal.SkeletalMeshComponent) and c.skeletal_mesh_asset else (c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else None)
                    print(f"ASH-DIAGFP {c.get_name()} | {m} | sichtbar {c.is_visible()} | OwnerNoSee {c.get_editor_property('owner_no_see')} | OnlyOwnerSee {c.get_editor_property('only_owner_see')} | HiddenInGame {c.get_editor_property('hidden_in_game')} | Tags {[str(t) for t in c.component_tags]}")
            les.editor_request_end_play()
        if st["done"] and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DIAGFP fertig")
    except Exception as e:
        print("ASH-DIAGFP Fehler", e)
        st["done"] = True
        les.editor_request_end_play()


les.load_level("/Game/Ash/Dev/Maps/L_AshTests") if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshTests") else None
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAGFP gestartet")
