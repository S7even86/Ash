# Waldtest (16.10., Auftrag Bäume fällen): misst, ob die gewählten Baumarten als Wald flüssig laufen.
# Teile:
#   bauen   baut die Karte /Game/Ash/Dev/Maps/L_AshWaldtest: große Bodenfläche, Sonne/Himmel/Nebel, feste Belichtung, PlayerStart und je Baumart eine
#           Fläche 100 x 100 m mit 400 Bäumen (HierarchicalInstancedStaticMesh, fester Zufall, mind. 3 m Abstand, Drehung 0-360, Größe 0,8-1,2).
#           Die Flächen liegen 500 m auseinander in Nord-Süd-Richtung (400 m Lücke); gemessen wird mit Blick nach Osten, es ist also immer nur eine sichtbar.
#           Wenn die Karte schon da ist: nur ersetzbar, wenn sie nicht gerade offen ist (sonst Meldung).
#           Schutz: der Editor wechselt beim Anlegen die Karte OHNE Rückfrage und wirft ungespeicherte Änderungen der offenen Karte weg;
#           darum bricht "bauen" ab, wenn ungespeicherte Karten da sind – außer mit dem Zusatz "verwerfen".
#   messen  Play auf der offenen Karte L_AshWaldtest, 1 Spieler: je Fläche (Leerfläche = Grundlinie zuerst) einmal am Rand (Blick in den Wald)
#           und einmal mitten im Wald: einschwingen (mind. 5 s, bis das Bild ruhig ist), 8 s Bildzeit aus der Spielzeit je Bild messen
#           (Mittel, 95-%-Wert, schlechtestes Bild), 1 Bild 1280x720, belegter Grafikspeicher der Grafikkarte (nvidia-smi, gesamt, nicht nur Ash).
#           Ergebnis: Zeilen "ASH-WALD ..." im Log, Werte in Ash/Saved/Waldtest/messung.json, Bilder in Ash/Saved/Waldtest/<art>_<ort>.png
# Aufruf bauen:  UnrealEditor ... oder im laufenden Editor: ue_remote.py "G:/Game/Tools/waldtest.py bauen"
# Aufruf belichtung: ue_remote.py "G:/Game/Tools/waldtest.py belichtung" (Karte offen; setzt nur die feste Belichtung)
# Aufruf messen: Tools/run_check.sh "Tools/waldtest.py messen" ASH-WALD   (Editor offen, Karte L_AshWaldtest offen, kein Play)
#   Varianten: "messen varianten" (Eiche/Buche mit Hebeln), "messen buche vorher|nachher" (nur Buche, Rand + Mitte),
#   "messen diagnose" (Grundzustand + Einzelschalter, mit Zeit je Grafik-Arbeitsschritt; danach ue_remote.py "G:/Game/Tools/waldtest.py auswerten diagnose"),
#   "messen wind" (Eiche/Buche/Fichte, Wind bis 40 m gegen bis 15 m; danach "auswerten wind"),
#   "messen schattenweite" (Wind im Schatten nur nah, r.Shadow.Virtual.Clipmap.WPODisableDistance.LodBias 3/2/1; danach "auswerten schattenweite")
# Aufruf nahbild: ue_remote.py "G:/Game/Tools/waldtest.py nahbild vorher|nachher" (Editor-Nahbild einer Buche, ohne Play, Karte offen)
import json
import math
import os
import random
import subprocess
import sys
import time
import unreal

TAG = "ASH-WALD"
ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
TEIL = ARGS[0] if ARGS else "bauen"
MAP = "/Game/Ash/Dev/Maps/L_AshWaldtest"
OUT = "G:/Game/Ash/Saved/Waldtest"
ANZAHL, GROESSE_M, MIN_ABSTAND_M, ABSTAND_FLAECHEN_M = 400, 100.0, 3.0, 500.0
BELICHTUNG = 1.5   # feste Belichtung (Ausgleich) im Nachbearbeitungs-Volumen, s. feste_belichtung
V, R = unreal.Vector, unreal.Rotator

# Baumarten (Anzeigename, Dateiname-Teil, Netze). Reihenfolge = Messreihenfolge; "leer" = Grundlinie ohne Bäume.
EICHE = "/Game/Vendor/MAEOakForest/Meshes/Environments/Trees/SM_Oak_Tree_"
FICHTE = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/"
BUCHE = "/Game/Vendor/EuropeanBeech/Geometry/PivotPainter/SM_EuropeanBeech_Forest_"
KIEFER = "/Game/Vendor/Brushify/Meshes/Foliage/Trees/Pine/S_Pine_"
ARTEN = [
    ("Leerfläche", "leer", []),
    ("Eiche", "eiche", [EICHE + c for c in "abcdef"]),
    ("Fichte", "fichte", [f"{FICHTE}full/high/spruce_full_0{i}" for i in (1, 2, 3)] + [f"{FICHTE}half/high/spruce_half_0{i}" for i in (1, 2, 3, 4)]),
    ("Buche", "buche", [f"{BUCHE}0{i}_PP" for i in (5, 6, 7, 8)]),
    ("Brushify-Kiefer (Vergleich)", "kiefer", [f"{KIEFER}0{i}" for i in (1, 2, 3)]),
    # Diagnose 16.10.: Alternativen aus dem Lager, nur testweise kopiert (gleiche Pfade wie im Lager, nicht im Git). Megaplants = Skelett-Modelle
    # (Nanite, Wind über Knochen vom Plugin DynamicWind) -> Sammel-Bauteil InstancedSkinnedMesh statt HISM; brauchen in Ash das Plugin
    # ProceduralVegetationEditor (Grundmaterial MA_Foliage_Trees liegt im Plugin), sonst wird die Fläche beim Bauen übersprungen.
    ("Megaplants-Stieleiche", "mp_eiche", [f"/Game/Megaplant_Library/Tree_English_Oak/Tree_English_Oak_Forest_01/SK_English_Oak_Forest_01_{c}" for c in "ABCD"]),
    ("Megaplants-Rotbuche", "mp_buche", [f"/Game/Megaplant_Library/Tree_European_Beech/Tree_European_Beech_01/SK_European_Beech_01_{c}" for c in "ABCD"]),
    ("Kite-Demo-HillTree", "hilltree", ["/Game/KiteDemo/Environments/Trees/HillTree_Tall_02/HillTree_Tall_02"]),
]
# Mittelpunkt der Fläche i: x = 0, y = i * 500 m (in cm)
MITTE = [(0.0, i * ABSTAND_FLAECHEN_M * 100.0) for i in range(len(ARTEN))]

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary


