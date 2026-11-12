# Bewegungs-Prüfung der Spielfigur (Hals/Kopf): startet Play auf der geladenen Karte (nichts speichern, nur Kamera/Eingabe im Play-Abbild),
# führt die Schritte aus H:/ASH/Saved/qa/hm/plan_ed19.json aus. Aufruf: Tools/hm_bewegung.sh (Sicherungen wie hm_play.sh).
# Schritte (Zeiten in Sekunden Spielzeit):
#   wait s | shot name | info | ende
#   bewegung {vor, rechts, tempo (max_walk_speed, optional), gier (Grad/s)}  Dauerbewegung bis stopp (AddMovementInput je Frame)
#   stopp                                  Bewegung beenden
#   blick {yaw, pitch, rel}                Controller-Blickrichtung setzen (rel: relativ zur Figur)
#   kam {winkel (0 vorn, 90 rechts), dist (120), dz (0), fov (30), bone ("head")}   Zusatzkamera, folgt dem Knochen je Frame
#   kamweg                                 zurück zur Spielkamera
#   fn {komp, name, args}                  Funktion an einer Komponente der Figur rufen (komp "" = Figur selbst)
#   var {komp, name}                       Eigenschaft ausgeben
#   teile                                  Bauteile der Figur auflisten
import json
import math
import os
import subprocess
import unreal

TAG = "HM-BEW"
QA = "H:/ASH/Saved/qa/hm"
PLAN = json.load(open(f"{QA}/plan_ed19.json", encoding="utf-8"))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
_dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if _dirty:
    raise RuntimeError(f"{TAG}: Karte ungespeichert {_dirty}, kein Play")
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": [], "mov": None, "kam": None, "kamact": None, "pawn_t": 0.0}


def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
    return ws[-1] if ws else None


def schuss(name):
    ziel = f"{QA}/{name}.png"
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", ziel, "NetMode"],
                     stdout=open(f"{QA}/{name}.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)
    print(f"{TAG} Bild {name} angestoßen -> {ziel}")


def komp(pawn, name):
    if name == "PC":   # Spielercontroller (dort liegt bIsFirstPerson)
        return pawn.get_controller()
    if not name:
        return pawn
    pc = pawn.get_controller()
    for c in (pc.get_components_by_class(unreal.ActorComponent) if pc else []):   # Komponenten des Controllers (z. B. BPC_PlayerInventoryComponent)
        if c.get_class().get_name().startswith(name):
            return c
    for c in pawn.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name or c.get_class().get_name().startswith(name):
            return c
    return None


def kamera_holen(w):
    if st["kamact"]:
        return st["kamact"]
    errs = []
    for fn in (
        lambda: unreal.GameplayStatics.begin_spawning_actor_from_class(w, unreal.CameraActor, unreal.Transform()),
        lambda: unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.CameraActor, unreal.Transform()),
        lambda: unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)[0],
    ):
        try:
            a = fn()
            if a:
                st["kamact"] = a
                print(f"{TAG} Kamera-Actor: {a.get_name()}")
                return a
        except Exception as e:  # noqa: BLE001
            errs.append(str(e)[:70])
    st["fehler"].append(f"keine Zusatzkamera: {errs}")
    return None


def kamera_nachfuehren(w, pawn):
    k = st["kam"]
    if not k:
        return
    ka = kamera_holen(w)
    if not ka:
        st["kam"] = None
        return
    pos = None
    for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_editor_property("skeletal_mesh_asset") is not None and c.get_bone_index(k["bone"]) >= 0:
            pos = c.get_socket_location(k["bone"])
            break
    if pos is None:
        st["fehler"].append(f"kam: Knochen {k['bone']} fehlt")
        st["kam"] = None
        return
    yaw = pawn.get_actor_rotation().yaw + k["winkel"]   # 0 = vor der Figur, schaut zurück zur Figur
    a = math.radians(yaw)
    ziel = unreal.Vector(pos.x, pos.y, pos.z + k["dz"])
    p = unreal.Vector(ziel.x + math.cos(a) * k["dist"], ziel.y + math.sin(a) * k["dist"], ziel.z)
    ka.set_actor_location_and_rotation(p, unreal.MathLibrary.find_look_at_rotation(p, ziel), False, True)
    ka.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", float(k["fov"]))
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    st["dbg"] = st.get("dbg", 0) + 1
    if st["dbg"] % 40 == 1:
        cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
        cl = cm.get_camera_location()
        pl = pawn.get_actor_location()
        print(f"{TAG} dbg ziel={pc.get_view_target().get_name()} cam=({cl.x:.0f},{cl.y:.0f},{cl.z:.0f}) pawn=({pl.x:.0f},{pl.y:.0f},{pl.z:.0f}) yaw={pawn.get_actor_rotation().yaw:.0f} camrot={cm.get_camera_rotation().yaw:.0f}/{cm.get_camera_rotation().pitch:.0f} karot={ka.get_actor_rotation().yaw:.0f}/{ka.get_actor_rotation().pitch:.0f} upcr={ka.get_component_by_class(unreal.CameraComponent).get_editor_property('use_pawn_control_rotation')} fov={cm.get_fov_angle():.0f} bewegung={bool(st['mov'])}")
    pc.set_view_target_with_blend(ka, 0.0)   # jeden Frame: Bewegung/Sprint holt die Sicht sonst zur Figur zurück


