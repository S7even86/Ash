# Play-Prüfung der Spielfigur in Bewegung (nur prüfen, nichts speichern). Karte L_AshTests (muss sauber sein), Plan: H:/ASH/Saved/qa/hm/ed48_plan.json = {"schritte": [...]}
# Schritte (Zeit in Sekunden):
#   wait s | size v | shot name (-> H:/ASH/Saved/qa/hm/<name>.png) | info (Pawn, Bauteile, Bewegungswerte) | ende
#   cam modus=vorn|seitlich|ich, dist=120, fov=35, bone=head, dz=-8   Zusatzkamera folgt dem Kopf-Knochen; ich = Blick der Spielerkamera
#   gehen s, x, y, tempo(0..1)   Bewegungseingabe (x vorwärts, y rechts) für s Sekunden, danach Stopp
#   drehen s, rate   Drehen auf der Stelle (Grad/s Gier der Steuerung) für s Sekunden
#   blick s, yaw, pitch, hz   Steuerung pendelt sinusförmig (Amplitude Grad) um die Anfangsrichtung
#   pitch v   Neigung der Steuerung setzen (Ich-Sicht nach unten: -80)
#   fremd   OwnerNoSee aus (Kopf für die Zusatzkamera sichtbar, wie für andere Spieler)
#   var name | set name wert | sicht teil v (Bauteil nach Namensteil ein/aus) | cmd text (Konsolenbefehl)
# Aufruf: Tools/hm_spiel.sh
import json
import math
import subprocess
import unreal

TAG = "ED48-SPIEL"
QA = "H:/ASH/Saved/qa/hm"
PLAN = json.load(open(f"{QA}/ed48_plan.json", encoding="utf-8"))
MAP = "/Game/Ash/World/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
_cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
_dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if _dirty and _cur != MAP:   # ED48: Karte schon geladen, nur Play (Karte nicht speichern)
    raise RuntimeError(f"{TAG}: Karte ungespeichert {_dirty}, kein Laden, kein Play")
if _cur != MAP:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": [], "gestartet": False, "mv": None, "dr": None, "bl": None, "cam": None}


def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False) if x.get_name().startswith("L_Ash")]
    return ws[-1] if ws else None


def ps(skript, *a):
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", skript, *a],
                     stdout=open(f"{QA}/ed48_ps.txt", "a"), stderr=subprocess.STDOUT, creationflags=0x08000000)


def pawn_pc(w):
    return unreal.GameplayStatics.get_player_pawn(w, 0), unreal.GameplayStatics.get_player_controller(w, 0)


def knochen(pawn, bone):
    for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):   # nur der MetaHuman-Körper (BodyMesh), nicht der unsichtbare Manny
        if c.get_name() == "BodyMesh" and c.get_bone_index(bone) >= 0:
            return c.get_socket_location(bone)
    return None


def zusatzkamera(w):
    if "kam" in st:
        return st["kam"]
    k = None
    try:
        t = unreal.Transform()
        k = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.CameraActor, t)
        k = unreal.GameplayStatics.finish_spawning_actor(k, t)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} Spawn fehlgeschlagen: {str(e)[:120]}")
    if k is None:
        kams = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)
        k = kams[0] if kams else None
        print(f"{TAG} Rückfall auf vorhandene Kamera")
    st["kam"] = k
    print(f"{TAG} Zusatzkamera {k.get_name() if k else None}")
    return k


def kam_tick(w):
    c = st["cam"]
    if not c:
        return
    pawn, pc = pawn_pc(w)
    p = knochen(pawn, c.get("bone", "head"))
    if p is None:
        return
    fw, re = pawn.get_actor_forward_vector(), pawn.get_actor_right_vector()
    d = c.get("dist", 120)
    ziel = unreal.Vector(p.x, p.y, p.z + c.get("dz", -8))   # Blickpunkt etwas unter dem Kopf-Knochen: Kopf + Schultern
    v = fw if c["modus"] == "vorn" else re
    pos = unreal.Vector(ziel.x + v.x * d, ziel.y + v.y * d, ziel.z + 4)
    k = zusatzkamera(w)
    k.set_actor_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, ziel), False, True)
    k.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", float(c.get("fov", 35)))


