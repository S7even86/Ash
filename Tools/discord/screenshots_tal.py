"""Inszenierte Ingame-Bilder für Discord, ohne Play, auf L_AshValley (Brushify-Tal).
Aufruf: ue_remote.py "G:/Game/Tools/discord/screenshots_tal.py <szene|alle|aufraeumen> [k=v ...]" --project Ash
Szenen: feuer, tal, holz, ruine, bogen, koop (auch mit Komma: feuer,tal). k=v überschreibt Zahlenwerte der Szene (x, y, gier, t, zeit, brennweite, belichtung,
cam_dx, cam_dy, cam_dz, blick_dz, breite, hoehe).
Ergebnis: docs/discord/screenshots/<szene>.png (3840 x 2160). Karte wird nicht gespeichert, alle Schauspieler werden danach entfernt,
Tageszeit und Lagerfeuer werden zurückgesetzt.
Figur: BP_AshPlayerCharacter als Editor-Schauspieler (bringt Gesicht, Haare, Bart, Bruche mit), Masken wie AC_AshKleidung, Körper-Netz CharacterMesh0 auf eine
Einzel-Animation gestellt; Kleidung als SkeletalMeshActors mit Leader Pose auf das Körper-Netz; Waffe/Werkzeug als Item-BP am Griff-Sockel.
Lehren 02.11.: Tageszeit am Himmel heißt CurrentTime (rerun_construction_scripts gibt es in Python nicht), rund 60 Bilder warten.
Lichtkurve DVS: 6.5 orange Aufgang, 7.5 blauer Morgen mit Bodennebel, 9–16.5 Tag, 17.5 goldener Abend, 18.5 lila Dämmerung, ab 19.5 Nacht.
Bodenhöhe unter Bäumen: Strahl erst ab Baumhöhe starten (z_oben), sonst trifft er die Krone. Lagerfeuer brennt im Editor nicht:
FireParticles und Light nur fürs Bild einschalten und danach zurücksetzen.
"""
import math
import os
import sys
import unreal

TAG = "ASH-FOTO"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
AUS = "G:/Game/docs/discord/screenshots"
LABEL = "AshFoto_"
WARTE = 60   # Bilder nach dem Aufbau, bis Licht, Schatten und Lumen stehen

PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
K = "/Game/Ash/Characters/Player/Kleidung/"
LEINEN = [K + "SK_AshLinen_Shirt_MH", K + "SK_AshLinen_Pants_MH", K + "SK_AshLinen_Shoes_MH"]
WOLLE = [K + "SK_AshWool_Chest_MH", K + "SK_AshWool_Pants_MH", K + "SK_AshWool_Boots_MH"]
# Ausblend-Masken je Stück (wie AC_AshKleidung im Spiel, Werte aus Tools/ash_tables/ash_kleidung.csv): Platz -> Maskentextur
MASKEN = {
    "SK_AshLinen_Shirt_MH": ("Body", K + "T_AshClothMask_LinenShirt"), "SK_AshLinen_Pants_MH": ("Legs", K + "T_AshClothMask_LinenPants"),
    "SK_AshLinen_Shoes_MH": ("Feet", K + "T_AshClothMask_LinenShoes"), "SK_AshWool_Chest_MH": ("Body", K + "T_AshClothMask_WoolChest"),
    "SK_AshWool_Pants_MH": ("Legs", K + "T_AshClothMask_WoolPants"), "SK_AshWool_Boots_MH": ("Feet", K + "T_AshClothMask_WoolBoots"),
}
A = "/Game/Ash/Characters/Animations/"
IDLE = A + "Bewegung/MH/AS_BH_Idle_Seq_MH"