def streue(seed):
    """400 Punkte in 100 x 100 m (Meter), mind. 3 m Abstand, 4 m rund um die Mitte frei (dort steht beim Messen der Spieler)."""
    rnd = random.Random(seed)
    zelle = MIN_ABSTAND_M
    n = int(GROESSE_M / zelle) + 1
    raster, punkte, versuche = {}, [], 0
    while len(punkte) < ANZAHL:
        versuche += 1
        if versuche > 200000:
            raise RuntimeError(f"{TAG} Streuung: nur {len(punkte)} von {ANZAHL} Punkten mit {MIN_ABSTAND_M} m Abstand")
        x, y = rnd.uniform(-GROESSE_M / 2, GROESSE_M / 2), rnd.uniform(-GROESSE_M / 2, GROESSE_M / 2)
        if math.hypot(x, y) < 4.0:
            continue
        gx, gy = int((x + GROESSE_M / 2) / zelle), int((y + GROESSE_M / 2) / zelle)
        if any((px - x) ** 2 + (py - y) ** 2 < MIN_ABSTAND_M ** 2
               for ix in range(max(0, gx - 1), min(n, gx + 2)) for iy in range(max(0, gy - 1), min(n, gy + 2))
               for px, py in raster.get((ix, iy), [])):
            continue
        raster.setdefault((gx, gy), []).append((x, y))
        punkte.append((x, y))
    return punkte, rnd


BP_PFAD, BP_NAME, MAX_NETZE = "/Game/Ash/Dev/Maps", "BP_AshWaldtestFlaeche", 7
# Skelett-Variante (Diagnose): liegt bei den kopierten Megaplants, damit sie beim Aufräumen mit wegfällt
SKEL_BP_PFAD, SKEL_BP_NAME, WIND_DATEN = "/Game/Megaplant_Library", "BP_AshWaldtestFlaecheSkelett", "/Game/Megaplant_Library/DA_AshWaldtestWind"


def wind_daten():
    """Wind-Datensatz (DynamicWindData) für die Skelett-Sammelbauteile: ohne ihn stehen Megaplants starr in der Grundhaltung."""
    if eal.does_asset_exist(WIND_DATEN):
        return unreal.load_asset(WIND_DATEN)
    d = unreal.AssetToolsHelpers.get_asset_tools().create_asset(WIND_DATEN.split("/")[-1], SKEL_BP_PFAD, unreal.DynamicWindData, unreal.DynamicWindDataFactory())
    eal.save_asset(WIND_DATEN)
    return d


def bp_flaeche(skelett=False):
    """Kleiner Actor-Blueprint mit 7 leeren HierarchicalInstancedStaticMesh-Bauteilen (Netz0..Netz6). Der Editor-Python kann auf Karten-Actors
    keine Bauteile anlegen (add_component_by_class fehlt) – darum der Blueprint; die Netze und Instanzen setzt baue_flaeche je Actor.
    skelett=True: gleicher Blueprint mit InstancedSkinnedMesh-Bauteilen (Megaplants)."""
    pfad = f"{SKEL_BP_PFAD}/{SKEL_BP_NAME}" if skelett else f"{BP_PFAD}/{BP_NAME}"
    klasse = unreal.InstancedSkinnedMeshComponent if skelett else unreal.HierarchicalInstancedStaticMeshComponent
    if eal.does_asset_exist(pfad):
        return unreal.load_asset(pfad)
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.Actor)
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(pfad.split("/")[-1], pfad.rsplit("/", 1)[0], None, f)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    wurzel = None
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(sds.k2_find_subobject_data_from_handle(hd))
        if isinstance(o, unreal.SceneComponent):
            wurzel = hd
            break
    if wurzel is None:
        raise RuntimeError(f"{TAG} Blueprint-Wurzel nicht gefunden")
    for i in range(MAX_NETZE):
        h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=klasse, blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text(f"Netz{i}"))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_asset(pfad)
    print(f"{TAG} Blueprint {pfad} angelegt")
    return bp


