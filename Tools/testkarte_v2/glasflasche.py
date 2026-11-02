# Testkarte V2 (02.11., Regel „Testkarte mitziehen“): neue Glasflasche SM_AshWaterJar_002. Die Flasche selbst liegt schon in der Kiste Wasser (Beuteliste Ash_Debug_Wasser);
# daneben ein Anschauungsstück auf einem Holzsockel, Schild und Prüfpunkt. Hilfen aus neues.py. Ersetzt beim erneuten Lauf nur seine eigenen Teile
# (Ordner V2/Neu/Wasser/Glasflasche). Macht ein Nahbild Ash/Saved/Screenshots/Views/Glasflasche_Nah.png. Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/glasflasche.py   → Log ASH-NEU
import math
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Wasser/Glasflasche"
MODELL = unreal.load_asset("/Game/Ash/Items/Potions/WaterJar/SM_AshWaterJar_002")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    kisten = [a for a in eas.get_all_level_actors() if a.get_class().get_name().startswith("BP_Container") and str(a.get_editor_property("LootHandle").row_name) == "Ash_Debug_Wasser"]
    log(f"Kisten mit Ash_Debug_Wasser: {[(a.get_actor_label(), str(a.get_folder_path())) for a in kisten]}")
    if not kisten:
        log("FAILED keine Kiste mit Ash_Debug_Wasser")
    else:
        k = kisten[0].get_actor_location()
        f = R["wasser"]; d = math.radians(f.get("dreh", 0))
        dx, dy = k.x / 100 - f["x"], k.y / 100 - f["y"]
        kx, ky = dx * math.cos(d) + dy * math.sin(d), -dx * math.sin(d) + dy * math.cos(d)
        platz = None
        for ox, oy in ((2, 0), (-2, 0), (0, 2), (0, -2), (3, 2), (-3, -2), (3, -2), (-3, 2)):
            lx, ly = kx + ox, ky + oy
            ort = welt("wasser", lx, ly)
            t = unreal.SystemLibrary.line_trace_single(w, ort + unreal.Vector(0, 0, 3000), ort - unreal.Vector(0, 0, 3000),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
            boden = t.to_tuple()[9] if t else None
            nah = [a.get_actor_label() for a in eas.get_all_level_actors() if a.get_actor_label() and (a.get_actor_location() - ort).length() < 120 and "Landscape" not in a.get_class().get_name()]
            log(f"Platz {ox}/{oy}: Boden {boden.get_class().get_name() if boden else None}, in 1,2 m {nah[:4]}")
            if boden is not None and "Landscape" in boden.get_class().get_name() and not nah:
                platz = (lx, ly, t.to_tuple()[4].z)
                break
        if platz is None:
            log("FAILED kein freier Platz neben der Kiste")
        else:
            lx, ly, z = platz
            platte("wasser", lx, ly, 0.4, 0.4, 0.8, HOLZ, "V2_Sockel_Glasflasche", ORDNER, z)
            p = welt("wasser", lx, ly); p.z = z + 80
            a = eas.spawn_actor_from_class(unreal.StaticMeshActor, p, unreal.Rotator(0, 0, 0))
            a.static_mesh_component.set_static_mesh(MODELL)
            setzen(a, "V2_Modell_Glasflasche", ORDNER)
            schild("wasser", lx, ly, z + 230, "Glasflasche: Kiste, leer und voll", "V2_Schild_Glasflasche", ORDNER, 30)
            q = welt("wasser", lx, ly); q.z = z + 60
            q.x += 150
            setzen(eas.spawn_actor_from_class(unreal.TargetPoint, q, unreal.Rotator(0, 0, 0)), "V2_wasser_Glasflasche_P", ORDNER)
            ok = les.save_current_level()
            # Nahbild im Licht der Karte
            mitte = unreal.Vector(p.x, p.y, p.z + 15)
            cam = unreal.Vector(p.x + 28, p.y - 62, p.z + 26)
            v = mitte - cam
            rt = unreal.RenderingLibrary.create_render_target2d(w, 1000, 1000, unreal.TextureRenderTargetFormat.RTF_RGBA8)
            cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x))))
            c = cap.capture_component2d
            c.set_editor_property("texture_target", rt)
            c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
            c.set_editor_property("fov_angle", 40.0)
            c.capture_scene()
            unreal.RenderingLibrary.export_render_target(w, rt, "G:/Game/Ash/Saved/Screenshots/Views", "Glasflasche_Nah.png")
            eas.destroy_actor(cap)
            log(f"{'PASSED' if ok else 'FAILED'} Sockel, Modell, Schild, Prüfpunkt bei lokal {lx:.1f}/{ly:.1f}, Boden {z:.0f}; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