# Kleidung: Wolle (hoher Kragen) bleibt in allen Haltungen sauber; Leinenhemd reißt bei Hocken und Bogenzug am Kragen auf (Maske über Stoffkante).
# Szenen: Ort in Metern, Gier der Figur, Animation + Zeitpunkt, Tageszeit (DVS CurrentTime), Belichtung (EV), Kamera relativ zur Figur
# (Meter in Figur-Richtung: dx vor, dy RECHTS (Unreal: +Y ist rechts), dz hoch), Blickpunkt-Höhe, Brennweite. Orte aus der Erkundung 02.11.
SZENEN = {
    "feuer": dict(x=1345.6, y=786.6, gier=38, anim=IDLE, t=0.0, zeit=18.4, belichtung=1.5, kleidung=WOLLE,
                  feuer="Lager_Dorf_Lagerfeuer_1", z_oben=3500,
                  cam_dx=4.6, cam_dy=-1.0, cam_dz=1.5, blick_dz=1.0, brennweite=32),       # Dorf-Lagerfeuer (1347, 788), Zelt dahinter
    "tal": dict(x=1210, y=1312, gier=-56, anim=IDLE, t=0.0, zeit=17.5, belichtung=0.0, kleidung=WOLLE, z_oben=5000,
                cam_dx=-2.4, cam_dy=1.0, cam_dz=1.9, blick_dz=1.5, brennweite=35),        # Windmühlenhügel (Boden 35 m), Blick Richtung Burg über das Tal
    "holz": dict(x=1177.8, y=1150.7, gier=22, anim=A + "Werkzeug/A_Ash_Tool_Axe_High_1", t=0.15, zeit=9.2, belichtung=0.0, kleidung=LEINEN,
                 waffe="/Game/Ash/Items/MetalHatchet/BP_AshMetalHatchet", sockel="AshGrip_Hatchet", z_oben=7000,
                 props=[("/Game/Ash/Items/Resources/BP_AshTree_Fir_01", 1.5, 0.0, 0)],   # eigene Tanne vor der Figur (Waldrand, Bergkette dahinter)
                 waffe_netz="/Game/Vendor/ArtisanToolsPack/Meshes/IronAxe_Mesh",   # ESRPG-Kopf, kommt sonst erst im Spiel aus DT_Items
                 cam_dx=-1.0, cam_dy=4.2, cam_dz=1.5, blick_dz=1.25, brennweite=35),       # Waldrand 30 m vor dem Wiesenpunkt
    "ruine": dict(x=1561, y=636, gier=90, anim=A + "Kampf/Schwert/A_Ash_Sword_Idle_Combat", t=0.5, zeit=15.0, belichtung=0.8, kleidung=WOLLE,
                  waffe="/Game/Ash/Items/Sword/BP_AshSword", sockel="AshGrip_Sword_Iron", z_oben=3000,
                  cam_dx=4.4, cam_dy=1.8, cam_dz=1.2, blick_dz=1.0, brennweite=35),       # Ruine_Siegel (1561, 634)
    "bogen": dict(x=990, y=701, gier=-137, anim=A + "Bewegung/MH/Archer/A_Ash_BowMove_IP_Aim_Pull_Halten", t=0.3, zeit=7.5, belichtung=0.5, kleidung=WOLLE,   # zurückgestellt 02.11.: Griff-Sockel sitzt falsch (Bogen-Kapitel), Sehne spannt nur das Bogen-AnimBP im Spiel
                  waffe="/Game/Ash/Items/BP_AshBow", sockel="AshGrip_Bow_Wood",
                  cam_dx=-2.6, cam_dy=1.9, cam_dz=1.5, blick_dz=1.3, brennweite=50),      # Seeufer, Blick über den See, Morgennebel Ash_See, Blick über den See, Morgennebel
    "koop": dict(x=1319.5, y=1144.5, gier=53, anim=A + "Bewegung/GASP_MH/M_Neutral_Walk_Loop_F_MH", t=0.2, zeit=17.0, belichtung=0.0, kleidung=WOLLE,
                 zweite=dict(dx=-0.3, dy=1.1, t=0.6, kleidung=LEINEN),
                 cam_dx=-6.0, cam_dy=0.3, cam_dz=1.8, blick_dz=1.2, brennweite=40),       # Zugbrücke am Start, Blick zum Steinhaus
}