def baue_flaeche(name, kurz, pfade, cx, cy, seed):
    if kurz in ("mp_eiche", "mp_buche", "hilltree") and not eal.does_asset_exist(pfade[0]):
        print(f"{TAG} {name} übersprungen: Test-Kopie aus dem Lager nicht (mehr) in Ash")   # 16.10. nach der Diagnose wieder gelöscht
        return
    meshes = []
    for p in pfade:
        m = unreal.load_asset(p)
        if not m:
            raise RuntimeError(f"{TAG} Modell fehlt: {p}")
        meshes.append(m)
    skelett = isinstance(meshes[0], unreal.SkeletalMesh)
    if skelett and not hasattr(unreal, "DynamicWindData"):
        print(f"{TAG} {name} übersprungen: Plugin ProceduralVegetationEditor (mit DynamicWind) ist in Ash aus")
        return
    a = eas.spawn_actor_from_class(bp_flaeche(skelett).generated_class(), V(cx, cy, 0))
    a.set_actor_label(f"Wald_{kurz}")
    a.set_folder_path("Waldtest")
    a.tags = [unreal.Name("Waldtest")]
    alle = sorted(a.get_components_by_class(unreal.InstancedSkinnedMeshComponent if skelett else unreal.HierarchicalInstancedStaticMeshComponent),
                  key=lambda c: c.get_name())
    if len(alle) < len(meshes):
        raise RuntimeError(f"{TAG} Blueprint hat nur {len(alle)} Netz-Bauteile, nötig {len(meshes)}")
    comps = alle[:len(meshes)]
    for c, m in zip(comps, meshes):
        if skelett:
            c.set_skinned_asset_and_update(m)
            c.set_transform_provider(wind_daten())
        else:
            c.set_static_mesh(m)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)   # gemessen wird die Darstellung, nicht die Physik
    punkte, rnd = streue(seed)
    jeder = [[] for _ in comps]
    for x, y in punkte:
        k = rnd.randrange(len(comps))
        s = rnd.uniform(0.8, 1.2)
        jeder[k].append(unreal.Transform(V(x * 100, y * 100, 0), R(roll=0, pitch=0, yaw=rnd.uniform(0, 360)), V(s, s, s)))
    for c, ts in zip(comps, jeder):
        if ts and skelett:
            c.add_instances(ts, [0] * len(ts), False, False)   # Animations-Nummer 0; die Windrichtung wählt DynamicWind selbst nach Drehung
        elif ts:
            c.add_instances(ts, False, False)
    print(f"{TAG} {name}: {sum(len(t) for t in jeder)} Bäume aus {len(meshes)} Modellen, je Modell {[len(t) for t in jeder]}")


def feste_belichtung():
    """Feste Belichtung (16.10.): mit Automatik hellte die Kamera im dunklen Wald auf -> Boden weiß, Arten nicht vergleichbar.
    Freie Fläche: die Automatik kommt bei dieser Sonne (10 lux) auf ~0,5; im dichten Eichenwald ist 0,5 fast schwarz, ab 3 ist der
    sonnige Boden weiß -> 1,5 als Mittelweg (Bilder: .superpowers/sdd/2026-10-16-baeume-faellen/eiche-blaetter-report.md). Ersetzt ein vorhandenes Volumen."""
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "FesteBelichtung":
            eas.destroy_actor(a)
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 0))
    ppv.set_actor_label("FesteBelichtung")
    ppv.set_folder_path("Waldtest")
    ppv.set_editor_property("unbound", True)
    pp = ppv.get_editor_property("settings")
    for k, v in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL), ("auto_exposure_apply_physical_camera_exposure", False),
                 ("auto_exposure_bias", BELICHTUNG)):
        pp.set_editor_property("override_" + k, True)
        pp.set_editor_property(k, v)
    ppv.set_editor_property("settings", pp)


def bauen():
    if eal.does_asset_exist(MAP):
        eal.delete_asset(MAP)
    if eal.does_asset_exist(MAP):
        raise RuntimeError(f"{TAG} {MAP} lässt sich nicht ersetzen (offen?) – Karte schließen/Datei löschen und neu laufen lassen")
    schmutzig = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if schmutzig and "verwerfen" not in ARGS:
        raise RuntimeError(f"{TAG} ungespeicherte Karten {schmutzig}: neue Karte würde sie ohne Rückfrage verwerfen – erst speichern oder 'verwerfen' angeben")
    if not les.new_level(MAP):
        raise RuntimeError(f"{TAG} neue Karte nicht angelegt")
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 3000), R(roll=0, pitch=-45, yaw=-30))
    sun.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sun.light_component.set_editor_property("cast_shadows", True)
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0))
    sky = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 500))
    sky.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0))
    feste_belichtung()
    eas.spawn_actor_from_class(unreal.PlayerStart, V(-5500, MITTE[0][1], 120), R(roll=0, pitch=0, yaw=0))
    # Boden: Würfel (trägt den Spieler sicher), 1000 m breit, so lang wie alle Flächen + 400 m an jedem Ende, Oberkante bei z = 0
    boden = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(0, MITTE[-1][1] / 2, -50))
    boden.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    boden.set_actor_scale3d(V(1000, (MITTE[-1][1] + 80000) / 100, 1))
    boden.set_actor_label("Boden")
    boden.set_folder_path("Waldtest")
    for i, (name, kurz, pfade) in enumerate(ARTEN):
        if pfade:
            baue_flaeche(name, kurz, pfade, MITTE[i][0], MITTE[i][1], 1000 + i)
    les.save_current_level()
    print(f"{TAG} Karte {MAP} gebaut und gespeichert PASSED (nur Bau)")


