"""Wasser-Plugins (29.10., S7even: „wir benutzen das ab jetzt“): setzt auf L_AshTests_V2 das sichtbare Wasser aus den Plugins.
  Ash_Fluss      Riverology-Fluss (BP_Riverology) im Flussbett aus testkarte_v2/landschaft.py, fließt nach Osten ins Meer
  Ash_Meer       Oceanology-Meer (BP_OceanologyInfiniteOcean, Unendlich aus), Westkante unter dem Strand bei x 165 m
  Ash_Meer_West, _Nord, _Sued  02.11. dieselbe Fläche ringsum (Landschaft von S7even vergrößert), ohne Überlappung, Kanten unter trockenem Land
  Ash_Badeteich  Oceanology-See (BP_OceanologyLake) im Badeteich; die alte ESRPG-Fläche AshWater_Test_Optik wird ausgeblendet
Wasserspiegel überall −0,5 m. Unterwasser-Bild: Meer und See bringen es selbst mit (Box + Postprozess am Actor); beim Fluss
wird die Postprozess-Box des Blueprints über das ganze Flussbett gezogen. Spielregeln (Schwimmen, Luft, Trinken, Nässe …) setzt
danach Tools/build_water_volumes.py /Game/Ash/Dev/Maps/L_AshTests_V2.
Wiederholbar (ersetzt die drei Actors). Speichert nur die Karte.
Aufruf: ue_remote.py G:/Game/Tools/wasser_plugins.py   (Editor offen, kein Play, V2 offen)   → Log ASH-WASSERPLUGINS"""
import math
import unreal

TAG = "ASH-WASSERPLUGINS"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
SPIEGEL = -50.0                                  # cm, wie Teich und landschaft.py
# Flusslauf wie testkarte_v2/landschaft.py (FLUSS_X0, fluss_y) – ändert sich dort etwas, hier nachziehen
FLUSS_X0, FLUSS_X1 = -240.0, 144.0               # m; Anfang an der Ostkante des Westmeers, Ende an der Westkante des Ostmeers (sonst liegen zwei Flächen übereinander)
def fluss_y(x): return 138 + 5 * math.sin(2 * math.pi * (x + 170) / 120)
FLUSS_BREITE = 18.0                              # m sichtbare Fläche; der Spiegel trifft das Ufer bei 16 m, der Rand liegt unter der Landschaft
RIVER_MESH_W = 1.024                             # m Breite von SM_Classic bei Maßstab 1
# Meer: Oceanology legt das Gitter als Quadrat um die auf die Kachelgröße eingerastete Actor-Lage, halbe Kante = Kachelgröße ×
# Kachelzahl (OceanologyWaterMeshComponent::RebuildWaterMesh). Standard 24 m × 64 = 1536 m; Westkante 144 m liegt auf trockenem
# Land (Strand beginnt bei 160 m) und ist damit unsichtbar, die Mitte 1680 m ist ein Vielfaches von 24 m.
MEER_KACHEL, MEER_KACHELN, MEER_WEST = 2400.0, 64, 144.0
# Name, Mitte x, y (m, Vielfache von 24 m) und Kacheln x, y. West x −1536..−240, Nord x −240..144 und y −1536..−336, Süd y 240..1536; alle Innenkanten auf trockenem Land (landschaft.py RAND_BREITE)
MEER_RING = [("West", -888.0, 0.0, 27, 64), ("Nord", -48.0, -936.0, 8, 25), ("Sued", -48.0, 888.0, 8, 27)]
TEICH = (-28.0, 82.0)                            # m Mitte des Badeteichs (umzug.json, Raum wasser)
TEICH_KACHEL, TEICH_KACHELN = 200.0, 11            # halbe Kante 22 m (Ufer bei 21 m, Ecken unter der Landschaft); Mitte rastet auf 2 m

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
log = lambda t: unreal.log(f"{TAG} {t}")
if les.is_in_play_in_editor() or not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: Play läuft oder falsche Karte ({world.get_path_name()})")
W = unreal.SplineCoordinateSpace.WORLD

for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("Ash_Fluss", "Ash_Meer", "Ash_Badeteich") or a.get_actor_label().startswith("Ash_Meer_"):
        eas.destroy_actor(a)


def spawn(path, label, loc):
    a = eas.spawn_actor_from_object(unreal.load_asset(path), loc, unreal.Rotator())
    a.set_actor_label(label)
    a.set_folder_path("Ash/Wasser")
    a.set_editor_property("is_spatially_loaded", False)      # Spielregeln-Volumen sind auch immer geladen
    return a