def gz(x, y, oben=12000):   # 120 m: Wolken-Netze liegen höher und würden den Strahl fangen
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, oben), unreal.Vector(x, y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else 0.0


def by_label(name):
    t = [a for a in eas.get_all_level_actors() if a.get_actor_label() == name]
    return t[0] if t else None


def spawn(obj, ort, rot, label):
    a = eas.spawn_actor_from_class(obj, ort, rot) if isinstance(obj, type) else eas.spawn_actor_from_object(obj, ort, rot)
    a.set_actor_label(LABEL + label)
    return a


def teile(a):
    return {c.get_name(): c for c in a.get_components_by_class(unreal.SceneComponent)}


def figur(boden, gier, anim, t, kleidung, nr=1):
    """Spieler-BP am Boden (Kapsel sitzt auf), Körper auf eine Einzel-Animation, Kleidung folgt per Leader Pose."""
    rot = unreal.Rotator(roll=0, pitch=0, yaw=gier)
    seq = unreal.load_asset(anim)
    bp = unreal.load_asset(PLAYER)
    p = spawn(bp, boden, rot, f"Figur{nr}")
    hh = teile(p)["CollisionCylinder"].get_scaled_capsule_half_height()
    p.set_actor_location(boden + unreal.Vector(0, 0, hh), False, False)
    k = teile(p)   # erst NACH dem Versetzen: das Bauskript des BP legt die Blueprint-Bauteile (MH_Outfit, Widget) neu an, alte Verweise sind Müll
    mesh = k["CharacterMesh0"]
    for name in ("StateWidget", "FollowCamera", "CameraProxyMeshComponent_6", "DrawFrustumComponent_6"):
        if name in k:
            k[name].set_visibility(False, True)
    for c in (mesh, k.get("MH_Face"), k.get("MH_Outfit")):
        if c:
            c.set_update_animation_in_editor(True)
    mesh.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    mesh.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=seq, saved_looping=False, saved_playing=False, saved_position=t))
    ort, mrot = mesh.get_world_location(), mesh.get_world_rotation()
    mid = mesh.create_dynamic_material_instance(0)   # Körpermaterial: Haut unter der Kleidung ausblenden, sonst Durchdringungen
    for pfad in kleidung:
        platz, maske = MASKEN[pfad.rsplit("/", 1)[1]]
        mid.set_texture_parameter_value(f"AshMask_{platz}", unreal.load_asset(maske))
        if platz == "Legs":
            HOSE.add(p.get_actor_label())   # Bruche unter der Hose aus (wie im Spiel), erledigt nachbessern() im Tick
        a2 = spawn(unreal.SkeletalMeshActor, ort, mrot, f"Figur{nr}_{pfad.rsplit('/', 1)[1]}")
        a2.skeletal_mesh_component.set_editor_property("skeletal_mesh_asset", unreal.load_asset(pfad))
        a2.skeletal_mesh_component.set_leader_pose_component(mesh, True, False)
    return mesh


def waffe(mesh, bp, sockel, netz=None):
    a = spawn(unreal.load_asset(bp), mesh.get_world_location(), unreal.Rotator(0, 0, 0), "Waffe")
    r = unreal.AttachmentRule.SNAP_TO_TARGET
    if netz:   # ESRPG-Netz des Gegenstands (Axtkopf) fehlt im Editor (kommt erst im Spiel aus DT_Items): eigener Schauspieler am selben Sockel
        k = spawn(unreal.StaticMeshActor, mesh.get_world_location(), unreal.Rotator(0, 0, 0), "WaffeKopf")
        k.static_mesh_component.set_editor_property("static_mesh", unreal.load_asset(netz))
        k.attach_to_component(mesh, sockel, r, r, unreal.AttachmentRule.KEEP_WORLD, False)
    a.attach_to_component(mesh, sockel, r, r, unreal.AttachmentRule.KEEP_WORLD, False)
    return a


def feuer_an(name):
    """Lagerfeuer-Teile fürs Bild einschalten; gibt die Rücksetz-Liste zurück."""
    a = by_label(name)
    if not a:
        print(TAG, "WARNUNG: Lagerfeuer", name, "nicht gefunden")
        return []
    merk = []
    for c in a.get_components_by_class(unreal.SceneComponent):
        if c.get_name() in ("FireParticles", "Light"):
            merk.append((c, c.is_active(), c.is_visible()))
            c.set_visibility(True, True)
            c.activate(True)
    return merk


def feuer_aus(merk):
    for c, aktiv, sichtbar in merk:
        c.set_visibility(sichtbar, True)
        c.set_active(aktiv, False)


def tageszeit(sky, stunde):
    if sky:
        sky.set_editor_property("CurrentTime", float(stunde))


def kamera(fig_ort, gier, s):
    g = math.radians(gier)
    vor, links = unreal.Vector(math.cos(g), math.sin(g), 0), unreal.Vector(-math.sin(g), math.cos(g), 0)
    cam = fig_ort + vor * (s["cam_dx"] * 100) + links * (s["cam_dy"] * 100) + unreal.Vector(0, 0, s["cam_dz"] * 100)
    ziel = fig_ort + unreal.Vector(0, 0, s["blick_dz"] * 100)
    v = ziel - cam
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))
    cine = spawn(unreal.CineCameraActor, cam, rot, "Kamera")
    cc = cine.get_cine_camera_component()
    cc.set_editor_property("current_focal_length", float(s["brennweite"]))
    cc.set_editor_property("current_aperture", 2.8)
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("focus_method", unreal.CameraFocusMethod.MANUAL)
    fs.set_editor_property("manual_focus_distance", v.length())
    cc.set_editor_property("focus_settings", fs)
    if s.get("belichtung") is not None:
        pp = cc.get_editor_property("post_process_settings")
        pp.set_editor_property("override_auto_exposure_bias", True)
        pp.set_editor_property("auto_exposure_bias", float(s["belichtung"]))
        cc.set_editor_property("post_process_settings", pp)
    return cine