# ---------------------------------------------------------------- messen
CVARS = ("t.MaxFPS", "r.VSync", "t.UnsteadyFrameRate")   # nur Bildbremsen lösen (Editor/VSync deckeln sonst bei ~60 fps); Grafik bleibt wie im Projekt
SETZE = {"t.MaxFPS": "0", "r.VSync": "0", "t.UnsteadyFrameRate": "1"}
EINSCHWING_MIN, EINSCHWING_MAX, MESS_S = 5.0, 25.0, 8.0
# Plan: Liste (Flächen-Nummer, Variante). Standard = alle Arten unverändert. Teil "messen varianten" (16.10., dritte Messung): nur Eiche und Buche, je
#   voll        400 Bäume, wie in der zweiten Messung (gleiche Sitzung zum Vergleich)
#   halb        jeder zweite Baum entfernt = 200 Bäume je Hektar (nur in der Spielwelt, die Karte bleibt unberührt)
#   halb_schatten  + Sonnen-Schatten nur nah: r.Shadow.Virtual.Clipmap.LastLevel = 11 (Reichweite 2^(11+1) cm = 41 m; gilt für Laub UND Stämme)
#   halb_schatten_wind  + Wind der Blätter nur nah: world_position_offset_disable_distance = 40 m an den Baum-Bauteilen (Nanite: je Baum)
VARIANTEN = "varianten" in ARGS
# Teil "messen buche <Etikett>" (16.10., vierte Messung): nur die Buchen-Fläche (Rand + Mitte), Karte unverändert; Etikett z. B. vorher/nachher
NUR_BUCHE = "buche" in ARGS
ETIKETT = next((a for a in ARGS[1:] if a not in ("varianten", "buche")), "buche")
PLAN = [(i, v) for i in (1, 3) for v in ("voll", "halb", "halb_schatten", "halb_schatten_wind")] if VARIANTEN else     [(3, None)] if NUR_BUCHE else [(i, None) for i in range(len(ARTEN))]
# Teil "messen diagnose" (16.10., fünfte Messung): Grundzustand aller Flächen (ohne Kiefer) + Einzelschalter an Eiche und Buche, jeder Schalter
# allein gegen den Grundzustand (vor dem nächsten zurückgesetzt). Je Schritt zusätzlich Zeit je Grafik-Arbeitsschritt (CSV-Profiler, wie "stat gpu").
#   schatten_cache  Schatten-Zwischenspeicher fest: Shadow Cache Invalidation Behavior = Static (Wind bleibt sichtbar, Schatten bewegt sich nicht mit)
#   ohne_rt         Bäume nicht im Raytracing (Visible in Ray Tracing aus) -> Lumen sieht sie nicht mehr
#   ohne_wind       Wind ganz aus (Evaluate World Position Offset aus)
#   ohne_schatten   Bäume werfen gar keinen Schatten (nur Obergrenze, kein Vorschlag)
#   tex2k           Texturen eine Stufe kleiner: r.Streaming.MipBias 1 (Eiche und Buche haben höchstens 4K -> 2K; gilt nur im Lauf, für alle Texturen)
# Teil "messen wind" (16.10., sechste Messung): Eiche, Buche, Fichte voll, je Wind bis 40 m (4000 cm, Stand Foliage-Typen) und bis 15 m (1500 cm,
#   Entscheidung S7even); Schatten-Speicher bleibt Auto. Gleiche Methode wie die Diagnose (mit CSV-Profiler), danach "auswerten wind".
WIND = "wind" in ARGS
# Teil "messen schattenweite" (17.10., siebte Messung): Eiche, Buche, Fichte voll, Wind bis 15 m an den Bauteilen (wie die Foliage-Typen) und
#   r.Shadow.Virtual.Clipmap.WPODisableDistance.LodBias = 3 (Standard) / 2 / 1. Die Schattenkarte der Sonne besteht aus Stufen (Stufe L reicht 2^L cm um
#   die Kamera); der Wind wird in einer Stufe nur gezeichnet, wenn 2^(L - LodBias) <= Wind-Abstand des Bauteils ist. Bei 15 m heißt das: Wind im
#   Schatten bis etwa 82 m (3), 41 m (2), 20 m (1); Stufen ohne Wind werden nicht mehr jedes Bild neu gezeichnet. Bei Eiche zusätzlich 2 Nahbilder
#   (Blick nach unten, 0,5 s Abstand), damit man sieht, ob die nahen Schatten sich weiter bewegen. Danach "auswerten schattenweite".
SCHATTENWEITE = "schattenweite" in ARGS
LODBIAS_CVAR = "r.Shadow.Virtual.Clipmap.WPODisableDistance.LodBias"
DIAGNOSE = "diagnose" in ARGS or WIND or SCHATTENWEITE
SCHALTER = ("schatten_cache", "ohne_rt", "ohne_wind", "ohne_schatten", "tex2k")
KURZ = {k: i for i, (_, k, _) in enumerate(ARTEN)}
if SCHATTENWEITE:
    PLAN = [(KURZ[k], v) for k in ("eiche", "buche", "fichte") for v in ("lod3", "lod2", "lod1")]
elif WIND:
    PLAN = [(KURZ[k], v) for k in ("eiche", "buche", "fichte") for v in ("wind40", "wind15")]
elif DIAGNOSE:
    PLAN = ([(KURZ["leer"], None), (KURZ["eiche"], None)] + [(KURZ["eiche"], s) for s in SCHALTER] + [(KURZ["buche"], None)]
            + [(KURZ["buche"], s) for s in SCHALTER] + [(KURZ[k], None) for k in ("fichte", "mp_eiche", "mp_buche", "hilltree", "leer")])
