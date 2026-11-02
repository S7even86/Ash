# Testkarte V2 (Tier-Kapitel 30.10., Regel „Testkarte mitziehen“): Tierwiesen außerhalb des Dorfs. Je Tierart eine Herde (BP_AshAnimalHerd, erscheint nur nahe am
# Spieler) mit Schild und Prüfpunkt V2_tier_<Id>_P. Angreifer im Westen weit auseinander, Fluchttiere und Verteidiger im Osten. Ersetzt beim erneuten Lauf nur Ordner V2/Neu/Tiere.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/tiere.py   → Log ASH-TIERKARTE
import unreal

TAG = "ASH-TIERKARTE"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ANGREIFER = [("WolfEinzel", 1), ("Alphawolf", 1), ("Baer", 1), ("Barghest", 1), ("RipperDog", 2), ("Krokodil", 1), ("Viper", 2), ("Skorpion", 2)]
RUHIG = [("Wildschwein", 2), ("Wildsau", 2), ("Hirsch", 1), ("Hirschkuh", 3), ("Hase", 3), ("Fuchs", 1), ("Stier", 1), ("Kuh", 2), ("Kalb", 1), ("Eber", 1), ("Schwein", 2), ("Ferkel", 2), ("Widder", 1),
         ("Schaf", 3), ("Lamm", 2), ("Ziegenbock", 1), ("Ziege", 2), ("Zicklein", 2), ("Hahn", 1), ("Huhn", 3), ("Kueken", 3), ("Gans", 3), ("Kraehe", 3), ("Ratte", 3), ("Frosch", 3), ("Krabbe", 3), ("Krake", 1)]
# AMBIENT: Id, Anzahl, x, y (m), Höhe über Boden (cm)
AMBIENT = [("Adler", 2, 147.0, 40.0, 1800.0), ("Barsch", 3, 60.0, 0.0, 0.0), ("Lachs", 3, 60.0, 0.0, 0.0), ("Hecht", 2, 60.0, 0.0, 0.0), ("Zackenbarsch", 1, 60.0, 0.0, 0.0), ("Hai", 1, 60.0, 0.0, 0.0)]
HERD = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Systems/Combat/BP_AshAnimalHerd")
BLAU = unreal.Color(r=40, g=110, b=255, a=255)
w = ues.get_editor_world()
exec(open("G:/Game/Tools/testkarte_v2/tiere_weg.py", encoding="utf-8").read())   # WEG, WEG_NAV: Herden fern vom Stall


def boden(x, y):
    t = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 8000), unreal.Vector(x, y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return t.to_tuple()[4].z if t else 0.0


def setzen(tid, n, x, y, hoehe=50.0, pfad=None):
    x, y = x * 100.0, y * 100.0
    z = boden(x, y)
    h = eas.spawn_actor_from_class(HERD, unreal.Vector(x, y, z + hoehe))
    h.set_actor_label(f"V2_Herde_{tid}")
    h.set_folder_path("V2/Neu/Tiere")
    h.set_editor_property("AnimalClass", unreal.EditorAssetLibrary.load_blueprint_class(pfad or f"/Game/Ash/Characters/Animals/BP_AshAnimal_{tid}"))
    h.set_editor_property("Count", n)
    h.set_editor_property("SpawnRadius", 500.0)
    h.set_editor_property("ActivateRadius", 2000.0)   # seit 02.11. überschrieben durch BFL_AshWorld.AshFernAbstand
    h.set_editor_property("DeactivateRadius", 3500.0)
    h.set_editor_property("RespawnDays", 1)
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z + 400), unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.text_render.set_editor_property("text", tid)
    t.text_render.set_editor_property("world_size", 80.0)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("text_render_color", BLAU)
    t.set_actor_label(f"V2_Schild_Tier_{tid}")
    t.set_folder_path("V2/Neu/Tiere")
    p = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x - 1000, y, boden(x - 1000, y) + 200))
    p.set_actor_label(f"V2_tier_{tid}_P")
    p.set_folder_path("V2/Neu/Tiere")
    return z


if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2":
    unreal.log(f"{TAG} FAILED Play läuft oder falsche Karte")
else:
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == "V2/Neu/Tiere":
            eas.destroy_actor(a)
    for i, (tid, n) in enumerate(ANGREIFER):
        print(TAG, tid, round(setzen(tid, n, -135.0, -190.0 + i * 45.0)))
    for i, (tid, n) in enumerate(RUHIG):
        y = -190.0 + (i // 2) * 27.0
        # Wiese bei x 120/142, nur am Zucht-Gehege (zucht.py: x 110–149, y ±30 m) weiter östlich: wilde Tiere im Umriss zählt der Stall sonst mit
        x = (154.0 + (i % 2) * 6.0) if abs(y) < 32 else 120.0 + (i % 2) * 22.0
        x, y = WEG.get(tid, (x, y))[:2]
        print(TAG, tid, round(setzen(tid, n, x, y)))
    teich = next((a.get_actor_location() for a in eas.get_all_level_actors() if a.get_actor_label().startswith("V2_Schild_Brunnen")), None)
    for tid, n, x, y, hoehe in AMBIENT:
        if tid == "Adler":
            x, y, hoehe = WEG[tid]
        if tid != "Adler" and teich:   # Fische im Badeteich des Wasser-Hofs, 20 m westlich des Brunnen-Schilds
            x, y, hoehe = (teich.x - 2000) / 100.0, teich.y / 100.0, 350.0
        print(TAG, tid, round(setzen(tid, n, x, y, hoehe, f"/Game/Ash/Characters/Animals/BP_AshAmbient_{tid}")))
    for name, reihe in (("NS_Crow_01a", 0), ("NS_Seagull_01a", 1)):   # Critters als Kulisse: Schwarm
        ns = unreal.load_asset(f"/Game/Vendor/Critters/VOL2_Birds/VFX/{name}")
        n = eas.spawn_actor_from_object(ns, unreal.Vector(14700.0, 4000.0 + reihe * 1500.0, 1200.0))
        n.set_actor_label(f"V2_Kulisse_{name}")
        n.set_folder_path("V2/Neu/Tiere")
    for name, x in (("SM_Crow_01f", 0), ("SM_Crow_01g", 1), ("SM_Crow_01h", 2), ("SM_Seagull_01a", 3), ("SM_Seagull_01b", 4)):   # tote Vögel am Boden
        m = unreal.load_asset(f"/Game/Vendor/Critters/VOL2_Birds/Meshes/{name}")
        px, py = 14000.0 + x * 300.0, 2500.0
        a = eas.spawn_actor_from_object(m, unreal.Vector(px, py, boden(px, py) + 5))
        a.set_actor_label(f"V2_Kulisse_{name}")
        a.set_folder_path("V2/Neu/Tiere")
    for name, x, y, sx, sy in [("West", -135.0, -30.0, 70.0, 420.0), ("Ost", 147.0, -30.0, 100.0, 400.0)] + WEG_NAV:   # Netz entsteht nur innerhalb solcher Volumen
        v = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(x * 100, y * 100, 0))
        v.set_actor_scale3d(unreal.Vector(sx * 100 / 200, sy * 100 / 200, 40.0))
        v.set_actor_label(f"V2_Tiere_Navigation_{name}")
        v.set_folder_path("V2/Neu/Tiere")
    print(TAG, "gespeichert", les.save_current_level())