def fpv(c):
    for n in ("First Person View", "FirstPersonView", "first_person_view", "bFirstPersonView"):
        try:
            return c.get_editor_property(n)
        except Exception:  # noqa: BLE001
            pass
    return [n for n in dir(c) if "person" in n.lower() or "view" in n.lower()]


def schritt(w, s):
    op = s["op"]
    pawn, pc = pawn_pc(w)
    if op == "wait":
        return st["t"] - st["ts"] >= s["s"]
    if op == "size":
        b, h = s["v"].split("x")
        ps("G:/Game/Tools/pie_fenster_groesse.ps1", b, h, "NetMode")
        return True
    if op == "shot":
        ps("G:/Game/Tools/pie_fenster_bild.ps1", f"{QA}/{s['name']}.png", "NetMode")
        v = pawn.get_velocity()
        cl = unreal.GameplayStatics.get_player_camera_manager(w, 0).get_camera_location()
        cmr = unreal.GameplayStatics.get_player_camera_manager(w, 0)
        r_ = cmr.get_camera_rotation()
        print(f"{TAG} kamera-rot=({r_.pitch:.0f},{r_.yaw:.0f}) fov={cmr.get_fov_angle():.0f}")
        print(f"{TAG} kamera-ort=({cl.x:.0f},{cl.y:.0f},{cl.z:.0f}) zusatz={st['kam'].get_actor_location() if 'kam' in st and st['kam'] else None}")
        print(f"{TAG} Bild {s['name']} t={st['t']:.1f} pos=({pawn.get_actor_location().x:.0f},{pawn.get_actor_location().y:.0f}) v={v.length():.0f} yaw={pc.get_control_rotation().yaw:.0f}")
        return True
    if op == "info":
        print(f"{TAG} pawn {pawn.get_class().get_name()} ctl={pc.get_class().get_name()} rot={pc.get_control_rotation()}")
        for c in pawn.get_components_by_class(unreal.SceneComponent):
            par = c.get_attach_parent()
            z = f"{c.get_name()} [{c.get_class().get_name()}] eltern={par.get_name() if par else None} sichtbar={c.is_visible()}"
            if isinstance(c, unreal.SkinnedMeshComponent):
                m = c.get_editor_property("skinned_asset") if hasattr(c, "skinned_asset") else None
                ld = c.get_editor_property("leader_pose_component")
                z += f" mesh={m.get_name() if m else None} leader={ld.get_name() if ld else None} ownerNoSee={c.get_editor_property('owner_no_see')} onlyOwnerSee={c.get_editor_property('only_owner_see')}"
            print(f"{TAG} teil {z}")
        cm = pawn.get_editor_property("character_movement")
        print(f"{TAG} maxwalk={cm.get_editor_property('max_walk_speed')} orient={cm.get_editor_property('orient_rotation_to_movement')} usectrlyaw={pawn.get_editor_property('use_controller_rotation_yaw')}")
        print(f"{TAG} propnamen {[n for n in dir(pawn) if any(k in n.lower() for k in ('sprint', 'run', 'speed', 'first', 'fp'))][:30]}")
        return True
    if op == "cam":
        st["cam"] = None if s["modus"] == "ich" else s
        if s["modus"] == "ich":
            pc.set_view_target_with_blend(pawn, 0.0)
        else:
            k = zusatzkamera(w)
            kam_tick(w)
            pc.set_view_target_with_blend(k, 0.0)
        cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
        l = cm.get_camera_location()
        print(f"{TAG} cam {s['modus']} Kamera=({l.x:.0f},{l.y:.0f},{l.z:.0f}) Kopf={knochen(pawn, 'head')}")
        return True
    if op == "pitch":
        r = pc.get_control_rotation()
        pc.set_control_rotation(unreal.Rotator(roll=0, pitch=s["v"], yaw=r.yaw))
        return True
    if op == "gehen":
        st["mv"] = {"bis": st["t"] + s["s"], "x": s.get("x", 1), "y": s.get("y", 0), "tempo": s.get("tempo", 1.0)}
        return True
    if op == "drehen":
        st["dr"] = {"bis": st["t"] + s["s"], "rate": s["rate"]}
        return True
    if op == "blick":
        r = pc.get_control_rotation()
        st["bl"] = {"bis": st["t"] + s["s"], "t0": st["t"], "yaw": s.get("yaw", 0), "pitch": s.get("pitch", 0), "hz": s.get("hz", 0.5), "r0": (r.yaw, r.pitch)}
        return True
    if op == "var":
        print(f"{TAG} var {s['name']} = {pawn.get_editor_property(s['name'])}")
        return True
    if op == "set":
        pawn.set_editor_property(s["name"], s["wert"])
        print(f"{TAG} set {s['name']} = {s['wert']}")
        return True
    if op == "cmd":
        unreal.SystemLibrary.execute_console_command(w, s["text"], pc)
        print(f"{TAG} cmd {s['text']}")
        return True
    if op == "taste":   # ED42: echter Tastendruck ins Play-Fenster (Vk, Standard V)
        ps("G:/Game/Tools/ed42_taste.ps1", "-Vk", str(s.get("vk", 86)))
        print(f"{TAG} taste {s.get('vk', 86)}")
        return True
    if op == "sicht":
        for c in pawn.get_components_by_class(unreal.SceneComponent):
            if s["teil"] in c.get_name():
                c.set_visibility(bool(s["v"]), False)
                print(f"{TAG} sicht {c.get_name()} = {bool(s['v'])}")
        return True
    if op == "teilinfo":   # Einzelheiten zu Bauteilen mit Namensteil: Sichtbarkeit, Versteckt-im-Spiel, OwnerNoSee, Lage, Grenzen, Material-Zahl, Leader
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if s["teil"] in c.get_name() or (s["teil"] == "*"):
                wl = c.get_world_location()
                try:
                    b = c.get_editor_property("bounds")
                    bz = f"bounds=({b.origin.x:.0f},{b.origin.y:.0f},{b.origin.z:.0f}) r={b.sphere_radius:.0f}"
                except Exception as e:  # noqa: BLE001
                    bz = f"bounds ? {str(e)[:40]}"
                ld = c.get_editor_property("leader_pose_component") if isinstance(c, unreal.SkinnedMeshComponent) else None
                nm = len(c.get_materials()) if hasattr(c, "get_materials") else "-"
                print(f"{TAG} teilinfo {c.get_name()} vis={c.is_visible()} hidden={c.get_editor_property('hidden_in_game')} ownerNoSee={c.get_editor_property('owner_no_see')} onlyOwnerSee={c.get_editor_property('only_owner_see')} welt=({wl.x:.0f},{wl.y:.0f},{wl.z:.0f}) {bz} leader={ld.get_name() if ld else None} mats={nm}")
        for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):   # Gesicht-Bauteil: weitere Schalter
            if s["teil"] in c.get_name() or s["teil"] == "*":
                ex = []
                for n in ("render_in_main_pass", "hidden_in_scene_capture", "cast_shadow", "animation_mode", "anim_class", "visibility_based_anim_tick_option", "update_animation_in_editor"):
                    try:
                        ex.append(f"{n}={c.get_editor_property(n)}")
                    except Exception:  # noqa: BLE001
                        ex.append(f"{n}=?")
                sc = c.get_editor_property("relative_scale3d")
                hb = [b for b in ("head", "neck_01", "neck_02") if c.get_bone_index(b) >= 0 and c.is_bone_hidden_by_name(b)]
                print(f"{TAG} teilinfo2 {c.get_name()} scale=({sc.x:.2f},{sc.y:.2f},{sc.z:.2f}) versteckte_knochen={hb} bone_head={c.get_bone_index('head')} " + " ".join(ex))
        return True
    if op == "kopf":   # ED38: Kopfteile (Gesicht, Groom-Bauteile): owner_no_see, cast_hidden_shadow, sichtbar, Groom-Asset
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if isinstance(c, unreal.GroomComponent) or (isinstance(c, unreal.SkeletalMeshComponent) and c.get_name() != "BodyMesh" and c.get_name() != "Mesh"):
                ga = c.get_editor_property("groom_asset") if isinstance(c, unreal.GroomComponent) else None
                print(f"{TAG} kopf[{s.get('tag','')}] {c.get_name()} ownerNoSee={c.get_editor_property('owner_no_see')} hiddenShadow={c.get_editor_property('cast_hidden_shadow')} visible={c.is_visible()} hidden_in_game={c.get_editor_property('hidden_in_game')} groom={ga.get_name() if ga else None}")
        return True
    if op == "fp":   # ED38: Ich-Sicht-Schalter der Spielerkomponente und Kopfteil-Namen mit Flag
        pcmp = pawn.get_editor_property("BP_PlayerComponent")
        fl = [c.get_name() + ("*" if c.get_editor_property("owner_no_see") else "") for c in pawn.get_components_by_class(unreal.GroomComponent)]
        print(f"{TAG} fp t={st['t']:.1f} FirstPersonView={fpv(pcmp)} locally={pawn.is_locally_controlled()} grooms={fl}")
        return True
    if op == "kopfflags":   # ED38: nur Laufzeit - Kopfteile (Gesicht, Grooms) auf owner_no_see/cast_hidden_shadow = v setzen (Vorher-Zustand nachstellen)
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if isinstance(c, unreal.GroomComponent) or c.get_name() == "NODE_AddSkeletalMeshComponent-3":
                c.set_editor_property("owner_no_see", bool(s["v"]))
                c.set_editor_property("cast_hidden_shadow", bool(s["v"]))
        print(f"{TAG} kopfflags {s['v']}")
        return True
    if op == "ruf":   # ED38: Blueprint-Funktion der Figur aufrufen (nur Laufzeit), z. B. AshHeadForOwner(true)
        try:
            r = pawn.call_method(s["fn"], args=tuple(s.get("args", [])))
            print(f"{TAG} ruf {s['fn']} ok {r}")
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} ruf {s['fn']} FEHLER {str(e)[:200]}")
        return True
    if op == "fremd":   # Fremd-Ansicht: OwnerNoSee an allen Bauteilen der Spielfigur aus (nur Laufzeit), damit die Zusatzkamera Kopf/Gesicht wie ein anderer Spieler sieht
        n = 0
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_editor_property("owner_no_see"):
                c.set_editor_property("owner_no_see", False)
                n += 1
        print(f"{TAG} fremd: OwnerNoSee aus an {n} Bauteilen")
        return True
    if op == "kamfrei":   # ED41: Zusatzkamera frei: Lage relativ zur Figur (dx,dy,dz), Blick auf Figurort + (0,0,lz), fov
        k = zusatzkamera(w)
        st["cam"] = None
        p0 = pawn.get_actor_location()
        pos = unreal.Vector(p0.x + s["dx"], p0.y + s["dy"], p0.z + s["dz"])
        ziel = unreal.Vector(p0.x, p0.y, p0.z + s.get("lz", 0))
        k.set_actor_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, ziel), False, True)
        k.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", float(s.get("fov", 50)))
        pc.set_view_target_with_blend(k, 0.0)
        return True
    if op == "kset":   # ED41: Eigenschaft eines Bauteils (Namensteil) setzen, nur Laufzeit
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if s["teil"] in c.get_name():
                if c.get_name().startswith("TRASH"):
                    continue
                try:
                    if s["prop"] == "render_in_main_pass":
                        c.set_render_in_main_pass(bool(s["wert"]))
                    elif s["prop"] == "cast_shadow":
                        c.set_cast_shadow(bool(s["wert"]))
                    elif s["prop"] == "cast_hidden_shadow":
                        c.set_cast_hidden_shadow(bool(s["wert"]))
                    elif s["prop"] == "owner_no_see":
                        c.set_owner_no_see(bool(s["wert"]))
                    else:
                        c.set_editor_property(s["prop"], s["wert"])
                    print(f"{TAG} kset {c.get_name()}.{s['prop']} = {s['wert']}")
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} kset FEHLER {c.get_name()} {str(e)[:100]}")
        return True
    if op == "kget":
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if s["teil"] in c.get_name():
                print(f"{TAG} kget t={st['t']:.1f} {pawn.get_name()} {c.get_name()} " + " ".join(f"{n}={c.get_editor_property(n)}" for n in s["props"]))
        return True
    if op == "kamvor":   # ED41: Ich-Sicht-Kamera (Ansicht = Figur, Owner No See wirkt) nach vorn vor das Gesicht stellen und zurückblicken lassen
        st["kv"] = {"dist": s.get("dist", 40), "dz": s.get("dz", 0), "fov": s.get("fov", 50)}
        cam = pawn.get_component_by_class(unreal.CameraComponent)
        cam.set_editor_property("use_pawn_control_rotation", False)
        cam.set_editor_property("field_of_view", float(s.get("fov", 50)))
        pc.set_view_target_with_blend(pawn, 0.0)
        return True
    if op == "kpos":   # ED41: Kopf-Knochen von Körper (BodyMesh) und Gesicht im Vergleich + Gesicht-Animationswerte
        b = f = None
        for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() == "BodyMesh":
                b = c
            if c.get_name().startswith("NODE_AddSkeletalMeshComponent-3"):
                f = c
        bl = b.get_socket_location("head") if b else None
        fl = f.get_socket_location("head") if f else None
        fn = f.get_socket_location("neck_02") if f else None
        bn = b.get_socket_location("neck_02") if b else None
        v = lambda x: "None" if x is None else f"({x.x:.1f},{x.y:.1f},{x.z:.1f})"
        extra = ""
        for n in ("visibility_based_anim_tick_option", "tick_enabled", "bounds_scale"):
            try:
                extra += f" {n}={f.get_editor_property(n)}"
            except Exception as e:  # noqa: BLE001
                extra += f" {n}=?"
        print(f"{TAG} kpos pitch={pc.get_control_rotation().pitch:.0f} Body.head={v(bl)} Face.head={v(fl)} Body.neck={v(bn)} Face.neck={v(fn)}{extra} rendered={f.was_recently_rendered() if f else None}")
        return True
    if op == "knochen":   # ED48: Knochen versteckt/Skalierung am Koerper und Gesicht
        for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() == "BodyMesh" or c.get_name().startswith("NODE_AddSkeletalMeshComponent-3"):
                for b in ("neck_01", "neck_02", "head"):
                    try:
                        print(f"{TAG} knochen {c.get_name()} {b} versteckt={c.is_bone_hidden_by_name(b)}")
                    except Exception as e:  # noqa: BLE001
                        print(f"{TAG} knochen FEHL {b} {str(e)[:80]}")
                print(f"{TAG} knochen {c.get_name()} lod={c.get_editor_property('forced_lod_model')} mats={[m.get_name() if m else None for m in c.get_materials()]}")
        return True
    if op == "komps":   # ED41: Skelett-/Groom-Bauteile mit Pfad, Eltern, Hauptdurchgang, Owner-No-See
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if isinstance(c, (unreal.SkeletalMeshComponent, unreal.GroomComponent)):
                par = c.get_attach_parent()
                print(f"{TAG} komps t={st['t']:.1f} {c.get_path_name().split('.')[-1]} eltern={par.get_name() if par else None} main={c.get_editor_property('render_in_main_pass')} ons={c.get_editor_property('owner_no_see')} chs={c.get_editor_property('cast_hidden_shadow')} cs={c.get_editor_property('cast_shadow')} vis={c.is_visible()}")
        return True
    if op == "alle":   # ED48: alle Mesh-/Groom-Bauteile mit allen Schatten-/Sicht-/Anhang-Werten und Kopf-Knochen
        for c in pawn.get_components_by_class(unreal.PrimitiveComponent):
            if not isinstance(c, (unreal.SkinnedMeshComponent, unreal.GroomComponent, unreal.StaticMeshComponent)):
                continue
            par = c.get_attach_parent()
            g = lambda n: c.get_editor_property(n)
            a = None
            for n in ("skinned_asset", "groom_asset", "static_mesh"):
                try:
                    a = g(n)
                    break
                except Exception:  # noqa: BLE001
                    pass
            ld = g("leader_pose_component") if isinstance(c, unreal.SkinnedMeshComponent) else None
            hk = ""
            if isinstance(c, unreal.SkinnedMeshComponent) and c.get_bone_index("head") >= 0:
                h_ = c.get_socket_location("head")
                hk = f" head=({h_.x:.0f},{h_.y:.0f},{h_.z:.1f})"
            print(f"{TAG} alle {c.get_path_name().split('.')[-1]} asset={a.get_name() if a else None} vis={c.is_visible()} hig={g('hidden_in_game')} main={g('render_in_main_pass')} ons={g('owner_no_see')} cs={g('cast_shadow')} chs={g('cast_hidden_shadow')} leader={ld.get_name() if ld else None} eltern={par.get_name() if par else None}/{c.get_attach_socket_name()}{hk}")
        return True
    if op == "yaw":   # ED48: Gier der Steuerung setzen
        r = pc.get_control_rotation()
        pc.set_control_rotation(unreal.Rotator(roll=0, pitch=r.pitch, yaw=s["v"]))
        return True
    if op == "kette":   # ED48: Knochen-Kette beider Meshes (Weltort, relativ zu pelvis) + Figur-Drehung
        pr = pawn.get_actor_rotation()
        print(f"{TAG} kette pitch={pc.get_control_rotation().pitch:.0f} pawnrot=({pr.pitch:.1f},{pr.yaw:.0f},{pr.roll:.1f}) pos={pawn.get_actor_location()}")
        for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() not in ("BodyMesh", "CharacterMesh0"):
                continue
            rr = c.get_editor_property("relative_rotation")
            f = pawn.get_actor_forward_vector()
            p0 = c.get_socket_location("pelvis") if c.get_bone_index("pelvis") >= 0 else None
            z = []
            for b in ("pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02", "head", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "thigh_l", "foot_l"):
                if c.get_bone_index(b) < 0 or p0 is None:
                    continue
                q = c.get_socket_location(b)
                rr_ = pawn.get_actor_right_vector(); z.append(f"{b}=(v{(q.x-p0.x)*f.x+(q.y-p0.y)*f.y:.0f},r{(q.x-p0.x)*rr_.x+(q.y-p0.y)*rr_.y:.0f},h{q.z-p0.z:.0f})")
            print(f"{TAG} kette {c.get_name()} rel=({rr.pitch:.1f},{rr.yaw:.0f},{rr.roll:.1f}) " + " ".join(z))
        return True
    if op == "abp":   # ED48: Anim-Variablen des Traegers (Mesh) und der verknuepften Instanzen
        for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() != "CharacterMesh0":
                continue
            ai = c.get_anim_instance()
            insts = [("haupt", ai)]
            try:
                insts += [("link", x) for x in c.get_linked_anim_instances()]
            except Exception as e:  # noqa: BLE001
                print(f"{TAG} abp links FEHL {str(e)[:100]}")
            for nm_, a in insts:
                if a is None:
                    continue
                z = []
                for n in ("head_rotation", "spine_rotation", "spine_rotation_leaning", "control_rotation", "relative_control_rotation", "lean_rotation", "spine_cover_rotation", "first_person", "one_minus_spine_rotation"):
                    try:
                        z.append(f"{n}={a.get_editor_property(n)}")
                    except Exception:  # noqa: BLE001
                        pass
                print(f"{TAG} abp {nm_} {a.get_class().get_name()} " + " ".join(z))
        return True
    if op == "duck":   # ED48: Ducken-Zustand und Hoehen
        cm = pawn.get_editor_property("character_movement")
        cap = pawn.get_component_by_class(unreal.CapsuleComponent)
        cl = unreal.GameplayStatics.get_player_camera_manager(w, 0).get_camera_location()
        mesh = [c for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "CharacterMesh0"][0]
        ml = mesh.get_world_location()
        print(f"{TAG} duck[{s.get('tag','')}] crouching={cm.is_crouching()} actorZ={pawn.get_actor_location().z:.1f} kapselH={cap.get_scaled_capsule_half_height():.1f} kameraZ={cl.z:.1f} CharMesh0Z={ml.z:.1f} meshRelZ={mesh.get_editor_property('relative_location').z:.1f}")
        return True
    if op == "spur":
        st["sp"] = {"bis": st["t"] + s["s"], "n": 0}
        return True
    if op == "ende":
        st["ende"] = True
        return True
    raise RuntimeError(f"unbekannter Schritt {op}")