CSV_DIR = "G:/Game/Ash/Saved/Profiling/CSV"
SCHATTEN_CVAR, SCHATTEN_NAH, WIND_NAH_CM = "r.Shadow.Virtual.Clipmap.LastLevel", 11, 4000
MIPBIAS_CVAR, GPUCSV_CVAR = "r.Streaming.MipBias", "r.GPUCsvStatsEnabled"
AUSGABE = ("messung_varianten.json" if VARIANTEN else f"messung_buche_{ETIKETT}.json" if NUR_BUCHE else "messung_schattenweite.json" if SCHATTENWEITE else "messung_wind.json" if WIND else "messung_diagnose.json" if DIAGNOSE
           else "messung.json")
st = {"t": 0.0, "phase": "warm", "t0": 0.0, "k": 0, "dts": [], "uhr": [], "res": [], "alt": {}, "h": None, "aktiv": None}


def world():
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    return ws[0] if ws else None


def gpu_mb():
    try:
        o = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout
        u, t = [int(v) for v in o.strip().split(",")]
        return u, t
    except Exception:
        return None, None


def schritt():
    """(Fläche, Variante, Ort) des aktuellen Messschritts: je Planeintrag zuerst Rand, dann Mitte."""
    i, v = PLAN[st["k"] // 2]
    return i, v, st["k"] % 2


def wende_an(w, i, var):
    """Variante auf die Bäume der Fläche i in der Spielwelt anwenden (kumulativ: halb -> + Schatten -> + Wind)."""
    cy = MITTE[i][1]
    comps = [c for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "Waldtest") if abs(a.get_actor_location().y - cy) < 1.0
             for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent) if c.static_mesh]
    if var == "voll":
        unreal.SystemLibrary.execute_console_command(w, f"{SCHATTEN_CVAR} {st['alt'][SCHATTEN_CVAR]}")
        for c in comps:
            c.set_world_position_offset_disable_distance(0)
        return
    if var == "halb":
        for c in comps:
            n = c.get_instance_count()
            c.remove_instances(list(range(1, n, 2)))
        print(f"{TAG} Variante halb: Bäume jetzt {sum(c.get_instance_count() for c in comps)}")
    if var in ("halb_schatten", "halb_schatten_wind"):
        unreal.SystemLibrary.execute_console_command(w, f"{SCHATTEN_CVAR} {SCHATTEN_NAH}")
    if var == "halb_schatten_wind":
        for c in comps:
            c.set_world_position_offset_disable_distance(WIND_NAH_CM)
    print(f"{TAG} Variante {var} angewendet auf {len(comps)} Bauteile; WPO-Abstand {[c.get_editor_property('world_position_offset_disable_distance') for c in comps][:3]}, "
          f"Schatten-Stufe {unreal.SystemLibrary.get_console_variable_string_value(SCHATTEN_CVAR)}")


def schalter(w, i, var, an):
    """Diagnose: einen Einzelschalter an den Bäumen der Fläche i ein- (an=True) oder wieder ausschalten (Grundzustand)."""
    comps = [c for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "Waldtest") if abs(a.get_actor_location().y - MITTE[i][1]) < 1.0
             for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent) if c.static_mesh]
    for c in comps:
        if var == "schatten_cache":
            c.set_editor_property("shadow_cache_invalidation_behavior",
                                  unreal.ShadowCacheInvalidationBehavior.STATIC if an else unreal.ShadowCacheInvalidationBehavior.AUTO)
        elif var == "ohne_rt":
            c.set_visible_in_ray_tracing(not an)
        elif var == "ohne_wind":
            c.set_evaluate_world_position_offset(not an)
        elif var in ("lod3", "lod2", "lod1"):
            c.set_world_position_offset_disable_distance(1500 if an else 0)
        elif var in ("wind40", "wind15"):
            c.set_world_position_offset_disable_distance((4000 if var == "wind40" else 1500) if an else 0)
        elif var == "ohne_schatten":
            c.set_cast_shadow(not an)
    if var in ("lod3", "lod2", "lod1"):
        unreal.SystemLibrary.execute_console_command(w, f"{LODBIAS_CVAR} {var[3] if an else st['alt'][LODBIAS_CVAR]}")
    if var == "tex2k":
        unreal.SystemLibrary.execute_console_command(w, f"{MIPBIAS_CVAR} {1 if an else st['alt'][MIPBIAS_CVAR]}")
    c = comps[0]
    print(f"{TAG} Schalter {var} {'an' if an else 'aus'} an {len(comps)} Bauteilen: Schatten-Speicher {c.get_editor_property('shadow_cache_invalidation_behavior')}, "
          f"Raytracing {c.get_editor_property('visible_in_ray_tracing')}, Wind {c.get_editor_property('evaluate_world_position_offset')}, "
          f"Schatten {c.get_editor_property('cast_shadow')}, Wind-Abstand {c.get_editor_property('world_position_offset_disable_distance')}, MipBias {unreal.SystemLibrary.get_console_variable_string_value(MIPBIAS_CVAR)}")


def vorbereiten(w, i, v):
    """Vor dem Rand-Schritt einer Fläche: Variante (dritte Messung) bzw. Diagnose-Schalter setzen, vorherigen Schalter zurücknehmen."""
    if not DIAGNOSE:
        if v:
            wende_an(w, i, v)
        return
    if st["aktiv"]:
        schalter(w, *st["aktiv"], False)
        st["aktiv"] = None
    if v:
        schalter(w, i, v, True)
        st["aktiv"] = (i, v)


