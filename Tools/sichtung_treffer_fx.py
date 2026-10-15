"""Treffer-Effekte vergleichen (S7even 15.10.: „Vergleichs-Map wie die Animations-Sichtung“): Lager-Karte
/Game/Sichtung/L_Sichtung_6_TrefferFX – je Paket ein Feld (großes Schild), darin Reihen nach Material (Blut, Funken/Metall,
Stein, Holz, Erde/Gras, Wasser, Sonstiges), jeder Effekt mit Nummer T1, T2 … und Namensschild.
Treffer-Effekte spielen nur einmal – `Tools/sichtung_fx_wiederholen.py` löst sie danach alle 2 s neu aus (Viewport auf Echtzeit).
Aufruf (Lager-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/sichtung_treffer_fx.py" --project AshLager
Index: <Lager>/Saved/sichtung_treffer_fx.json (Nummer -> Pfad), Liste docs/reference/treffer-fx-sichtung.md."""
import json
import re
import unreal

TAG = "ASH-TFX"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play/Simulieren läuft – erst beenden")
MAP = "/Game/Sichtung/L_Sichtung_6_TrefferFX"
# Paket, Ordner, Namensfilter (None = alles) – nur Treffer-taugliches, keine Explosionen/Feuer/Umgebung
QUELLEN = [
    ("Realistic Starter VFX", "/Game/Vendor/Realistic_Starter_VFX_Pack_Vol2",
     r"Blood|Spark|Ember|Destruction|Asphalt|Brick|Ceramic|Concrete|Default|Ice|Leather|Paper|Rubber|Vegetation|Wood|Smoke_A"),
    ("Sparks Embers", "/Game/Vendor/Sparks_Embers", None),
    ("Surface Footstep", "/Game/Vendor/A_Surface_Footstep", None),
    ("UMSP (Ultimate Survival)", "/Game/UltimateSurvivalPack/Demo/Particles", r"Blood|Block|Splash|Spark|Impact"),
    ("Flexible Combat", "/Game/Vendor/FlexibleCombatSystem", r"Impact|Hit|Blood|Spark"),
    ("Archery (Paragon-Treffer)", "/Game/Vendor/ArcherySystem", r"Impact|Hit|Blood|Dust|Spark"),
]
REIHEN = [("Blut", r"Blood|Splat|Gore"), ("Funken / Metall / Block", r"Spark|Ember|Metal|Block|Electric|Weld"),
          ("Stein / Beton", r"Concrete|Brick|Stone|Rock|Asphalt|Gravel|Ceramic|Debris|Chunk|Glass"),
          ("Holz / Pflanzen", r"Wood|Vegetation|Leaves|Leaf|Paper"), ("Erde / Gras / Staub", r"Dirt|Mud|Grass|Sand|Dust|Snow|Smoke"),
          ("Wasser / Eis", r"Water|Splash|Ice|Wet"), ("Sonstiges", r".")]
ar = unreal.AssetRegistryHelpers.get_asset_registry()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def effekte(ordner, rx):
    out = []
    for cls in [("/Script/Niagara", "NiagaraSystem"), ("/Script/Engine", "ParticleSystem")]:
        flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath(*cls)], package_paths=[ordner], recursive_paths=True)
        for ad in ar.get_assets(flt):
            n = str(ad.asset_name)
            if rx is None or re.search(rx, n, re.I):
                out.append(f"{ad.package_name}.{n}")
    return sorted(set(out), key=lambda p: p.split(".")[-1].lower())


BLAU = unreal.Color(r=40, g=110, b=255, a=255)   # S7even 15.10.: Paket-Namen in Weiß schlecht lesbar -> blau


def schild(text, loc, size, label, farbe=None):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    t.text_render.set_editor_property("text", text)
    t.text_render.set_editor_property("world_size", size)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)
    if farbe:
        t.text_render.set_editor_property("text_render_color", farbe)


if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(("FX_", "Karte_")):
        eas.destroy_actor(a)
boden = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, 0))
boden.set_actor_label("Karte_Boden")
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-50, yaw=40)).set_actor_label("Karte_Licht")
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Karte_Himmel")

STEP, ROW, GAP = 350.0, 500.0, 900.0   # Effekte brauchen mehr Platz als Figuren
index, nr, x0, breit = {}, 0, 0.0, 0
for paket, ordner, rx in QUELLEN:
    alle = effekte(ordner, rx)
    if not alle:
        print(TAG, "leer:", paket)
        continue
    schild(paket, unreal.Vector(x0 - 350, -450, 60), 140.0, f"Karte_Paket_{paket}", BLAU)
    reihe = 0
    for rname, rrx in REIHEN:
        teil = [p for p in alle if next(r for r, x in REIHEN if re.search(x, p.split(".")[-1], re.I)) == rname]
        if not teil:
            continue
        x = x0 + reihe * ROW
        schild(f"{rname} · {len(teil)}", unreal.Vector(x, -450, 160), 36.0, f"Karte_Reihe_{paket}_{rname}")
        for j, pfad in enumerate(teil):
            nr += 1
            loc = unreal.Vector(x, j * STEP, 60)
            akt = eas.spawn_actor_from_object(unreal.load_asset(pfad.split(".")[0]), loc)
            if not akt:
                print(TAG, "nicht platzierbar:", pfad)
                continue
            akt.set_actor_label(f"FX_T{nr:03d}")
            name = pfad.split(".")[-1]
            schild(f"T{nr}\n{name}", unreal.Vector(x - 40, j * STEP - 120, 260), 14.0, f"Karte_T{nr:03d}_Schild")
            index[nr] = {"paket": paket, "reihe": rname, "name": name, "pfad": pfad}
            breit = max(breit, len(teil))
        reihe += 1
    x0 += reihe * ROW + GAP
boden.set_actor_scale3d(unreal.Vector(x0 / 100.0 + 20, breit * STEP / 100.0 + 20, 1))
boden.set_actor_location(unreal.Vector(x0 / 2 - 400, breit * STEP / 2 - 400, 0), False, False)
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(-900, 900, 700), unreal.Rotator(roll=0, pitch=-25, yaw=20))
unreal.EditorLoadingAndSavingUtils.save_current_level()
json.dump(index, open(unreal.Paths.project_saved_dir() + "sichtung_treffer_fx.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
L = ["# Treffer-Effekte – Vergleichskarte (15.10.)", "",
     "Karte im **Lager**: `/Game/Sichtung/L_Sichtung_6_TrefferFX`. Viewport auf **Echtzeit** (Strg+R), dann",
     "`Tools/sichtung_fx_wiederholen.py` starten (Claude) – alle Effekte spielen alle 2 s neu. Je Paket ein Feld, Reihen nach Material.",
     "Wähle per Nummer (z. B. „T3 für Blut, T41 für Stein“). Bau: `Tools/sichtung_treffer_fx.py`.", "",
     "| Nr. | Paket | Reihe | Effekt |", "|---|---|---|---|"]
L += [f"| T{k} | {v['paket']} | {v['reihe']} | `{v['name']}` |" for k, v in index.items()]
open("G:/Game/docs/reference/treffer-fx-sichtung.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print(TAG, f"{len(index)} Effekte auf {MAP}")
