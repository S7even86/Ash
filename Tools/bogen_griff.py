"""Bogen in der Hand: ein Sockel an der Hand für alle Bögen, der Griffpunkt sitzt am Bogen-Modell (S7even 18.10.: „einen Sockel an der
Hand, nicht so viele Sockel am Skelett“).
- Hand-Sockel AshGriff_Bogen am Körper (SKM_MH_Ash_M_BodyMesh, Knochen hand_l): WIE die Hand einen Bogen hält – gilt für alle Bögen.
  Alle Bogen-Zeilen in DT_UsableItems hängen den Bogen dort an (vorher direkt am Knochen hand_l).
- Sockel „Griff“ am Bogen-Modell (Static-Mesh-Editor): WO an diesem Bogen gegriffen wird. Der Bogen-BP wird so ausgerichtet, dass
  dieser Punkt genau im Hand-Sockel sitzt (Bauteile AshMesh und AshBogenSK – Sehne/Pfeilstart – zusammen).
Aufruf (kein Play): ue_remote.py "G:/Game/Tools/bogen_griff.py <anlegen|uebernehmen|liste> [--neu]"
  anlegen      Hand-Sockel (Startlage = Knochen hand_l), Griff-Sockel an jedem Bogen-Modell aus der heutigen Lage (im Spiel ändert sich
               nichts), Tabelle umstellen. Vorhandene Sockel bleiben (--neu: zurück auf die Startlage)
  uebernehmen  nach dem Verschieben eines Griff-Sockels: Bogen-BPs neu ausrichten, Körper-Modell und BPs speichern
  liste        Sockel und Lagen je Bogen
Den Hand-Sockel verschiebt S7even im Skelett-Editor; danach ist nichts zu übernehmen (die Bögen hängen direkt an ihm)."""
import csv
import io
import sys
import unreal

TAG = "ASH-BOGENGRIFF"
PART = next((a for a in sys.argv[1:] if not a.endswith(".py") and not a.startswith("--")), "liste")
NEU = "--neu" in sys.argv
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
MM = unreal.MathLibrary
BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
HAND, KNOCHEN, GRIFF = "AshGriff_Bogen", "hand_l", "Griff"
BOEGEN = ("/Game/Ash/Items/BP_AshBow", "/Game/Ash/Items/HunterBow/BP_AshHunterBow", "/Game/Ash/Items/Longbow/BP_AshLongbow",
          "/Game/Ash/Items/LegendBow/BP_AshLegendBow")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
skm = unreal.load_asset(BODY)