def stelle(i, ort):
    cx, cy = MITTE[i]
    w = world()
    p = unreal.GameplayStatics.get_player_pawn(w, 0)
    # Rand: 5 m vor der Fläche (West), Blick nach Osten leicht nach oben; Mitte: Flächenmitte, Blick waagerecht
    x, pitch = (cx - (GROESSE_M / 2 + 5) * 100, 4.0) if ort == 0 else (cx, 0.0)
    p.set_actor_location(V(x, cy, 150), False, True)   # fällt auf den Boden (Augenhöhe ~1,7 m)
    p.get_controller().set_control_rotation(R(roll=0, pitch=pitch, yaw=0))


def bilder(w):
    d = sorted(w)
    mean = sum(d) / len(d)
    return mean * 1000, d[max(0, int(len(d) * 0.95) - 1)] * 1000, d[-1] * 1000, 1 / mean


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play
    try:
        _tick(dt)
    except Exception as e:
        ende(f"{TAG} FAILED Fehler {e!r}")


def ende(urteil):
    if st["h"] is not None:
        unreal.unregister_slate_post_tick_callback(st["h"])
        st["h"] = None
    for k, v in st["alt"].items():
        unreal.SystemLibrary.execute_console_command(world() or None, f"{k} {v}")
    print(urteil)
    if les.is_in_play_in_editor():
        les.editor_request_end_play()