def neu_bauen(a):
    # Python kennt kein RerunConstructionScripts; set_actor_transform des Editor-Subsystems lässt es laufen (29.10. gemessen:
    # Eigenschaft neu setzen oder Spline-Kurven neu setzen reichten bei Riverology nicht)
    eas.set_actor_transform(a, a.get_actor_transform())


def quad(a, tile, tiles, fern=None, tiles_y=None):
    qs = a.get_editor_property("quad_tree_settings")
    qs.set_editor_property("tile_size", tile)
    qs.set_editor_property("extent_in_tiles", unreal.IntPoint(tiles, tiles_y or tiles))
    # Fernring um das Gitter (bUseFarMesh, 2 km): Standard 10 cm unter dem Spiegel, lag damit im Flussbett und stach fleckig durch
    # den Riverology-Fluss (29.10.). fern=None schaltet ihn ab, sonst Versatz in cm unter den tiefsten Landschaftspunkt
    qs.set_editor_property("use_far_mesh", fern is not None)
    if fern is not None:
        qs.set_editor_property("far_distance_mesh_height_offset", fern)
    a.set_editor_property("quad_tree_settings", qs)


def fertig(a):
    neu_bauen(a)
    a.reload_settings()                                       # Oceanology: Gitter und Materialien neu aufbauen


# ---------------------------------------------------------------- Fluss
fluss = spawn("/Riverology_Plugin/Advanced/Blueprints/BP_Riverology", "Ash_Fluss", unreal.Vector(FLUSS_X0 * 100, fluss_y(FLUSS_X0) * 100, SPIEGEL))
# 30.10.: eigener Auftrieb von Riverology aus (trieb Gegenstände mit 4 m/s davon); Gegenstände treiben über AC_AshFloat wie in Meer und See
fluss.set_editor_property("Enable Buoyancy", False)
sp = fluss.get_component_by_class(unreal.SplineComponent)
sp.clear_spline_points(False)
x = FLUSS_X0
while x <= FLUSS_X1 + 0.01:
    sp.add_spline_point(unreal.Vector(x * 100, fluss_y(x) * 100, SPIEGEL), W, False)
    x += 10.0
for i in range(sp.get_number_of_spline_points()):
    sp.set_scale_at_spline_point(i, unreal.Vector(8.0, FLUSS_BREITE / RIVER_MESH_W, 8.0), False)
sp.update_spline()
# Unterwasser-Nebel: Riverology-Standard ist trüb oliv (Fog 0,005, blind nach gut 1 m). Ash-Wassertyp „Fluss“ = klar, grünlich,
# etwa 12 m Sicht (water_presets.py) -> dünner und blaugrün. Feldnamen der Blueprint-Struktur tragen Kennungen, darum per Text.
uw = fluss.get_editor_property("Underwater")
txt = uw.export_text()
for feld, wert in (("Fog", "0.001200"), ("FogScatterColor", "(R=0.060000,G=0.220000,B=0.200000,A=0.500000)"),
                   ("FogAmbientColor", "(R=0.030000,G=0.120000,B=0.100000,A=0.500000)"), ("BandColor", "(R=0.030000,G=0.120000,B=0.100000,A=0.500000)")):
    k = next(t for t in txt.strip("()").split(",") if t.startswith(feld + "_"))  # Farben enthalten Kommas: nur den Feldnamen suchen
    name = k.split("=")[0]
    i = txt.index(name + "=") + len(name) + 1
    j = txt.index(")", i) + 1 if txt[i] == "(" else (txt.find(",", i) if txt.find(",", i) > 0 else len(txt) - 1)
    txt = txt[:i] + wert + txt[j:]