def schritt(w, pawn, s):
    op = s["op"]
    if op == "wait":
        return st["t"] - st["ts"] >= s["s"]
    if op == "shot":
        schuss(s["name"])
        return True
    if op == "bewegung":
        st["mov"] = s
        if s.get("tempo"):   # ACHTUNG: schaltet im Spiel die Sicht um und lässt Gesicht/Haare verschwinden (11.12.) - stattdessen "vor" als Stufe 0..1 nutzen
            pawn.get_component_by_class(unreal.CharacterMovementComponent).set_editor_property("max_walk_speed", float(s["tempo"]))
        print(f"{TAG} bewegung {s}")
        return True
    if op == "stopp":
        st["mov"] = None
        return True
    if op == "blick":
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        yaw = s.get("yaw", 0) + (pawn.get_actor_rotation().yaw if s.get("rel") else 0)
        pc.set_control_rotation(unreal.Rotator(0, s.get("pitch", 0), yaw))
        return True
    if op == "kam":
        st["kam"] = {"winkel": s.get("winkel", 0), "dist": s.get("dist", 120), "dz": s.get("dz", 0), "fov": s.get("fov", 30), "bone": s.get("bone", "head")}
        return True
    if op == "kamweg":
        st["kam"] = None
        unreal.GameplayStatics.get_player_controller(w, 0).set_view_target_with_blend(pawn, 0.0)
        return True
    if op == "fn":
        c = komp(pawn, s.get("komp", ""))
        if c is None:
            st["fehler"].append(f"fn: keine Komponente {s.get('komp')}")
            return True
        try:
            print(f"{TAG} fn {s['name']} -> {c.call_method(s['name'], args=tuple(s.get('args', [])))}")
        except Exception as e:  # noqa: BLE001
            st["fehler"].append(f"fn {s['name']}: {str(e)[:120]}")
        return True
    if op == "var":
        c = komp(pawn, s.get("komp", ""))
        try:
            print(f"{TAG} var {s['name']} = {c.get_editor_property(s['name']) if c else None}")
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} var {s['name']} nicht lesbar: {str(e)[:80]}")
        return True
    if op == "kopf":   # Sichtbarkeit der Kopf-Bauteile (Gesicht, Haare)
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if "NODE_Add" in c.get_name() or c.get_name() in ("Head", "BodyMesh"):
                try:
                    print(f"{TAG} kopf {c.get_name()} sichtbar={c.is_visible()} hidden_in_game={c.get_editor_property('hidden_in_game')} owner_no_see={c.get_editor_property('owner_no_see')} only_owner_see={c.get_editor_property('only_owner_see')}")
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} kopf {c.get_name()} ? {str(e)[:60]}")
        return True
    if op == "teile":
        for h in pawn.get_attached_actors():
            print(f"{TAG} teile angehaengt {h.get_name()} [{h.get_class().get_name()}] socket={h.get_attach_parent_socket_name()} eltern={h.get_attach_parent_component().get_name() if hasattr(h, 'get_attach_parent_component') else '?'}")
        for c in pawn.get_components_by_class(unreal.SceneComponent):
            par = c.get_attach_parent()
            z = f"{c.get_name()} [{c.get_class().get_name()}] eltern={par.get_name() if par else None} sichtbar={c.is_visible()}"
            if isinstance(c, unreal.SkinnedMeshComponent):
                m = c.get_editor_property("skeletal_mesh_asset")
                z += f" mesh={m.get_path_name() if m else None}"
            print(f"{TAG} teile {z}")
        return True
    if op == "info":
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
        l = pawn.get_actor_location()
        print(f"{TAG} info pawn={pawn.get_name()} [{pawn.get_class().get_name()}] ort=({l.x:.0f},{l.y:.0f},{l.z:.0f}) yaw={pawn.get_actor_rotation().yaw:.0f} pc={pc.get_name()} ctrlrot={pc.get_control_rotation()} cam={cm.get_camera_location()}")
        for c in pawn.get_components_by_class(unreal.ActorComponent):
            print(f"{TAG} info komp {c.get_name()} [{c.get_class().get_name()}]")
        sp = komp(pawn, "BPC_SPFP_PlayerComponent")
        if sp:
            print(f"{TAG} info SPFP-Funktionen: {[n for n in dir(sp) if not n.startswith('_') and any(k in n.lower() for k in ('view', 'person', 'camera', 'fp', 'mode', 'toggle'))]}")
        return True
    if op == "suche":   # Funktionen/Eigenschaften aller Komponenten und der Figur, deren Name das Stichwort enthält
        for c in [pawn] + list(pawn.get_components_by_class(unreal.ActorComponent)):
            ns = [n for n in dir(c) if not n.startswith("_") and s["wort"].lower() in n.lower()]
            if ns:
                print(f"{TAG} suche {c.get_name()} [{c.get_class().get_name()}]: {ns}")
        return True
    if op == "taste":   # echte Taste im Play-Fenster (Slate PressKey), z. B. Tab = Inventar
        r = unreal.ToolsetRegistry.execute_tool("SlateInspectorToolset.SlateInspectorToolset", "PressKey", json.dumps({"key": s["key"]}))
        print(f"{TAG} taste {s['key']}: {str(r.error) or 'ok'}")
        return True
    if op == "geben":   # Gegenstand ins Inventar legen (Add Item or Drop)
        c = komp(pawn, "BPC_PlayerInventoryComponent")
        print(f"{TAG} geben {s['id']}: {c.call_method('Add Item or Drop', args=(s['id'], int(s.get('n', 1)), unreal.Vector(0, 0, 0))) if c else 'keine Komponente'}")
        return True
    if op == "tausch":   # Inventarplaetze tauschen (z. B. Gegenstand in die Schnellleiste)
        c = komp(pawn, "BPC_PlayerInventoryComponent")
        c.call_method("SERVER Swap Items", args=(int(s["von"]), c, int(s["nach"]), c))
        print(f"{TAG} tausch {s['von']} -> {s['nach']}")
        return True
    if op == "inventar":
        c = komp(pawn, "BPC_PlayerInventoryComponent")
        import re
        ids = [(i, re.search(r'ID_\w+="([^"]+)"', x.export_text())) for i, x in enumerate(c.get_editor_property("Inventory"))]
        print(f"{TAG} inventar {[(i, m.group(1)) for i, m in ids if m]}")
        return True
    if op == "akteur":   # Bauteile aller Akteure, deren Klassenname das Stichwort enthaelt (z. B. BP_CharacterView)
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
            if s["wort"].lower() not in a.get_class().get_name().lower():
                continue
            print(f"{TAG} akteur {a.get_name()} [{a.get_class().get_name()}]")
            for h in a.get_attached_actors():
                print(f"{TAG} akteur   angehaengt {h.get_name()} [{h.get_class().get_name()}] an {h.get_attach_parent_actor().get_name() if h.get_attach_parent_actor() else None}/{h.get_attach_parent_socket_name()} ort={h.get_actor_location()}")
            for c in a.get_components_by_class(unreal.SceneComponent):
                par = c.get_attach_parent()
                z = f"{c.get_name()} [{c.get_class().get_name()}] eltern={par.get_name() if par else None} sichtbar={c.is_visible()}"
                if isinstance(c, unreal.SkinnedMeshComponent):
                    m = c.get_editor_property("skeletal_mesh_asset")
                    ld = c.get_editor_property("leader_pose_component") if hasattr(c, "leader_pose_component") else None
                    z += f" mesh={m.get_path_name().split('/')[-1] if m else None} leader={ld.get_name() if ld else None}"
                print(f"{TAG} akteur   {z}")
        return True
    if op == "groom":   # Haar-Bauteile: Asset, Bindung, Sichtbarkeit, Haarfarb-Werte (ed18)
        for a in ([pawn] + list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)) if s.get("alle") else [pawn]):
            if s.get("nur") and s["nur"] not in a.get_class().get_name():
                continue
            for c in a.get_components_by_class(unreal.GroomComponent):
                for k_, v_ in s.get("setze", {}).items():   # Eigenschaft an allen Grooms des Ziels setzen (ed18, nur im Play-Abbild)
                    c.set_editor_property(k_, v_)
                try:
                    ga = c.get_editor_property("groom_asset"); bi = c.get_editor_property("binding_asset")
                    z = f"{a.get_name()}/{c.get_name()} groom={ga.get_name() if ga else None} bind={bi.get_name() if bi else None} sichtbar={c.is_visible()} hidden={c.get_editor_property('hidden_in_game')} ownerNoSee={c.get_editor_property('owner_no_see')} eltern={c.get_attach_parent().get_name() if c.get_attach_parent() else None}"
                    for pn in ("hairMelanin", "hairRedness", "RegionMelanin"):
                        for mi in range(c.get_num_materials()):
                            m = c.get_material(mi)
                            if m and mi == 0:
                                z += f" {pn}={m.get_scalar_parameter_value(pn) if hasattr(m, 'get_scalar_parameter_value') else '?'}"
                    try:
                        z += f" ASSET={ga.get_path_name().split('.')[0] if ga else None} assetmats={[ (g.get_editor_property('material').get_name() if g.get_editor_property('material') else None) for g in ga.get_editor_property('hair_groups_materials')]}"
                    except Exception as e:  # noqa: BLE001
                        z += f" assetmats? {str(e)[:60]}"
                    z += f" mats={[ (c.get_material(i).get_name() if c.get_material(i) else None) for i in range(c.get_num_materials())]}"
                    print(f"{TAG} groom {z}")
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} groom {c.get_name()} ? {str(e)[:100]}")
        return True
    if op == "capture":   # SceneCapture2D der Inventar-Vorschau: Eigenschaften lesen/setzen (ed18): setze {name: wert-text}
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
            if "CharacterView" not in a.get_class().get_name():
                continue
            for c in a.get_components_by_class(unreal.SceneCaptureComponent2D):
                for k_, v_ in s.get("setze", {}).items():
                    c.set_editor_property(k_, getattr(unreal.SceneCaptureSource, v_) if k_ == "capture_source" else v_)
                print(f"{TAG} capture src={c.get_editor_property('capture_source')} everyframe={c.get_editor_property('capture_every_frame')} fov={c.get_editor_property('fov_angle')} showflags={[ (str(x.get_editor_property('show_flag_name')), x.get_editor_property('enabled')) for x in c.get_editor_property('show_flag_settings') if str(x.get_editor_property('show_flag_name')) in ('HairStrands','SkeletalMeshes','Lighting','PostProcessing','Translucency','Tonemapper','ToneCurve','Bloom','ScreenSpaceReflections','GlobalIllumination','Lumen','Grooms')]} lodscale={c.get_editor_property('lod_distance_factor') if hasattr(c,'lod_distance_factor') else '?'}")
        return True
    if op == "py":   # ed19: freier Code im Play-Abbild (w, pawn, unreal)
        try:
            exec(s["code"], {"w": w, "pawn": pawn, "unreal": unreal, "print": lambda *a: print(TAG, "py", *a)})
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} py FEHLER {e.__class__.__name__}: {str(e)[:300]}")
        return True
    if op == "ende":
        st["ende"] = True
        return True
    raise RuntimeError(f"unbekannter Schritt {op}")


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: Fehler im Prüf-Tick: {e.__class__.__name__}: {e}")
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def innen(dt):
    st["t"] += dt
    if st.get("fertig"):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    w = welt()
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
    if pawn is None:
        if st["t"] > 60:
            raise RuntimeError("keine Spielfigur nach 60 s")
        return
    if not st.get("gestartet"):
        st["gestartet"], st["ts"] = True, st["t"]
        print(f"{TAG} Figur {pawn.get_name()} steht nach {st['t']:.1f} s")
    m = st["mov"]
    if m:
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        yaw = unreal.Rotator(0, 0, pc.get_control_rotation().yaw)
        vor = unreal.MathLibrary.get_forward_vector(yaw)
        re = unreal.MathLibrary.get_right_vector(yaw)
        if m.get("vor"):
            pawn.add_movement_input(vor, float(m["vor"]), False)
        if m.get("rechts"):
            pawn.add_movement_input(re, float(m["rechts"]), False)
        if m.get("gier"):
            r = pc.get_control_rotation()
            pc.set_control_rotation(unreal.Rotator(0, r.pitch, r.yaw + m["gier"] * dt))
    kamera_nachfuehren(w, pawn)
    if st.get("ende") or st["i"] >= len(PLAN["schritte"]):
        print(f"{TAG} " + ("PASSED" if not st["fehler"] else "FAILED: " + " | ".join(st["fehler"])))
        st["fertig"] = True
        les.editor_request_end_play()
        return
    s = PLAN["schritte"][st["i"]]
    if schritt(w, pawn, s):
        st["i"] += 1
        st["ts"] = st["t"]


subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                  "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(5, 5)"],
                 creationflags=0x08000000)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 2}}))
print(f"{TAG} StartPIE floating: {str(r.error) or 'ok'}")
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