def teile(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o and o.get_name().replace("_GEN_VARIABLE", "") in ("AshMesh", "AshBogenSK"):
            out[o.get_name().replace("_GEN_VARIABLE", "")] = o
    return out


def rel(c):
    return unreal.Transform(c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation"), c.get_editor_property("relative_scale3d"))


def setze(c, xf):
    c.set_editor_property("relative_location", xf.translation)
    c.set_editor_property("relative_rotation", xf.rotation.rotator())
    c.set_editor_property("relative_scale3d", xf.scale3d)


def griff_aus_lage(t_mesh):
    # Griffpunkt im Modell (ohne Maßstab) = der Punkt, den die heutige Lage auf den Hand-Sockel legt
    inv = MM.invert_transform(t_mesh)
    return inv.translation, inv.rotation.rotator()


def lage_aus_griff(loc, rot, s):
    # Modell-Lage, die den Griffpunkt (loc/rot im Modell) auf den Hand-Sockel legt; Maßstab s bleibt
    inv = MM.invert_transform(unreal.Transform(loc, rot, unreal.Vector(1.0, 1.0, 1.0)))
    return unreal.Transform(inv.translation * s.x, inv.rotation.rotator(), s)


if PART == "anlegen":
    # 1) Hand-Sockel
    if not skm.find_socket(HAND) or NEU:
        if skm.find_socket(HAND):
            s = skm.find_socket(HAND)
        else:
            s = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
            s.set_socket_parent(skm, KNOCHEN)
            skm.add_socket(s, False)
            skm.rename_socket(s.get_editor_property("socket_name"), HAND)
            s = skm.find_socket(HAND)
        s.set_socket_local_transform(unreal.Transform())
    skm.modify()
    print(TAG, "Hand-Sockel", HAND, "an", str(skm.find_socket(HAND).get_editor_property("bone_name")), eal.save_loaded_asset(skm, only_if_is_dirty=False))
    # 2) Griff-Sockel an jedem Bogen-Modell
    for pfad in BOEGEN:
        bp = unreal.load_asset(pfad)
        m = teile(bp)["AshMesh"]
        sm = m.get_editor_property("static_mesh")
        s = sm.find_socket(GRIFF)
        if s and not NEU:
            print(TAG, bp.get_name(), "Griff-Sockel schon da")
            continue
        loc, rot = griff_aus_lage(rel(m))
        if not s:
            s = unreal.new_object(unreal.StaticMeshSocket, outer=sm)
            s.set_editor_property("socket_name", GRIFF)
            sm.add_socket(s)
            s = sm.find_socket(GRIFF)
        s.set_editor_property("relative_location", loc)
        s.set_editor_property("relative_rotation", rot)
        s.set_editor_property("relative_scale", unreal.Vector(1.0, 1.0, 1.0))
        sm.modify()
        print(TAG, bp.get_name(), "Griff am Modell", sm.get_name(), [round(v, 2) for v in (loc.x, loc.y, loc.z)], eal.save_loaded_asset(sm, only_if_is_dirty=False))
    # 3) Tabelle: Bogen-Zeilen an den Hand-Sockel (ESRPG-Zeile Weapon_Bow mit, die Ash-Zeilen sind Kopien davon – apply_meshes)
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    kopf = rows[0]
    sp = kopf.index("SocketName")
    um = []
    for r in rows[1:]:
        if "bow" in r[1].lower() and "crossbow" not in r[1].lower() and r[sp] in (KNOCHEN, HAND):
            if r[sp] != HAND:
                r[sp] = HAND
                um.append(r[0])
    if um:
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows(rows)
        unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
        eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "Tabelle: auf", HAND, "umgestellt", um)

if PART == "uebernehmen":
    print(TAG, "Körper-Modell gespeichert", eal.save_loaded_asset(skm, only_if_is_dirty=False))
    for pfad in BOEGEN:
        bp = unreal.load_asset(pfad)
        t = teile(bp)
        m, sk = t["AshMesh"], t.get("AshBogenSK")
        s = m.get_editor_property("static_mesh").find_socket(GRIFF)
        if not s:
            print(TAG, bp.get_name(), "kein Griff-Sockel – erst anlegen")
            continue
        alt = rel(m)
        neu = lage_aus_griff(s.get_editor_property("relative_location"), s.get_editor_property("relative_rotation"), alt.scale3d)
        if sk:
            # Sehne/Pfeilstart behalten ihre Lage zum Modell
            setze(sk, MM.compose_transforms(MM.compose_transforms(rel(sk), MM.invert_transform(alt)), neu))
        setze(m, neu)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        print(TAG, bp.get_name(), "AshMesh", [round(v, 2) for v in (alt.translation.x, alt.translation.y, alt.translation.z)], "->",
              [round(v, 2) for v in (neu.translation.x, neu.translation.y, neu.translation.z)], eal.save_loaded_asset(bp, only_if_is_dirty=False))

if PART == "liste":
    h = skm.find_socket(HAND)
    print(TAG, "Hand-Sockel", HAND, h.get_socket_local_transform() if h else "FEHLT")
    for pfad in BOEGEN:
        bp = unreal.load_asset(pfad)
        m = teile(bp)["AshMesh"]
        sm = m.get_editor_property("static_mesh")
        s = sm.find_socket(GRIFF)
        print(TAG, bp.get_name(), "Modell", sm.get_name(), "Griff", (s.get_editor_property("relative_location"), s.get_editor_property("relative_rotation")) if s else "FEHLT",
              "AshMesh", rel(m).translation)