uw.import_text(txt)
fluss.set_editor_property("Underwater", uw)
# Distanzfeld-Masken aus: im nur 2,5 m tiefen Bett zeichnete das grobe globale Distanzfeld scharfe dunkle Kleckse aufs Wasser (29.10.)
df = fluss.get_editor_property("DistanceField")
df.import_text(df.export_text().replace("=True", "=False", 1))   # erstes Feld ist DistanceFields
fluss.set_editor_property("DistanceField", df)
# Wasserfarbe: Absorption ist eine Sichtweite je Farbkanal (größer = klarer). Standard (200, 250, 180) wirkte im flachen Schlammbett
# fast schwarz und stieß an der Mündung hart aufs türkise Flachwasser des Meeres (29.10.); klarer und blaugrün wie dort
sl = fluss.get_editor_property("Surface_Light")
txt = sl.export_text()
k = next(t for t in txt.strip("()").split(",") if t.startswith("Absorption_")).split("=")[0]
i = txt.index(k + "=") + len(k) + 1
txt = txt[:i] + "(R=150.000000,G=420.000000,B=380.000000,A=1.000000)" + txt[txt.index(")", i) + 1:]
sl.import_text(txt)
fluss.set_editor_property("Surface_Light", sl)
neu_bauen(fluss)
# Unterwasser-Postprozess des Blueprints: Box über das ganze Bett, Oberkante = Spiegel
box = next(c for c in fluss.get_components_by_class(unreal.BoxComponent) if "Post" in c.get_name())
tief = 600.0
box.set_world_location(unreal.Vector((FLUSS_X0 + FLUSS_X1) / 2 * 100, 138 * 100, SPIEGEL - tief / 2), False, False)
box.set_box_extent(unreal.Vector((FLUSS_X1 - FLUSS_X0) / 2 * 100, (5 + FLUSS_BREITE / 2 + 2) * 100, tief / 2), True)
n_mesh = len(fluss.get_components_by_class(unreal.SplineMeshComponent))
if n_mesh < (FLUSS_X1 - FLUSS_X0) / 20:
    raise RuntimeError(f"{TAG}: Fluss hat nur {n_mesh} Flächenstücke – Construction Script lief nicht neu")
log(f"Fluss: {sp.get_number_of_spline_points()} Punkte, {sp.get_spline_length() / 100:.0f} m, {n_mesh} Flächenstücke, Unterwasser-Box {box.get_scaled_box_extent()}")

# ---------------------------------------------------------------- Meer (begrenzt)
meer = spawn("/Oceanology_Plugin/Design/Ocean/Blueprints/Ocean/BP_OceanologyInfiniteOcean", "Ash_Meer", unreal.Vector(MEER_WEST * 100 + MEER_KACHEL * MEER_KACHELN, 0.0, SPIEGEL))
quad(meer, MEER_KACHEL, MEER_KACHELN, fern=-950.0)        # Fernring auf −10 m: unter Meeresboden (−8 m), nur noch als Horizont
meer.set_editor_property("preset", unreal.load_asset("/Oceanology_Plugin/Presets/Beaufort/02_Beaufort_LightBreeze"))
inf = meer.get_editor_property("infinite_component")
for p in ("enable_infinity", "enable_infinity_in_editor", "enable_infinity_in_game"):
    inf.set_editor_property(p, False)
fertig(meer)
m = meer.get_actor_location()
if abs(m.x % MEER_KACHEL) > 1.0 or abs(m.y % MEER_KACHEL) > 1.0:
    raise RuntimeError(f"{TAG}: Meeres-Mitte {m} liegt nicht auf dem {MEER_KACHEL / 100:.0f}-m-Raster – Westkante wäre verschoben")
h = MEER_KACHEL * MEER_KACHELN / 100
log(f"Meer: Fläche x {m.x / 100 - h:.0f}..{m.x / 100 + h:.0f} m, y {m.y / 100 - h:.0f}..{m.y / 100 + h:.0f} m, Spiegel {m.z / 100:.2f} m")
# Unterwasser-Box des Meeres (Oceanology setzt sie nur im Konstruktor: 1600 m Kante um die Mitte) an die Küste schieben, sonst
# fehlt das Unterwasser-Bild in Strandnähe; bei unendlichem Meer liefe sie mit, hier steht sie fest
mb = meer.get_component_by_class(unreal.BoxComponent)
mb.set_world_location(unreal.Vector(MEER_WEST * 100 + mb.get_scaled_box_extent().x, m.y, mb.get_world_location().z), False, False)
# Oceanology schaltet die Box ohne Kollision; der begrenzte Postprozess prüft „Kamera in der Box“ über die Physik und fand so nie
# etwas: im Spiel kein Unterwasser-Bild (29.10.). Nur Abfrage, alle Kanäle ignoriert – hält nichts auf, löst nichts aus
mb.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
mb.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
o = mb.get_world_location(); e = mb.get_scaled_box_extent()
log(f"Meer: Unterwasser-Box x {(o.x - e.x) / 100:.0f}..{(o.x + e.x) / 100:.0f} m")

