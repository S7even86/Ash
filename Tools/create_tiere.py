# Tier-Kapitel 30.10. (S7even: „bau die Tiere ein, animiere sie, Loot und KI in Gruppen wie flüchten oder angreifen“).
# Alle Bodentiere = Kinder von BP_AshEnemy_Wolf (Biss, Flucht, Kadaver, Netz). Legt je Tier an: ABP_AshAnimal_<Id> (Graph: add_wolf.mjs abp),
# BP_AshAnimal_<Id>, BP_AshCarcass_<Id>, Werte in DT_AshEnemyAttributes. Schreibt Saved/tiere_anims.json.
# Aufruf: ue_remote.py "G:/Game/Tools/create_tiere.py [vars|tiere|schleifen]" --project Ash --timeout 60   (kein Play)
import json
import re
import sys
import unreal

TAG = "ASH-TIERE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
TEIL = sys.argv[1] if len(sys.argv) > 1 else "tiere"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
AR = unreal.AssetRegistryHelpers.get_asset_registry()
BEL = unreal.BlueprintEditorLibrary
ORDNER = "/Game/Ash/Characters/Animals"
AW = "/Game/Ash/Systems/Combat/AC_AshWolf"
HERD = "/Game/Ash/Systems/Combat/BP_AshAnimalHerd"
WOLF = "/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf"
CARC = "/Game/Ash/Items/BP_AshCarcass"
V = "/Game/Vendor/"
F, FA, R, U, AX = V + "ForestAnimalsPack", V + "FarmAnimalsPack", V + "ROG_Creatures", V + "Animal_pack_ultra", V + "AnimX"
# Id, Name, Modell, Verhalten (0 greift an, 1 wehrt sich, 2 flieht), Leben, Biss (beide aus ash_schaden.csv), Gehen, Rennen, Größe, Beute
TIERE = [
    ("WolfEinzel", "Wolf", AX + "/Wolves/Realistic/Mesh/SK_Wolf_R", 0, None, None, 200, 550, 1.0, "Wolf"),
    ("Alphawolf", "Alphawolf", R + "/Wolf/Meshes/SK_Wolf_Fur_Full_W", 0, None, None, 200, 600, 1.15, "Alpha"),
    ("Baer", "Bär", F + "/Bear/Meshes/SK_Bear", 0, None, None, 180, 550, 1.0, "Baer"),
    ("Barghest", "Barghest", V + "QuadrapedCreatures/Barghest/Meshes/SK_BARGHEST", 0, None, None, 220, 620, 1.0, "Monster"),
    ("RipperDog", "Ripper", V + "RipperDog/Mesh/SK_Ripper_dog", 0, None, None, 220, 650, 1.0, "Monster"),
    ("Krokodil", "Krokodil", U + "/Meshes/Crocodile_Rig", 0, None, None, 100, 350, 1.0, "Echse"),
    ("Viper", "Viper", U + "/Meshes/Viper_Rig", 0, None, None, 80, 200, 1.0, "Klein"),
    ("Skorpion", "Skorpion", U + "/Meshes/Scorpion_Rig", 0, None, None, 80, 200, 1.0, "Klein"),
    ("Wildschwein", "Wildschwein", F + "/Boar/Meshes/SK_Boar", 1, None, None, 150, 500, 1.0, "Schwein"),
    ("Wildsau", "Wildsau", U + "/Meshes/WildBoar_Rig", 1, None, None, 150, 480, 1.0, "Schwein"),
    ("Hirsch", "Hirsch", F + "/DeerStagAndDoe/Meshes/SK_DeerStag", 1, None, None, 170, 650, 1.0, "Hirsch"),
    ("Stier", "Stier", U + "/Meshes/Cattle_Rig", 1, None, None, 130, 420, 1.1, "Rind"),
    ("Eber", "Eber", U + "/Meshes/iron_age_pig_rig_exp", 1, None, None, 130, 420, 1.0, "Schwein"),
    ("Ziegenbock", "Ziegenbock", U + "/Meshes/Ibex_Rig", 1, None, None, 130, 450, 1.0, "Ziege"),
    ("Widder", "Widder", FA + "/Sheep/Meshes/SK_Sheep", 1, None, None, 130, 420, 1.15, "Schaf"),
    ("Hahn", "Hahn", FA + "/Chicken/Meshes/SK_Chicken", 1, None, None, 80, 280, 1.2, "Huhn"),
    ("Hirschkuh", "Hirschkuh", F + "/DeerStagAndDoe/Meshes/SK_DeerDoe", 2, None, None, 170, 650, 1.0, "Hirsch"),
    ("Hase", "Hase", F + "/Rabbit/Meshes/SK_Rabbit", 2, None, None, 120, 600, 1.0, "Hase"),
    ("Fuchs", "Fuchs", F + "/Fox/Meshes/SK_Fox", 2, None, None, 150, 550, 1.0, "Fuchs"),
    ("Huhn", "Huhn", FA + "/Chicken/Meshes/SK_Chicken", 2, None, None, 80, 280, 1.0, "Huhn"),
    ("Kueken", "Küken", FA + "/Chicken/Meshes/SK_Chicken", 2, None, None, 60, 220, 0.45, "KleinFleisch"),
    ("Schwein", "Schwein", FA + "/Pig/Meshes/SK_Pig", 2, None, None, 130, 420, 1.0, "Schwein"),
    ("Ferkel", "Ferkel", FA + "/Pig/Meshes/SK_Pig", 2, None, None, 110, 380, 0.45, "KleinFleisch"),
    ("Kuh", "Kuh", FA + "/Cow/Meshes/SK_Cow", 2, None, None, 130, 400, 1.0, "Rind"),
    ("Kalb", "Kalb", FA + "/Cow/Meshes/SK_Cow", 2, None, None, 120, 380, 0.5, "KleinFleisch"),
    ("Schaf", "Schaf", FA + "/Sheep/Meshes/SK_Sheep", 2, None, None, 130, 420, 1.0, "Schaf"),
    ("Lamm", "Lamm", FA + "/Sheep/Meshes/SK_Sheep", 2, None, None, 110, 380, 0.5, "KleinFleisch"),
    ("Ziege", "Ziege", FA + "/Goat/Meshes/SK_Goat", 2, None, None, 130, 450, 1.0, "Ziege"),
    ("Zicklein", "Zicklein", FA + "/Goat/Meshes/SK_Goat", 2, None, None, 110, 400, 0.5, "KleinFleisch"),
    ("Ratte", "Ratte", U + "/Meshes/rat_rig_exp", 2, None, None, 80, 350, 1.0, "Klein"),
    ("Frosch", "Frosch", U + "/Meshes/common_frog_rig_exp", 2, None, None, 60, 220, 1.0, "Klein"),
    ("Krabbe", "Krabbe", U + "/Meshes/crab_rig", 2, None, None, 60, 180, 1.0, "Klein"),
    ("Krake", "Krake", U + "/Meshes/octopus_rig_exp", 2, None, None, 60, 150, 1.0, "Klein"),
    ("Kraehe", "Krähe", V + "AnimalVarietyPack/Crow/Meshes/SK_Crow", 2, None, None, 60, 260, 1.0, "Vogel"),
    ("Gans", "Gans", U + "/Meshes/swan_goose_rig_exp", 2, None, None, 80, 280, 1.0, "Vogel"),
]
exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
_T = schaden_bereich("tier")   # Leben und Biss je Tier: ash_schaden.csv (Bereich tier), Fluchttiere ohne Biss = 0
TIERE = [t[:4] + (int(_T[t[0]]["MaxHealth"]), int(_T[t[0]].get("BiteDamage", 0))) + t[6:] for t in TIERE]
PICK = {"idle": (r"idle|breath|stand", r"look|add|pose|_rm|-ip|turn|sit|lie|lying|yaw|stretch|2leg|sleep"),
        "walk": (r"walk|crawl|glide", r"_l$|_r$|left|right|_b$|back|_rm|add|turn|-ip"),
        "run": (r"run|gallop|sprint|fastglide", r"_l$|_r$|left|right|_b$|back|_rm|add|turn|start|stop|jump|bite|attack|-ip|angry"),
        "attack": (r"attack|bite", r"_rm|add|-ip|paw|jump|run|angry|forward|strong|2leg"),
        "hit": (r"gethit|get_hit|(^|_)hit|hurt|damage", r"_rm|add|2leg"),
        "death": (r"die|death|dead", r"_rm|add|pose|idle|2leg")}


