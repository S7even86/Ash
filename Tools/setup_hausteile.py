# Kapitel Bauen (Plan docs/superpowers/plans/2026-10-27-bauteile-house-forge.md, Aufgabe 4): legt je Form die Klasse
# /Game/Ash/Systems/Building/BP_AshBuild_<Teil> an (Kind der ESRPG-Bauklasse aus FORMEN/ELTERN) und stellt sie ein:
#   - Bauteil StaticMesh: Modell der Klassen-Stufe (Holz, sonst die vorhandene), Lage = korrektur(), Component Replicates an
#     (ESRPG setzt Modell und Korrektur aus der Tabelle nur auf dem Server; so kommen sie beim Gast an)
#   - geerbte Andockpunkte bleiben (House Forge nutzt das ESRPG-Raster 300); neue Ash-Andockarten aus ANDOCK als SceneComponent
#     <Dock><n> mit Tags BuildComponent + Dock, dazu je Dock ein Eintrag in SnapSettings (CreateSocketTransforms liest nur diese)
#   - BuildCollision/Stützpunkte nur, wo KOLLISION/STUETZE etwas vorgeben; SocketName = FORMEN dock; IgnoredBuildingTypes aus FORMEN
# Wiederholbar: legt nur Fehlendes an, setzt Werte neu, speichert nur die eigenen Klassen.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_hausteile.py [form,form]" --project Ash --timeout 600   (Editor offen, kein Play)
import re
import sys

import unreal

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-HAUSKLASSEN"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
nur = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else list(FORMEN)


def klassen_stufe(form):
    return "Holz" if "Holz" in MESH[form] else next(s for s in STUFEN if s in MESH[form])