# 02.11. ringsum dieselbe Fläche, ohne Fernring: Der läge sonst hier sichtbar auf −10 m (S7even: „Meer unterschiedlich hoch“)
for name, cx, cy, tx, ty in MEER_RING:
    r = spawn("/Oceanology_Plugin/Design/Ocean/Blueprints/Ocean/BP_OceanologyInfiniteOcean", f"Ash_Meer_{name}", unreal.Vector(cx * 100, cy * 100, SPIEGEL))
    quad(r, MEER_KACHEL, tx, tiles_y=ty)
    r.set_editor_property("preset", unreal.load_asset("/Oceanology_Plugin/Presets/Beaufort/02_Beaufort_LightBreeze"))
    inf = r.get_editor_property("infinite_component")
    for p in ("enable_infinity", "enable_infinity_in_editor", "enable_infinity_in_game"):
        inf.set_editor_property(p, False)
    # Nässe-Decal DLWetness: ±1000 m um die Actor-Mitte, reichte bis über das Dorf und machte es nass (02.11. gemessen)
    # Das Preset setzt EnableWetness bei jedem Laden neu, darum aus seinen Gruppen nehmen
    gruppen = r.get_editor_property("preset_inclusion_groups")
    gruppen.remove("EnableWetness")
    r.set_editor_property("preset_inclusion_groups", gruppen)
    r.set_editor_property("enable_wetness", False)
    fertig(r)
    b = r.get_component_by_class(unreal.BoxComponent)
    b.set_world_location(unreal.Vector(cx * 100, cy * 100, b.get_world_location().z), False, False)
    b.set_box_extent(unreal.Vector(tx * MEER_KACHEL, ty * MEER_KACHEL, b.get_unscaled_box_extent().z), True)
    b.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
    b.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    log(f"Meer {name}: x {cx - tx * 24:.0f}..{cx + tx * 24:.0f} m, y {cy - ty * 24:.0f}..{cy + ty * 24:.0f} m")

# ---------------------------------------------------------------- Badeteich als Oceanology-See
see = spawn("/Oceanology_Plugin/Design/Lake/Blueprints/Lake/BP_OceanologyLake", "Ash_Badeteich", unreal.Vector(TEICH[0] * 100, TEICH[1] * 100, SPIEGEL))
see.set_editor_property("preset", unreal.load_asset("/Oceanology_Plugin/Presets/Lake/TestLakePreset"))
quad(see, TEICH_KACHEL, TEICH_KACHELN)
fertig(see)
sb = see.get_component_by_class(unreal.BoxComponent)         # Unterwasser-Box: Standard 20 m Kante, Teich ist 44 m
e = sb.get_unscaled_box_extent()
sb.set_box_extent(unreal.Vector(TEICH_KACHEL * TEICH_KACHELN, TEICH_KACHEL * TEICH_KACHELN, e.z), True)
# Lichtflecken-Decal (32 cm × 30 = 19 m Kante) und Nebel-Würfel (50 cm × 20) waren kleiner als der Teich: unter Wasser sah man ihre
# Kante als Wand im Wasser (29.10.). Auf die Unterwasser-Box ziehen
for c in see.get_components_by_class(unreal.SceneComponent):
    halb = {"Caustics": 32.0, "VolumetricFogMesh": 50.0}.get(c.get_name())
    if halb:
        s3 = c.get_editor_property("relative_scale3d")
        c.set_editor_property("relative_scale3d", unreal.Vector(TEICH_KACHEL * TEICH_KACHELN / halb, TEICH_KACHEL * TEICH_KACHELN / halb, s3.z))
log(f"See: Fläche {2 * TEICH_KACHEL * TEICH_KACHELN / 100:.0f} m im Quadrat um ({TEICH[0]:.0f}, {TEICH[1]:.0f}) m")
alt = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "AshWater_Test_Optik"), None)
if alt:
    alt.set_actor_hidden_in_game(True)
    alt.set_is_temporarily_hidden_in_editor(True)
    for c in alt.get_components_by_class(unreal.SceneComponent):    # auch das ESRPG-Lichtflecken-Decal (kein Primitive)
        c.set_visibility(False)
    log("alte Teich-Fläche AshWater_Test_Optik ausgeblendet")
teich_wasser = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "AshWater_Test"), None)
if teich_wasser:                                              # Spielregeln-Fläche des Teichs: Unterwasser-Bild jetzt vom See
    teich_wasser.set_editor_property("bPluginUnderwater", True)
    log("AshWater_Test: Unterwasser-Bild vom Plugin")

log(f"PASSED gespeichert={les.save_current_level()}")