def wahl(clips, k, ersatz=None):
    ja, nein = PICK[k]
    n = [c for c in clips if re.search(ja, c.get_name().lower()) and not re.search(nein, c.get_name().lower())] or [c for c in clips if re.search(ja, c.get_name().lower())]
    return min(n, key=lambda c: (len(c.get_name()), c.get_name())) if n else ersatz


def comps(bp):
    out = {}
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(hd)
        o = sdl.get_object(d)
        if o:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (hd, d))
    return out


def own(bp, name):
    o = sdl.get_object_for_blueprint(comps(bp)[name][1], bp)
    gen = bp.generated_class().get_name()
    if o.get_outer().get_name() not in (gen, f"Default__{gen}"):
        raise RuntimeError(f"{TAG}: Vorlage {name} gehört {o.get_outer().get_name()}")
    return o


def bp_neu(path, parent):
    a = unreal.load_asset(path)
    if a:
        return a
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", parent)
    folder, name = path.rsplit("/", 1)
    return tools.create_asset(name, folder, None, f)


def klassen_var(bp, name, cls):
    if name not in [str(v) for v in unreal.BlueprintEditorLibrary.get_member_variable_names(bp)] if hasattr(BEL, "get_member_variable_names") else False:
        pass
    t = BEL.get_class_reference_type(cls)
    return BEL.add_member_variable(bp, name, t)