def laufend(w, dt):
    pawn, pc = pawn_pc(w)
    m = st["mv"]
    if m:
        if st["t"] >= m["bis"]:
            st["mv"] = None
        else:
            yaw = math.radians(pc.get_control_rotation().yaw)
            f, r = unreal.Vector(math.cos(yaw), math.sin(yaw), 0), unreal.Vector(-math.sin(yaw), math.cos(yaw), 0)
            pawn.add_movement_input(f, m["x"] * m["tempo"], False)
            pawn.add_movement_input(r, m["y"] * m["tempo"], False)
    d = st["dr"]
    if d:
        if st["t"] >= d["bis"]:
            st["dr"] = None
        else:
            r = pc.get_control_rotation()
            pc.set_control_rotation(unreal.Rotator(roll=0, pitch=r.pitch, yaw=r.yaw + d["rate"] * dt))
    b = st["bl"]
    if b:
        if st["t"] >= b["bis"]:
            st["bl"] = None
        else:
            ph = 2 * math.pi * b["hz"] * (st["t"] - b["t0"])
            pc.set_control_rotation(unreal.Rotator(roll=0, pitch=b["r0"][1] + b["pitch"] * math.sin(ph), yaw=b["r0"][0] + b["yaw"] * math.sin(ph)))
    sp = st.get("sp")
    if sp:
        if st["t"] >= sp["bis"]:
            st["sp"] = None
        else:
            sp["n"] += 1
            if sp["n"] % 2 == 0:
                z = {}
                for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
                    n_ = c.get_name()
                    if n_ in ("BodyMesh", "CharacterMesh0", "NODE_AddSkeletalMeshComponent-3"):
                        z[n_[:4]] = c.get_socket_location("head").z
                        z[n_[:4] + "_nk"] = c.get_socket_location("neck_01").z
                cl = unreal.GameplayStatics.get_player_camera_manager(w, 0).get_camera_location()
                print(f"{TAG} spur t={st['t']:.2f} actor={pawn.get_actor_location().z:.1f} kam={cl.z:.1f} " + " ".join(f"{k}={v:.1f}" for k, v in z.items()))
    kam_tick(w)
    kv = st.get("kv")
    if kv:
        p = knochen(pawn, "head")
        cam = pawn.get_component_by_class(unreal.CameraComponent)
        if p is not None and cam is not None:
            f = pawn.get_actor_forward_vector()
            pos = unreal.Vector(p.x + f.x * kv["dist"], p.y + f.y * kv["dist"], p.z + kv["dz"])
            cam.set_world_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, unreal.Vector(p.x + f.x * 8, p.y + f.y * 8, p.z + 2)), False, True)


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
    if w is None:
        if st["t"] > 60:
            raise RuntimeError("keine Play-Welt nach 60 s")
        return
    pawn, pc = pawn_pc(w)
    if not st["gestartet"]:
        if pawn is None:
            if st["t"] > 60:
                raise RuntimeError("keine Spielfigur nach 60 s")
            return
        st["gestartet"], st["ts"] = True, st["t"]
        print(f"{TAG} Spielfigur {pawn.get_name()} nach {st['t']:.1f} s")
    laufend(w, dt)
    if st.get("ende") or st["i"] >= len(PLAN["schritte"]):
        print(f"{TAG} " + ("PASSED" if not st["fehler"] else "FAILED: " + " | ".join(st["fehler"])))
        st["fertig"] = True
        les.editor_request_end_play()
        return
    if schritt(w, PLAN["schritte"][st["i"]]):
        st["i"] += 1
        st["ts"] = st["t"]


subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                  "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(5, 5)"],
                 creationflags=0x08000000)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 2}}))
print(f"{TAG} StartPIE floating: {str(r.error) or 'ok'}")
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