def aufbau(s):
    oben = s.get("z_oben", 12000)
    ort = unreal.Vector(s["x"] * 100, s["y"] * 100, gz(s["x"] * 100, s["y"] * 100, oben))
    gier = float(s["gier"])
    mesh = figur(ort, gier, s["anim"], float(s["t"]), s["kleidung"])
    if s.get("waffe"):
        waffe(mesh, s["waffe"], s["sockel"], s.get("waffe_netz"))
    g = math.radians(gier)
    for pfad, dx, dy, dyaw in s.get("props", []):   # Beiwerk relativ zur Figur (dx vor, dy rechts, Meter)
        p = ort + unreal.Vector(math.cos(g), math.sin(g), 0) * (dx * 100) + unreal.Vector(-math.sin(g), math.cos(g), 0) * (dy * 100)
        spawn(unreal.load_asset(pfad), unreal.Vector(p.x, p.y, gz(p.x, p.y, oben)), unreal.Rotator(roll=0, pitch=0, yaw=gier + dyaw), "Prop")
    z = s.get("zweite")
    if z:
        g = math.radians(gier)
        p = ort + unreal.Vector(math.cos(g), math.sin(g), 0) * (z["dx"] * 100) + unreal.Vector(-math.sin(g), math.cos(g), 0) * (z["dy"] * 100)
        figur(unreal.Vector(p.x, p.y, gz(p.x, p.y, oben)), gier, s["anim"], float(z["t"]), z["kleidung"], nr=2)
    return kamera(ort, gier, s)


def nachbessern():
    """Einige Bilder nach dem Aufbau: Bruche und Zustands-Widget erneut ausblenden; der Spieler-BP legt seine Bauteile beim Registrieren neu an."""
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL + "Figur") and "_" not in a.get_actor_label()[len(LABEL):]:
            k = teile(a)
            if a.get_actor_label() in HOSE and k.get("MH_Outfit"):
                k["MH_Outfit"].set_visibility(False, True)
                k["MH_Outfit"].set_editor_property("hidden_in_game", True)
            for name in ("StateWidget",):
                if name in k:
                    k[name].set_visibility(False, True)


HOSE = set()   # Figuren-Labels, die eine Hose tragen (Bruche aus)


def aufraeumen():
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(LABEL):
            eas.destroy_actor(a)


def main():
    was = sys.argv[1] if len(sys.argv) > 1 else "feuer"
    if was == "aufraeumen":
        aufraeumen()
        print(TAG, "aufgeräumt")
        return
    namen = list(SZENEN) if was == "alle" else was.split(",")
    ueber = dict(kv.split("=", 1) for kv in sys.argv[2:] if "=" in kv)
    os.makedirs(AUS, exist_ok=True)
    aufraeumen()
    sky = by_label("Ash_Sky_DVS")
    zeit_alt = sky.get_editor_property("CurrentTime") if sky else None
    st = {"i": 0, "k": 0, "cine": None, "datei": None, "feuer": []}

    def start(name):
        s = dict(SZENEN[name])
        s.update({k: float(v) for k, v in ueber.items()})
        tageszeit(sky, s["zeit"])
        st["feuer"] = feuer_an(s["feuer"]) if s.get("feuer") else []
        st["cine"] = aufbau(s)
        st["datei"] = f"{AUS}/{name}.png"
        st["masse"] = (int(s.get("breite", 3840)), int(s.get("hoehe", 2160)))
        if os.path.exists(st["datei"]):
            os.remove(st["datei"])
        st["i"] = 0
        print(TAG, name, "aufgebaut", {k: s[k] for k in ("x", "y", "gier", "t", "zeit", "brennweite", "belichtung")})

    def tick(dt):
        st["i"] += 1
        if st["i"] == 2:
            ues.set_level_viewport_camera_info(st["cine"].get_actor_location(), st["cine"].get_actor_rotation())
        if st["i"] in (3, 10, 30):
            nachbessern()
        if st["i"] == WARTE:
            unreal.AutomationLibrary.take_high_res_screenshot(st["masse"][0], st["masse"][1], st["datei"], st["cine"], False, False)
        if st["i"] >= WARTE and (os.path.exists(st["datei"]) or st["i"] > 900):
            print(TAG, "Foto", namen[st["k"]], os.path.exists(st["datei"]))
            aufraeumen()
            feuer_aus(st["feuer"])
            st["k"] += 1
            if st["k"] < len(namen):
                start(namen[st["k"]])
            else:
                unreal.unregister_slate_post_tick_callback(st["h"])
                tageszeit(sky, zeit_alt)
                print(TAG, "fertig", len(namen), "Bilder")

    start(namen[0])
    st["h"] = unreal.register_slate_post_tick_callback(tick)


main()