if TEIL == "vars":
    aw = unreal.load_asset(AW)
    print(TAG, "CarcassClass", klassen_var(aw, "CarcassClass", unreal.load_asset(CARC).generated_class()))
    BEL.compile_blueprint(aw)
    unreal.get_default_object(aw.generated_class()).set_editor_property("CarcassClass", unreal.load_asset("/Game/Ash/Items/BP_AshCarcass_Wolf").generated_class())
    eal.save_loaded_asset(aw, only_if_is_dirty=False)
    h = bp_neu(HERD, unreal.load_asset("/Game/Ash/Core/BP_AshSaveActor").generated_class())
    print(TAG, "AnimalClass", klassen_var(h, "AnimalClass", unreal.Actor))
    BEL.compile_blueprint(h)
    eal.save_loaded_asset(h, only_if_is_dirty=False)
    print(TAG, "vars fertig")
elif TEIL == "tiere":
    dt = unreal.load_asset("/Game/Ash/Characters/Enemies/DT_AshEnemyAttributes")
    LIB = unreal.DataTableFunctionLibrary
    rows = json.loads(LIB.export_data_table_to_json_string(dt))
    vorlage = next(r for r in rows if r["Name"] == "Ash_Wolf")
    by = {r["Name"]: r for r in rows}
    aus = []
    wolf = unreal.load_asset(WOLF).generated_class()
    carc = unreal.load_asset(CARC).generated_class()
    dtloot = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
    for tid, name, mp, verh, hp, biss, geh, ren, gr, beute in TIERE:
        m = unreal.load_asset(mp)
        if not m:
            print(TAG, "FEHLT Modell", tid, mp)
            continue
        sk = m.get_editor_property("skeleton")
        wurzel = "/".join(mp.split("/")[:4 if "RipperDog" in mp else 5])
        clips = []
        for a in AR.get_assets_by_path(wurzel, recursive=True):
            if str(a.asset_class_path.asset_name) == "AnimSequence":
                c = unreal.load_asset(str(a.package_name) + "." + str(a.asset_name))
                if c and c.get_editor_property("skeleton") == sk and c.get_editor_property("additive_anim_type") == unreal.AdditiveAnimationType.AAT_NONE:
                    clips.append(c)
        idle = wahl(clips, "idle", wahl(clips, "walk", clips[0] if clips else None))
        if not idle:
            print(TAG, "KEINE Clips", tid)
            continue
        walk = wahl(clips, "walk", idle)
        run = wahl(clips, "run", walk)
        attack = wahl(clips, "attack", idle)
        hit = wahl(clips, "hit", idle)
        death = wahl(clips, "death", idle)
        # ABP
        ap = f"{ORDNER}/ABP_AshAnimal_{tid}"
        abp = unreal.load_asset(ap)
        if not abp:
            af = unreal.AnimBlueprintFactory()
            af.set_editor_property("target_skeleton", sk)
            af.set_editor_property("parent_class", unreal.AnimInstance)
            abp = tools.create_asset(f"ABP_AshAnimal_{tid}", ORDNER, unreal.AnimBlueprint, af)
        eal.save_loaded_asset(abp, only_if_is_dirty=False)
        # Werte
        rn = f"Ash_{tid}"
        r = json.loads(json.dumps(vorlage))
        r["Name"] = rn
        r["PresetHandle"]["RowName"] = rn
        r["InitialAttributesMapped"]["MaxHealth"]["Value"] = hp
        by[rn] = r
        # Kadaver
        cb = bp_neu(f"/Game/Ash/Items/Animals/BP_AshCarcass_{tid}", carc)
        if "AshBody" not in comps(cb):
            hd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=sds.k2_gather_subobject_data_for_blueprint(cb)[0], new_class=unreal.SkeletalMeshComponent, blueprint_context=cb))
            sds.rename_subobject(hd, unreal.Text("AshBody"))
        body = own(cb, "AshBody")
        body.set_skeletal_mesh_asset(m)
        body.set_editor_property("relative_scale3d", unreal.Vector(gr, gr, gr))
        body.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        body.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=death, saved_looping=False, saved_playing=False, saved_position=max(unreal.AnimationLibrary.get_sequence_length(death) - 0.01, 0), saved_play_rate=0.0))
        body.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        own(cb, "Mesh").set_editor_property("hidden_in_game", True)
        own(cb, "Mesh").set_editor_property("visible", False)
        cc = unreal.get_default_object(cb.generated_class())
        cc.set_editor_property("InitialLootHandle", unreal.DataTableRowHandle(data_table=dtloot, row_name=f"Ash_Tier_{beute}"))
        cc.set_editor_property("ContainerName", unreal.Text(name))
        BEL.compile_blueprint(cb)
        eal.save_loaded_asset(cb, only_if_is_dirty=False)
        # Figur
        bp = bp_neu(f"{ORDNER}/BP_AshAnimal_{tid}", wolf)
        BEL.compile_blueprint(bp)
        e = m.get_bounds().box_extent
        rad = max(min(max(e.x, e.y) * 0.5 * gr, 90.0), 12.0)
        halb = max(e.z * gr, rad + 1.0)
        mesh = own(bp, "CharacterMesh0")
        mesh.set_skeletal_mesh_asset(m)
        mesh.set_editor_property("anim_class", abp.generated_class())
        mesh.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, -halb))
        mesh.set_editor_property("relative_rotation", unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
        mesh.set_editor_property("relative_scale3d", unreal.Vector(gr, gr, gr))
        own(bp, "CollisionCylinder").set_capsule_size(rad, halb)
        if "StateWidget" in comps(bp):
            own(bp, "StateWidget").set_editor_property("relative_location", unreal.Vector(0.0, 0.0, halb + 40.0))
        ac = own(bp, "AshWolf")
        ac.set_editor_property("Behavior", verh)
        ac.set_editor_property("DenFree", True)
        ac.set_editor_property("FearRadius", 1200.0)
        ac.set_editor_property("BiteDamage", float(biss))
        ac.set_editor_property("BiteRange", max(rad * 2.2, 110.0))
        ac.set_editor_property("CarcassClass", cb.generated_class())
        ac.set_editor_property("CarcassDelay", unreal.AnimationLibrary.get_sequence_length(death) + 0.1)
        ac.set_editor_property("FleeBelowHealth", 0.0 if verh == 2 or tid == "Alphawolf" else 0.25)
        ac.set_editor_property("FleeDistance", 6000.0)
        ac.set_editor_property("RingRadius", max(rad * 2.2, 110.0))
        c = unreal.get_default_object(bp.generated_class())
        c.set_editor_property("CharacterName", unreal.Text(name))
        c.set_editor_property("WalkSpeed", float(geh))
        c.set_editor_property("RunSpeed", float(ren))
        c.set_editor_property("MeleeDistance", max(rad * 2.0, 100.0))
        c.set_editor_property("CanAttack", verh != 2)
        fcls = type(c.get_editor_property("Faction"))
        c.set_editor_property("Faction", fcls.cast(7 if verh == 0 else 5))
        c.set_editor_property("RelationshipsHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships"), row_name="Wolf" if verh == 0 else "Pigs"))
        c.set_editor_property("AshAttributesRow", unreal.DataTableRowHandle(data_table=dt, row_name=rn))
        BEL.compile_blueprint(bp)
        bp.modify()
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
        pf = lambda x: x.get_path_name()
        aus.append({"id": tid, "abp": abp.get_path_name(), "walk": geh, "run": ren, "a": {"idle": pf(idle), "walk": pf(walk), "run": pf(run), "attack": pf(attack), "hit": pf(hit), "death": pf(death)}})
        print(TAG, tid, verh, idle.get_name(), walk.get_name(), run.get_name(), attack.get_name(), hit.get_name(), death.get_name(), "kapsel", round(rad), round(halb))
        unreal.SystemLibrary.collect_garbage()
    ok = LIB.fill_data_table_from_json_string(dt, json.dumps(list(by.values())))
    dt.modify()
    print(TAG, "Attribute", ok, eal.save_loaded_asset(dt, only_if_is_dirty=False))
    json.dump(aus, open("G:/Game/Ash/Saved/tiere_anims.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(TAG, "FERTIG", len(aus))
elif TEIL == "schleifen":
    for t in json.load(open("G:/Game/Ash/Saved/tiere_anims.json", encoding="utf-8")):
        abp = unreal.load_asset(t["abp"].split(".")[0])
        tod = t["a"]["death"].split(".")[-1]
        zahl = 0
        for n in unreal.ObjectIterator(unreal.AnimGraphNode_SequencePlayer):
            if n.get_outermost() != abp.get_outermost() or n.get_name().startswith("Default__"):
                continue
            node = n.get_editor_property("node")
            seq = node.get_editor_property("sequence")
            if seq:
                node.set_editor_property("loop_animation", seq.get_name() != tod)
                n.set_editor_property("node", node)
                zahl += 1
        BEL.compile_blueprint(abp)
        abp.modify()
        print(TAG, t["id"], zahl, eal.save_loaded_asset(abp, only_if_is_dirty=False))