def _tick(dt):
    st["t"] += dt
    w = world()
    ph = st["phase"]
    if ph == "fertig":   # 16.10.: muss VOR der Welt-Prüfung stehen – nach Play-Ende gibt es keine Spielwelt mehr, sonst kam das Urteil nie
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(st["h"])
            st["h"] = None
            print(f"{TAG} PASSED ({len(st['res'])} Messungen, Werte in {OUT}/{AUSGABE})")
        return
    if w is None:
        return
    if ph == "warm":
        if "gesetzt" not in st:
            st["gesetzt"] = True
            st["alt"][SCHATTEN_CVAR] = unreal.SystemLibrary.get_console_variable_string_value(SCHATTEN_CVAR)
            if DIAGNOSE:
                st["alt"][MIPBIAS_CVAR] = unreal.SystemLibrary.get_console_variable_string_value(MIPBIAS_CVAR)
                st["alt"][GPUCSV_CVAR] = unreal.SystemLibrary.get_console_variable_string_value(GPUCSV_CVAR)
                st["alt"][LODBIAS_CVAR] = unreal.SystemLibrary.get_console_variable_string_value(LODBIAS_CVAR)
                unreal.SystemLibrary.execute_console_command(w, f"{GPUCSV_CVAR} 1")
            for k in CVARS:   # alten Wert merken, am Ende zurücksetzen
                st["alt"][k] = unreal.SystemLibrary.get_console_variable_string_value(k)
                unreal.SystemLibrary.execute_console_command(w, f"{k} {SETZE[k]}")
            n = sum(c.get_instance_count() for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "Waldtest")
                    for k in (unreal.HierarchicalInstancedStaticMeshComponent, unreal.InstancedSkinnedMeshComponent) for c in a.get_components_by_class(k))
            print(f"{TAG} gestartet: Baum-Instanzen in der Spielwelt: {n}, Bildbremsen gelöst (vorher {st['alt']})")
        if st["t"] > 8.0:   # Start/Shader/Streaming erst beruhigen lassen
            i, v, ort = schritt()
            vorbereiten(w, i, v)
            stelle(i, ort)
            st.update(phase="einschwingen", t0=st["t"], dts=[], uhr=[])
        return
    wdt = unreal.GameplayStatics.get_world_delta_seconds(w)
    if ph == "einschwingen":
        st["dts"].append(wdt)
        if len(st["dts"]) > 60:
            st["dts"].pop(0)
        vergangen = st["t"] - st["t0"]
        ruhig = len(st["dts"]) >= 30 and max(st["dts"]) < 0.1   # keine Aussetzer in den letzten Bildern
        if vergangen >= EINSCHWING_MAX or (vergangen >= EINSCHWING_MIN and ruhig):
            st.update(phase="messen", t0=st["t"], dts=[], uhr=[], eingeschwungen_s=vergangen)
            if DIAGNOSE:
                unreal.SystemLibrary.execute_console_command(w, "csvprofile start")
                st["csv_start"] = time.time()   # die CSV-Datei heißt Profile(<Startzeit>).csv -> Zuordnung in "auswerten"
    elif ph == "messen":
        st["dts"].append(wdt)
        st["uhr"].append(dt)
        if st["t"] - st["t0"] >= MESS_S:
            if DIAGNOSE:
                unreal.SystemLibrary.execute_console_command(w, "csvprofile stop")
            i, var, ort = schritt()
            name, kurz, _ = ARTEN[i]
            ortname = "rand" if ort == 0 else "mitte"
            dateiname = (f"{'schatten' if SCHATTENWEITE else 'wind' if WIND else 'diag'}_{st['k']:02d}_{kurz}_{var or 'grund'}_{ortname}" if DIAGNOSE else f"{kurz}_{var}_{ortname}" if var
                         else f"{kurz}_{ETIKETT}_{ortname}" if NUR_BUCHE else f"{kurz}_{ortname}")
            mean, p95, worst, fps = bilder(st["dts"])
            p = unreal.GameplayStatics.get_player_pawn(w, 0).get_actor_location()
            mb, gesamt = gpu_mb()
            r = {"art": name, "variante": var, "ort": ortname, "bilder": len(st["dts"]), "mittel_ms": round(mean, 2), "p95_ms": round(p95, 2),
                 "schlechtestes_ms": round(worst, 1), "schlechtestes_uhr_ms": round(max(st["uhr"]) * 1000, 1), "fps": round(fps, 1),
                 "eingeschwungen_s": round(st["eingeschwungen_s"], 1), "grafikspeicher_mb": mb, "grafikspeicher_gesamt_mb": gesamt,
                 "spieler": [round(p.x), round(p.y), round(p.z)], **({"csv_start": st["csv_start"], "bild": dateiname} if DIAGNOSE else {})}
            st["res"].append(r)
            print(f"{TAG} {name} {var or ''} {ortname}: {r['bilder']} Bilder, Mittel {mean:.2f} ms ({fps:.0f} fps), 95 % {p95:.2f} ms, schlechtestes {worst:.1f} ms, "
                  f"Grafikspeicher {mb} von {gesamt} MB, eingeschwungen nach {r['eingeschwungen_s']} s, Spieler {r['spieler']}")
            unreal.SystemLibrary.execute_console_command(w, f'HighResShot 1280x720 filename="{OUT}/{dateiname}.png"')
            st.update(phase="bild", t0=st["t"])
    elif ph == "bild" and st["t"] - st["t0"] >= 2.0 and SCHATTENWEITE and schritt()[2] == 1 and ARTEN[schritt()[0]][1] == "eiche" and "nah" not in st:
        # Nahbilder unter den Eichen (Mitte, Blick 35 Grad nach unten auf die Schatten am Boden), zwei Bilder im Abstand von 0,5 s
        st["nah"] = 0
        unreal.GameplayStatics.get_player_pawn(w, 0).get_controller().set_control_rotation(R(roll=0, pitch=-35, yaw=0))
        st.update(phase="nah", t0=st["t"])
    elif ph == "nah":
        if st["nah"] < 2 and st["t"] - st["t0"] >= (3.0 if st["nah"] == 0 else 0.5):
            unreal.SystemLibrary.execute_console_command(w, f'HighResShot 1280x720 filename="{OUT}/schatten_nah_{schritt()[1]}_{"ab"[st["nah"]]}.png"')
            st["nah"] += 1
            st["t0"] = st["t"]
        elif st["nah"] >= 2 and st["t"] - st["t0"] >= 2.0:
            st["phase"] = "bild"
            st["t0"] = st["t"] - 2.0
            st["nah"] = 99   # erledigt für diesen Schritt
    elif ph == "bild" and st["t"] - st["t0"] >= 2.0:   # Bild fertig schreiben lassen, dann weiter
        st.pop("nah", None)
        st["k"] += 1
        if st["k"] >= 2 * len(PLAN):
            st.update(phase="aus", t0=st["t"])
        else:
            i, v, ort = schritt()
            if ort == 0:
                vorbereiten(w, i, v)
            stelle(i, ort)
            st.update(phase="einschwingen", t0=st["t"], dts=[], uhr=[])
    elif ph == "aus" and st["t"] - st["t0"] >= 1.0:
        os.makedirs(OUT, exist_ok=True)
        json.dump({"ergebnisse": st["res"]}, open(f"{OUT}/{AUSGABE}", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        st["phase"] = "fertig"
        for k, v in st["alt"].items():
            unreal.SystemLibrary.execute_console_command(w, f"{k} {v}")
        les.editor_request_end_play()


def messen():
    if les.is_in_play_in_editor():
        raise RuntimeError(f"{TAG}: Play läuft schon")
    cur = les.get_current_level().get_outermost().get_name()
    if cur != MAP:
        raise RuntimeError(f"{TAG}: offene Karte ist {cur}, nicht {MAP} – erst die Waldtest-Karte öffnen")
    os.makedirs(OUT, exist_ok=True)
    # Flächen, die nicht auf der Karte stehen (Alternativen übersprungen oder entfernt), nicht messen
    da = {a.get_actor_label() for a in eas.get_all_level_actors()}
    PLAN[:] = [(i, v) for i, v in PLAN if ARTEN[i][1] == "leer" or f"Wald_{ARTEN[i][1]}" in da]
    print(f"{TAG} Plan: {len(PLAN)} Einträge = {2 * len(PLAN)} Messschritte")
    les.editor_request_begin_play()
    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")


def auswerten():
    """Diagnose: je Messschritt die CSV-Datei des Profilers (Name = Startzeit) suchen, Mittel je Grafik-Arbeitsschritt (Spalten GPU/...) und
    Gesamtzeiten (GPUTime, RenderThreadTime, GameThreadTime) in messung_diagnose.json bzw. messung_wind.json eintragen und als Zeilen ausgeben."""
    import csv
    import datetime
    pfad = f"{OUT}/{AUSGABE}"   # "auswerten diagnose" bzw. "auswerten wind"
    daten = json.load(open(pfad, encoding="utf-8"))
    dateien = {}
    for f in os.listdir(CSV_DIR):
        try:
            dateien[f] = datetime.datetime.strptime(f[len("Profile("):-len(").csv")], "%Y%m%d_%H%M%S").timestamp()
        except ValueError:
            pass
    for r in daten["ergebnisse"]:
        f = min(dateien, key=lambda k: abs(dateien[k] - r["csv_start"]), default=None)
        if f is None or abs(dateien[f] - r["csv_start"]) > 3:
            print(f"{TAG} keine CSV-Datei für {r['bild']}")
            continue
        zeilen = list(csv.reader(open(f"{CSV_DIR}/{f}", encoding="utf-8", errors="replace")))
        kopf = zeilen[0]
        werte = [z for z in zeilen[1:] if len(z) == len(kopf) and z[0] != kopf[0]]   # wiederholte Kopfzeilen (manche CSV-Dateien) überspringen

        def mittel(spalte):
            v = [float(z[spalte]) for z in werte if z[spalte] not in ("", None)]
            return sum(v) / len(v) if v else 0.0
        alle = {k: mittel(i) for i, k in enumerate(kopf) if k.startswith("GPU/") or k in ("GPUTime", "RenderThreadTime", "GameThreadTime", "FrameTime")}
        r["csv"] = f
        r["zeiten_ms"] = {k: round(alle.get(k, 0.0), 2) for k in ("FrameTime", "GPUTime", "RenderThreadTime", "GameThreadTime")}
        r["gpu_ms"] = {k[4:]: round(v, 2) for k, v in sorted(alle.items(), key=lambda kv: -kv[1]) if k.startswith("GPU/") and v >= 0.05}
        print(f"{TAG} {r['bild']}: Bild {r['mittel_ms']} ms, Grafikkarte {r['zeiten_ms']['GPUTime']} ms, Render {r['zeiten_ms']['RenderThreadTime']} ms, "
              f"Spiel {r['zeiten_ms']['GameThreadTime']} ms | " + ", ".join(f"{k} {v}" for k, v in list(r["gpu_ms"].items())[:8]))
    json.dump(daten, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{TAG} Auswertung PASSED ({pfad})")


def nahbild():
    """Editor-Nahbild (ohne Play, 16.10.) der Buche Forest_05 am Westrand der Buchen-Fläche: Kamera 9 m davor auf Augenhöhe, Wind angehalten
    (Setter ohne Modify -> Karte bleibt unverändert, danach zurück auf 0). Wartet 12 s / 150 Bilder, bis Lumen ruhig ist. Bild: OUT/buche_nah_<Etikett>.png"""
    if les.get_current_level().get_outermost().get_name() != MAP:
        raise RuntimeError(f"{TAG}: erst {MAP} öffnen")
    wald = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Wald_buche")
    comps = [c for c in wald.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent) if c.static_mesh]
    c05 = next(c for c in comps if c.static_mesh.get_name().startswith("SM_EuropeanBeech_Forest_05"))
    baum = min((c05.get_instance_transform(i, True).translation for i in range(c05.get_instance_count())), key=lambda t: t.x + abs(t.y - MITTE[3][1]) * 0.5)
    cam, ziel = baum + V(-900, 0, 170), baum + V(0, 0, 450)
    d = ziel - cam
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(cam, R(roll=0, pitch=math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), yaw=0))
    for c in comps:
        c.set_world_position_offset_disable_distance(1)
    datei = f"{OUT}/buche_nah_{ETIKETT}.png"
    z = {"t": 0.0, "n": 0, "schuss": False}

    def takt(dt):
        z["t"] += dt
        z["n"] += 1
        if not z["schuss"] and z["t"] > 12.0 and z["n"] > 150:
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, datei)
            z.update(schuss=True, t=0.0)
        elif z["schuss"] and z["t"] > 3.0:
            unreal.unregister_slate_post_tick_callback(z["h"])
            for c in comps:
                c.set_world_position_offset_disable_distance(0)
            print(f"{TAG} Nahbild {datei} PASSED (Baum bei {baum}, {z['n']} Bilder)")
    z["h"] = unreal.register_slate_post_tick_callback(takt)
    print(f"{TAG} Nahbild gestartet, Baum bei {baum}")