def bauteile(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return out


def vorlage(bp, d, name):
    ob = sdl.get_object_for_blueprint(d, bp)
    if ob is None or (ob.get_outer() != bp.generated_class() and ob.get_outer().get_name() != bp.generated_class().get_name()):
        raise RuntimeError(f"{TAG} {bp.get_name()}.{name}: Vorlage gehört nicht dem Kind – abgebrochen (ESRPG-Elternklasse bliebe sonst geändert)")
    return ob


def wurzel_von(bp):
    # neue Andock- und Stützpunkte hängen an der Wurzel, nie am StaticMesh (dessen Korrektur würde sie mitverschieben)
    bt = bauteile(bp)
    if "DefaultSceneRoot" in bt:   # is_root_component meldet auch DamageSystemComponent (ohne Lage)
        return bt["DefaultSceneRoot"][0]
    raise RuntimeError(f"{TAG} {bp.get_name()}: keine DefaultSceneRoot gefunden")


def typ_von(n):
    return unreal.get_default_object(unreal.load_asset(ESRPG + TYP_QUELLE[n]).generated_class()).get_editor_property("BuildingType")


def snap_eintrag(muster, dock, anzahl):
    # STR_SnapSettings ist ein Blueprint-Struct: Python sieht die Felder nicht, darum über Text (Probe (l), 28.10.)
    v = muster.copy()
    t = re.sub(r'(SocketName_[^=]*=)"[^"]*"', rf'\1"{dock}"', muster.export_text())
    t = re.sub(r"(PrimitiveAmount_[^=]*=)\d+", rf"\g<1>{anzahl}", t)
    v.import_text(t)
    return v


fertig = []
for form in nur:
    fo = FORMEN[form]
    pfad = klasse(form)
    ordner, name = pfad.rsplit("/", 1)
    neu = not eal.does_asset_exist(pfad)
    if neu:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(ESRPG + ELTERN[fo["eltern"]]).generated_class())
        tools.create_asset(name, ordner, None, f)
    bp = unreal.load_asset(pfad)
    teile_ = bauteile(bp)
    # Modell, Korrektur, Replikation
    if "StaticMesh" not in teile_:
        raise RuntimeError(f"{TAG} {name}: kein Bauteil StaticMesh")
    sm = vorlage(bp, teile_["StaticMesh"][1], "StaticMesh")
    st = klassen_stufe(form)
    sm.set_editor_property("static_mesh", unreal.load_asset(modell(form, st)))
    s, o, r = korrektur(form, st)
    sm.set_editor_property("relative_location", unreal.Vector(*o))
    sm.set_editor_property("relative_rotation", unreal.Rotator(roll=r[0], pitch=r[1], yaw=r[2]))
    sm.set_editor_property("relative_scale3d", unreal.Vector(*s))
    sm.set_editor_property("replicates", True)
    if fo["eltern"] == "Floor":   # Strohbüschel: Modell ohne Kollision, die Baukollision verschwindet nach dem Bau -> Box für den Hammer
        if "PickBox" not in teile_:
            h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel_von(bp), new_class=unreal.BoxComponent, blueprint_context=bp))
            sds.rename_subobject(h, unreal.Text("PickBox"))
            teile_ = bauteile(bp)
        pb = vorlage(bp, teile_["PickBox"][1], "PickBox")
        b = sm.static_mesh.get_bounding_box()
        pb.set_editor_property("relative_location", unreal.Vector((b.min.x + b.max.x) / 2 + o[0], (b.min.y + b.max.y) / 2 + o[1], (b.min.z + b.max.z) / 2 + o[2]))
        pb.set_editor_property("box_extent", unreal.Vector(max(5, (b.max.x - b.min.x) / 2), max(5, (b.max.y - b.min.y) / 2), max(5, (b.max.z - b.min.z) / 2)))
        pb.set_collision_profile_name("BlockAllDynamic")
        pb.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
        pb.set_editor_property("hidden_in_game", True)
    # Baukollision und Stützpunkte (nur wo vorgegeben)
    if form in KOLLISION:
        (c, e) = KOLLISION[form]
        if "BuildCollision" not in teile_:   # Kinder der Grundklasse (Dachecken, Läden): BP_Building_BaseObject hat keine eigene
            h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel_von(bp), new_class=unreal.BoxComponent, blueprint_context=bp))
            sds.rename_subobject(h, unreal.Text("BuildCollision"))
            teile_ = bauteile(bp)
            neu_bc = vorlage(bp, teile_["BuildCollision"][1], "BuildCollision")
            neu_bc.set_editor_property("component_tags", ["BuildComponent", "BuildCollision"])
            neu_bc.set_collision_profile_name("OverlapAllDynamic")
        bc = vorlage(bp, teile_["BuildCollision"][1], "BuildCollision")
        bc.set_editor_property("relative_location", unreal.Vector(*c))
        bc.set_editor_property("box_extent", unreal.Vector(*e))
    if form in LAUFRAMPE:   # Modell lässt die Figur durch, unsichtbare Lauf-Kisten tragen sie (nur Pawn blockiert)
        sm.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
        for i, (c, e, neigung, *gier) in enumerate(LAUFRAMPE[form], 1):   # gier: Kiste längs y (Rampe), sonst längs x
            kn = f"AshLauframpe{i}"
            if kn not in bauteile(bp):
                h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel_von(bp), new_class=unreal.BoxComponent, blueprint_context=bp))
                sds.rename_subobject(h, unreal.Text(kn))
            ob = vorlage(bp, bauteile(bp)[kn][1], kn)
            ob.set_editor_property("relative_location", unreal.Vector(*c))
            ob.set_editor_property("relative_rotation", unreal.Rotator(roll=0, pitch=neigung, yaw=gier[0] if gier else 0))
            ob.set_editor_property("box_extent", unreal.Vector(*e))
            ob.set_collision_profile_name("BlockAllDynamic")
            ob.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
            ob.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_BLOCK)
            ob.set_editor_property("generate_overlap_events", False)
            ob.set_editor_property("hidden_in_game", True)
    if form in NACHBARBOX:   # ignoriert alle Kanäle: stört weder Prüffeld noch Strahl, die Suche nach Objekttyp findet sie trotzdem
        c, e = NACHBARBOX[form]
        if "AshNachbarBox" not in bauteile(bp):
            h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel_von(bp), new_class=unreal.BoxComponent, blueprint_context=bp))
            sds.rename_subobject(h, unreal.Text("AshNachbarBox"))
        ob = vorlage(bp, bauteile(bp)["AshNachbarBox"][1], "AshNachbarBox")
        ob.set_editor_property("relative_location", unreal.Vector(*c))
        ob.set_editor_property("box_extent", unreal.Vector(*e))
        ob.set_collision_profile_name("BlockAllDynamic")
        ob.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
        ob.set_editor_property("generate_overlap_events", False)
        ob.set_editor_property("hidden_in_game", True)
    if form in LADEN:   # Laden mit E: Griff für den Strahl (nur Visibility, bleibt beim Schwenken stehen), AshLaden schwenkt das Modell (Merker Beweg0). Schnittstelle von Hand: Tools/add_laden.mjs
        c, e = LADEN[form]["griff"]
        if "AshGriff" not in bauteile(bp):
            h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel_von(bp), new_class=unreal.BoxComponent, blueprint_context=bp))
            sds.rename_subobject(h, unreal.Text("AshGriff"))
        ob = vorlage(bp, bauteile(bp)["AshGriff"][1], "AshGriff")
        ob.set_editor_property("relative_location", unreal.Vector(*c))
        ob.set_editor_property("box_extent", unreal.Vector(*e))
        ob.set_collision_profile_name("BlockAllDynamic")
        ob.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
        ob.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK)
        ob.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_BLOCK)   # 02.11. check_laden bau: Rücken zur Wand, die Schulterkamera lag im Griff, jeder Strahl begann in ihm und traf den Laden
        ob.set_editor_property("generate_overlap_events", False)
        ob.set_editor_property("hidden_in_game", True)
        sm.set_editor_property("component_tags", ["Beweg0"])
        if "AshLaden" not in bauteile(bp):
            h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel_von(bp), new_class=unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshStallTuer").generated_class(), blueprint_context=bp))
            sds.rename_subobject(h, unreal.Text("AshLaden"))
        ob = vorlage(bp, bauteile(bp)["AshLaden"][1], "AshLaden")
        ob.set_editor_property("Weg", [float(LADEN[form]["weg"])])
        ob.set_editor_property("Offen", [False])
        ob.set_editor_property("Spiegeln", LADEN[form].get("spiegeln", False))
        ob.set_editor_property("replicates", True)
    if form in STUETZE:
        namen = sorted(n for n in bauteile(bp) if n.startswith("SupportChecker"))
        for i, p in enumerate(STUETZE[form]):
            if i < len(namen):
                ob = vorlage(bp, bauteile(bp)[namen[i]][1], namen[i])
            else:
                wurzel = wurzel_von(bp)
                h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=unreal.BoxComponent, blueprint_context=bp))
                sds.rename_subobject(h, unreal.Text(f"SupportChecker{i + 1}"))
                ob = vorlage(bp, sds.k2_find_subobject_data_from_handle(h), f"SupportChecker{i + 1}")
                ob.set_editor_property("component_tags", ["SupportChecker"])
                ob.set_editor_property("box_extent", unreal.Vector(10, 10, 20))
            ob.set_editor_property("relative_location", unreal.Vector(*p))
    # neue Andockpunkte (Ash-Docks)
    cdo = unreal.get_default_object(bp.generated_class())
    snap = cdo.get_editor_property("SnapSettings")
    muster = next(iter(snap.values()), None) or next(iter(unreal.get_default_object(unreal.load_asset(ESRPG + ELTERN["Wall"]).generated_class()).get_editor_property("SnapSettings").values()))
    ohne = set(fo.get("snap_ohne", []))   # z. B. Überstand: keine Dächer andocken lassen (Vorab 28.10., Folge 2)
    neu_snap = {k: v for k, v in snap.items() if not str(k).startswith("Ash")
                and re.search(r'SocketName_[^=]*="([^"]*)"', v.export_text()).group(1) not in ohne}
    for kn, (x, y, z, gier) in VERSCHIEBEN.get(form, {}).items():   # geerbte Bauteile (Tür-Angel, Fenster-Sockel, FloorSocket)
        bt = bauteile(bp)
        if kn not in bt:
            raise RuntimeError(f"{TAG} {name}: geerbtes Bauteil {kn} fehlt")
        ob = vorlage(bp, bt[kn][1], kn)
        ob.set_editor_property("relative_location", unreal.Vector(x, y, z))
        if gier is not None:
            ob.set_editor_property("relative_rotation", unreal.Rotator(roll=0, pitch=0, yaw=gier))
    for dock, punkte in ANDOCK.get(form, {}).items():
        for i, (x, y, z, gier, *neig) in enumerate(punkte, 1):   # neig: Neigung (waagrechter Balken)
            kn = f"{dock}{i}"
            bt = bauteile(bp)
            if kn not in bt:
                wurzel = wurzel_von(bp)
                h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=unreal.SceneComponent, blueprint_context=bp))
                sds.rename_subobject(h, unreal.Text(kn))
                bt = bauteile(bp)
            ob = vorlage(bp, bt[kn][1], kn)
            ob.set_editor_property("component_tags", ["BuildComponent", dock])
            ob.set_editor_property("relative_location", unreal.Vector(x, y, z))
            ob.set_editor_property("relative_rotation", unreal.Rotator(roll=0, pitch=neig[0] if neig else 0, yaw=gier))
        neu_snap[unreal.Name(dock)] = snap_eintrag(muster, dock, len(punkte))
    # 03.11. abends: überzählige eigene Andockpunkte entfernen (gekürzte Liste, gestrichene Ash-Andockart); sonst rasteten sie über ihr Tag weiter ein. Geerbte Bauteile bleiben.
    sl = unreal.SubobjectDataBlueprintFunctionLibrary
    docks = ANDOCK.get(form, {})
    while True:   # nach jedem Löschen neu einsammeln, die Liste ist sonst veraltet
        hs = sds.k2_gather_subobject_data_for_blueprint(bp)
        weg = None
        for h in hs:
            d_ = sds.k2_find_subobject_data_from_handle(h)
            m = re.fullmatch(r"([A-Za-z0-9]+?Socket)(\d+)", str(sl.get_variable_name(d_)))   # auch AshBalken1Socket7
            if m and not sl.is_inherited_component(d_) and ((m.group(1) in docks and int(m.group(2)) > len(docks[m.group(1)])) or (m.group(1).startswith("Ash") and m.group(1) not in docks)):
                weg = (h, m.group(0))
                break
        if not weg:
            break
        sds.delete_subobject(hs[0], weg[0], bp)
        print(f"{TAG} {name}: Andockpunkt {weg[1]} entfernt")
    cdo.set_editor_property("SnapSettings", neu_snap)
    if fo["dock"]:
        cdo.set_editor_property("SocketName", fo["dock"])
    if fo["eltern"] == "Floor":   # Strohbüschel sind Schmuck, frei setzbar (Entwurf, Handtest Punkt 8), ESRPG erlaubt Bodenobjekte sonst nur auf gebautem Boden (wie setup_bedroll.py)
        cdo.set_editor_property("PlacedOnLandscape", True)
    if "ignoriert" in fo:   # Bautypen über die ESRPG-Klasse, die ihn trägt (Python kennt E_BuildingType nicht unter Namen)
        cdo.set_editor_property("IgnoredBuildingTypes", [typ_von(n) for n in fo["ignoriert"]])
    if "bautyp" in fo:
        cdo.set_editor_property("BuildingType", typ_von(fo["bautyp"]))
    if "drehen" in fo:
        cdo.set_editor_property("RotateAngle", float(fo["drehen"]))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    ok = eal.save_loaded_asset(bp, only_if_is_dirty=False)
    if not ok:
        raise RuntimeError(f"{TAG} {name}: Speichern fehlgeschlagen")
    fertig.append(name)
    print(f"{TAG} {name}: {'angelegt' if neu else 'eingestellt'}, Modell {MESH[form][st]}, Docks {sorted(ANDOCK.get(form, {}))}")
print(f"{TAG} fertig: {len(fertig)} Klassen")