if TEIL == "bauen":
    bauen()   # kein Play-Test hier: im Commandlet stürzt is_in_play_in_editor ab; new_level lehnt Play selbst ab
elif TEIL == "messen":   # "messen" = alle Arten (zweite), "messen varianten" = Eiche/Buche mit Hebeln (dritte), "messen buche vorher|nachher" (vierte)
    messen()
elif TEIL == "nahbild":   # "nahbild vorher|nachher": Editor-Nahbild einer Buche (ohne Play)
    nahbild()
elif TEIL == "ergaenzen":   # Diagnose 16.10.: fehlende Flächen (neue Arten) in die vorhandene Karte setzen, Boden verlängern, speichern
    if les.get_current_level().get_outermost().get_name() != MAP:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError(f"{TAG}: ungespeicherte Karten – erst speichern, dann ergaenzen")
        unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    da = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    for i, (name, kurz, pfade) in enumerate(ARTEN):
        if pfade and f"Wald_{kurz}" not in da:
            baue_flaeche(name, kurz, pfade, MITTE[i][0], MITTE[i][1], 1000 + i)
    da["Boden"].set_actor_location(V(0, MITTE[-1][1] / 2, -50), False, False)
    da["Boden"].set_actor_scale3d(V(1000, (MITTE[-1][1] + 80000) / 100, 1))
    les.save_current_level()
    print(f"{TAG} Karte ergänzt und gespeichert PASSED")
elif TEIL == "auswerten":   # nach "messen diagnose": Grafik-Arbeitsschritte aus den CSV-Dateien des Profilers eintragen
    auswerten()
elif TEIL == "belichtung":   # nur feste Belichtung in die offene Waldtest-Karte setzen und speichern (ohne Neubau der Bäume)
    if les.get_current_level().get_outermost().get_name() != MAP:
        raise RuntimeError(f"{TAG}: erst {MAP} öffnen")
    feste_belichtung()
    les.save_current_level()
    print(f"{TAG} feste Belichtung {BELICHTUNG} gesetzt und gespeichert PASSED")
else:
    raise RuntimeError(f"{TAG}: Teil '{TEIL}' unbekannt (bauen | messen | nahbild | belichtung | auswerten)")
