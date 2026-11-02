"""Spielwasser am Fluss (Plan docs/superpowers/plans/2026-10-04-wasser.md, Spec §6): setzt entlang der sichtbaren Fluss-Spline
(Ash_Fluss, Water-Plugin) Paare aus Physics Volume (Water Volume) und BP_AshWaterVolume (Fläche vom Objekttyp Water für Luft/Platscher/Trinken; sichtbar ist das Wasser von Mapbau).
Abschnitt 20 m, Überlappung 3 m, Breite = sichtbare Wasserbreite (höchstens 20 m), Oberkante = Wasserspiegel (Spline-Z),
Quader ums Gefälle geneigt. Liest die Spline nur – Fluss, Schilf und Teich bleiben unberührt.
Das Unterwasser-Bild hängt seit 05.10. an der Kamera des Spielers (AC_AshWater); alte <Label>_PP-Volumes entfernt ein neuer Lauf.
Ohne Strecke (ganzer Fluss) wird auch der Teich gesetzt: Paar AshWater_Teich über der Fläche Ash_Teich (bleibt unberührt).
Mehrfach ausführbar: entfernt vorher alle Actors mit Label AshWater_Fluss_* (und AshWater_Teich*). Speichert die Karte.
Mit Strecke werden nur deren Abschnitte ersetzt. Liegen alte Wasser-Actors in entladenen Zellen, bricht der Lauf ab (erst alles laden).
Aufruf: ue_remote.py "G:/Game/Tools/build_water_volumes.py [Karte] [von_m bis_m] [--dry]" --project Ash   (Editor offen, kein Play; --dry = nur melden)
Ändert Mapbau den Fluss: neu ausführen, danach Tools/check_water_volumes.py.
29.10. Wasser-Plugins: Ash_Fluss darf auch ein Riverology-Fluss sein (Spline des Actors, Breite aus dem Spline-Maßstab, feste
Tiefe RIVEROLOGY_DEPTH); ein Oceanology-Meer Ash_Meer bekommt ein großes Paar (Typ Meer, über seiner Unterwasser-Box) und einen
unsichtbaren Meeresboden AshWater_Meer_Boden. Plugin-Wasser zeigt sein eigenes Unterwasser-Bild (bPluginUnderwater)."""
import math
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import water_presets

TAG = "ASH-WATERBUILD"
DRY = "--dry" in sys.argv                                           # nur melden, was entfernt und gesetzt würde
ARGS = [a for a in sys.argv[1:] if a != "--dry"]
MAP = ARGS[0] if ARGS else "/Game/Ash/Dev/Maps/L_AshValley_Alt"
RANGE = (float(ARGS[1]) * 100.0, float(ARGS[2]) * 100.0) if len(ARGS) > 2 else None
if RANGE:   # Review 05.10.: Abschnitte sind verschieden lang (seg_end), Nummer != Meter/20 -> Teilbereich traefe falsche Actors
    raise RuntimeError("Teilbereich [von bis] geht seit den angepassten Abschnittslaengen nicht mehr - ganzen Fluss neu setzen (ohne von/bis)")
SEG, OVER, MAX_WIDTH, EXTRA_DEPTH = 2000.0, 300.0, 2000.0, 50.0     # cm
SWIM_SINK = 12.0     # cm: Physics Volume endet so weit unter dem Spiegel -> Figur liegt beim Schwimmen tiefer im Wasser (05.10.)
FLUID_FRICTION = 12.0   # S7even 15.10. „Auftrieb sehr stark“: Reibung bremst das Aufsteigen (bewegung_setup.py wasser_reibung)
W = unreal.SplineCoordinateSpace.WORLD
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")

acts = eas.get_all_level_actors()
river = next((a for a in acts if a.get_actor_label() == "Ash_Fluss"), None)
if river is None:
    raise RuntimeError(f"{TAG}: Ash_Fluss nicht gefunden")
PLUGIN = not isinstance(river, unreal.WaterBodyRiver)                 # Riverology (29.10.)
RIVEROLOGY_DEPTH = 300.0                                             # cm, Bett der Testkarte V2 (landschaft.py: −3 m unter 0, Spiegel −0,5 m)
RIVER_MESH_W = 102.4                                                 # cm Breite der Riverology-Fläche bei Maßstab 1
if PLUGIN:
    sp = river.get_component_by_class(unreal.SplineComponent)
    comp = None
else:
    sp = river.get_water_spline()
    comp = river.get_water_body_component()
length = sp.get_spline_length()
s0, s1 = RANGE if RANGE else (0.0, length)
s1 = min(s1, length)


# Nur speichern, was dieser Lauf geändert hat (auch gelöschte Actors): Pakete, die schon vorher ungespeichert waren (S7evens
# offene Änderungen), bleiben offen (Review 05.10.)
DIRTY_BEFORE = set(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())


def save_if_clean():
    mine = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() not in DIRTY_BEFORE]
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(mine, True) if mine else True
    return f"gespeichert {ok}: {len(mine)} eigene Pakete, offen gelassen {len(DIRTY_BEFORE)}"

def mine(label):
    """Gehört der Actor zu dem, was dieser Lauf neu setzt? Mit Strecke nur deren Abschnitte, sonst ganzer Fluss + Teich."""
    if label.startswith(("AshWater_Teich", "AshWater_See_", "AshWater_Meer")):
        return RANGE is None
    if not label.startswith("AshWater_Fluss_"):
        return False
    if RANGE is None:
        return True
    num = label[len("AshWater_Fluss_"):][:3]
    return num.isdigit() and int(s0 // SEG) <= int(num) < int(s0 // SEG) + math.ceil((s1 - s0) / SEG)


old = [a for a in acts if mine(a.get_actor_label())]
# Actors in entladenen Zellen sieht der Editor nicht: sie blieben stehen und bekämen Doppelgänger -> vorher alles laden
loaded = {a.get_actor_label() for a in acts}
try:
    hidden = sorted(l for l in (str(d.get_editor_property("label")) for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()) if mine(l) and l not in loaded)
except Exception as e:
    print(f"{TAG} World-Partition-Einträge nicht lesbar: {e}")
    hidden = []
if hidden:
    msg = f"{len(hidden)} alte Wasser-Actors liegen in entladenen Zellen ({hidden[0]} … {hidden[-1]}) – erst die ganze Karte laden (World Partition: alles markieren, Load Region)"
    if not DRY:
        raise RuntimeError(f"{TAG}: {msg}")
    print(f"{TAG} würde abbrechen: {msg}")
if DRY:
    print(f"{TAG} Probelauf: würde {len(old)} alte Actors entfernen und {math.ceil((s1 - s0) / SEG)} Paare setzen ({s0 / 100:.0f}..{s1 / 100:.0f} m), auf der Karte sind {sum(1 for l in loaded if l.startswith('AshWater_'))} Wasser-Actors geladen")
    raise SystemExit(0)
for a in old:
    eas.destroy_actor(a)
water_cls = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume")


def pair(label, mid, rot, size_x, size_y, depth, water_type, quality, folder, plugin=False):
    """Physics Volume + Wasser-Blueprint; mid = Mitte der Oberseite (Wasserspiegel)."""
    up = unreal.MathLibrary.get_up_vector(rot)
    scale = unreal.Vector(size_x / 200, size_y / 200, depth / 200)
    pv = eas.spawn_actor_from_class(unreal.PhysicsVolume, mid - up * (SWIM_SINK + depth / 2), rot)
    pv.set_actor_scale3d(scale)
    pv.set_editor_property("water_volume", True)
    pv.set_editor_property("fluid_friction", FLUID_FRICTION)
    pv.set_editor_property("is_spatially_loaded", False)
    pv.tags = ["AshWater"]
    pv.set_actor_label(label + "_PV")
    pv.set_folder_path(folder)

    bp = eas.spawn_actor_from_object(water_cls, mid, unreal.Rotator())
    bo, be = bp.get_actor_bounds(False)                           # Größe der Fläche bei Maßstab 1, ohne Drehung
    bp.set_actor_scale3d(unreal.Vector(size_x / 2 / max(be.x, 1.0), size_y / 2 / max(be.y, 1.0), 1.0))
    bp.set_actor_rotation(rot, False)
    water_presets.apply(bp, water_type)                         # Wassertyp + Unterwasser-Aussehen (Tools/water_presets.py)
    bp.set_editor_property("WaterQuality", quality)
    bp.set_editor_property("bPluginUnderwater", plugin)
    bp.set_editor_property("is_spatially_loaded", False)
    bp.set_actor_label(label)
    bp.set_folder_path(folder)

    return pv, bp

MAX_DEV = 1.5        # cm (Toleranz von check_water_volumes.py ist 2,0; 0,5 Reserve, 05.10.: 2,0 ergab knappe 2,1-cm-Fehler): so weit darf die gerade Oberkante eines Abschnitts vom Wasserspiegel abweichen (sonst kürzer)


def seg_end(s):
    """Ganzer Fluss: Abschnitt so lang wie möglich (höchstens SEG, mind. 1 m), solange die gerade Oberkante dem Spiegel auf
    MAX_DEV folgt – an Kurven und Stromschnellen kürzer (05.10. Brushify-Tal: 20-m-Quader ließen an der Stromschnelle Lücken
    und lagen in Kurven bis 40 cm neben dem Spiegel). Mit Strecke bleiben feste 20-m-Abschnitte (Nummern = Lage)."""
    if RANGE is not None:
        return min(s + SEG, s1)
    L = SEG
    while L > 100.0:     # bis 1 m (05.10. nachts: am Einlauf in See 2 wich selbst ein 3-m-Abschnitt 10 cm ab)
        e = min(s + L, s1)
        # gleiche Endpunkte wie der spätere Quader (um OVER/2 verlängert), sonst weicht die Oberkante doch ab
        sa, sb = max(s - OVER / 2, 0.0), min(e + OVER / 2, length)
        a = sp.get_location_at_distance_along_spline(sa, W)
        b = sp.get_location_at_distance_along_spline(sb, W)
        dev = 0.0
        t = sa
        while t <= sb:
            q = sp.get_location_at_distance_along_spline(t, W)
            f = (t - sa) / max(sb - sa, 1.0)
            dev = max(dev, abs(q.z - (a.z + f * (b.z - a.z))), math.hypot(q.x - (a.x + f * (b.x - a.x)), q.y - (a.y + f * (b.y - a.y))) / 10)
            t += 50.0
        if dev <= MAX_DEV:
            return e
        L -= 100.0
    return min(s + 100.0, s1)


n = 0
s = s0
i = int(s0 // SEG)
while s < s1:
    e = seg_end(s)
    a = sp.get_location_at_distance_along_spline(max(s - OVER / 2, 0.0), W)
    b = sp.get_location_at_distance_along_spline(min(e + OVER / 2, length), W)
    key = sp.get_input_key_value_at_distance_along_spline((s + e) / 2)
    if PLUGIN:
        width = min(sp.get_scale_at_spline_input_key(key).y * RIVER_MESH_W, MAX_WIDTH)
        depth = RIVEROLOGY_DEPTH + EXTRA_DEPTH
    else:
        width = min(comp.get_river_width_at_spline_input_key(key), MAX_WIDTH)
        # Flussbett kann tiefer gegraben sein als die Wasser-Tiefe (Brushify-Tal: ChannelDepth 2,4 m ab Quelle, 05.10.)
        channel = comp.get_editor_property("curve_settings").get_editor_property("channel_depth") if comp.get_editor_property("affects_landscape") else 0.0
        depth = max(comp.get_river_depth_at_spline_input_key(key), channel) + EXTRA_DEPTH
    d = b - a
    seg_len = d.length()
    yaw = math.degrees(math.atan2(d.y, d.x))
    pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    rot = unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
    pair(f"AshWater_Fluss_{i:03d}", (a + b) * 0.5, rot, seg_len, width, depth, "Fluss", "Sauber", "Ash/Wasser/Fluss", PLUGIN)
    n += 1
    s = e
    i += 1

# ---------------------------------------------------------------- Teich (nur beim ganzen Fluss)
if RANGE is None:
    pond = next((x for x in acts if x.get_actor_label() == "Ash_Teich"), None)
    if pond is None:
        print(f"{TAG} kein Ash_Teich auf der Karte – Teich übersprungen")
    else:
        po, pe = pond.get_actor_bounds(False)
        surface = pond.get_actor_location().z                    # Fläche liegt auf Actor-Höhe (Bounds enthalten das Editor-Symbol)
        deepest = surface
        x = po.x - pe.x
        while x <= po.x + pe.x:                                   # tiefster Punkt der Mulde im 2-m-Raster
            y = po.y - pe.y
            while y <= po.y + pe.y:
                hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, surface + 100.0), unreal.Vector(x, y, surface - 3000.0),
                                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
                if hit:
                    deepest = min(deepest, hit.to_tuple()[4].z)
                y += 200.0
            x += 200.0
        depth = max(surface - deepest + 50.0, 150.0)
        pair("AshWater_Teich", unreal.Vector(po.x, po.y, surface), unreal.Rotator(), pe.x * 2, pe.y * 2, depth, "Teich", "Stehend", "Ash/Wasser")
        print(f"{TAG} Teich: {pe.x * 2 / 100:.1f} x {pe.y * 2 / 100:.1f} m, Spiegel z {surface / 100:.2f} m, tiefste Stelle {(surface - deepest) / 100:.2f} m")

# ---------------------------------------------------------------- Seen (Water-Plugin-Seen Ash_See*, nur beim ganzen Fluss)
# 05.10. Brushify-Tal: Seen sind WaterBodyLake (graben ihr Bett). Spiegel = Actor-Höhe. Ein Quader über die Bounds würde in den
# Ecken über Land/den Abfluss reichen -> Streifen von 10 m in X, je Streifen die Breite der Uferlinie (Polygon der Spline-Punkte).
if RANGE is None:
    STRIP = 1000.0
    NOT_LAND = [x for x in eas.get_all_level_actors() if not isinstance(x, unreal.LandscapeProxy)]   # nur den Seegrund treffen
    for lake in [x for x in acts if isinstance(x, unreal.WaterBodyLake) and x.get_actor_label().startswith("Ash_See")]:
        lsp = lake.get_water_spline()
        poly = [lsp.get_location_at_spline_point(k, W) for k in range(lsp.get_number_of_spline_points())]
        level = lake.get_actor_location().z
        xs = [q.x for q in poly]

        def span(xl):
            ys = []
            for qa, qb in zip(poly, poly[1:] + poly[:1]):
                if (qa.x - xl) * (qb.x - xl) <= 0 and qa.x != qb.x:
                    ys.append(qa.y + (xl - qa.x) / (qb.x - qa.x) * (qb.y - qa.y))
            return (min(ys), max(ys)) if len(ys) >= 2 else None

        deepest = level
        k = 0
        x0 = min(xs)
        while x0 < max(xs):
            x1 = min(x0 + STRIP, max(xs))
            if max(xs) - x1 < 300.0:                               # keinen Mini-Streifen am Ende (Fläche hätte Mindestgröße)
                x1 = max(xs)
            sps = [v for v in (span(x0 + 1), span((x0 + x1) / 2), span(x1 - 1)) if v]
            if sps:
                y0, y1 = min(v[0] for v in sps), max(v[1] for v in sps)
                yy = y0
                while yy <= y1:                                    # tiefster Punkt im Streifen (4-m-Raster)
                    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector((x0 + x1) / 2, yy, level + 100.0),
                                                                 unreal.Vector((x0 + x1) / 2, yy, level - 3000.0),
                                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, NOT_LAND, unreal.DrawDebugTrace.NONE, True)
                    if hit:
                        deepest = min(deepest, hit.to_tuple()[4].z)
                    yy += 400.0
                depth = max(level - deepest + 50.0, 150.0)
                pair(f"AshWater_See_{lake.get_actor_label()[7:] or 'Haupt'}_{k:02d}", unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, level),
                     unreal.Rotator(), x1 - x0 + 100.0, y1 - y0, depth, "See", "Sauber", "Ash/Wasser/Seen")
                k += 1
            x0 = x1
        print(f"{TAG} See {lake.get_actor_label()}: {k} Streifen, Spiegel z {level / 100:.2f} m, tiefste Stelle {(level - deepest) / 100:.2f} m")

# ---------------------------------------------------------------- Meer (Oceanology, 29.10.)
# Ein Paar über der Unterwasser-Box des Meeres (Küste bis 1,6 km hinaus), Typ Meer: Trinken macht durstiger, Behälter füllen geht
# nicht (AC_AshWater). Hinter der Landschaft gibt es keinen Grund: ein unsichtbarer Boden auf MEER_BODEN hält Schwimmer im Wasser
# (bis dorthin reicht die Ausdauer ohnehin nicht, 29.10. gerechnet: höchstens ~500 m).
MEER_BODEN = -800.0                                                  # cm, tiefste Stelle der Küste in landschaft.py
if RANGE is None:
    # 02.11. je Meeresfläche ein Paar (Ash_Meer und der Ring Ash_Meer_West, _Nord, _Sued)
    for sea in [x for x in acts if x.get_actor_label() == "Ash_Meer" or x.get_actor_label().startswith("Ash_Meer_")]:
        nam = sea.get_actor_label()[len("Ash_Meer"):]
        mb = sea.get_component_by_class(unreal.BoxComponent)
        so, se = mb.get_world_location(), mb.get_scaled_box_extent()
        level = sea.get_actor_location().z
        # Unterwasser-Bild: das von Oceanology (Box braucht Abfrage-Kollision, siehe wasser_plugins.py)
        _, sea_bp = pair("AshWater_Meer" + nam, unreal.Vector(so.x, so.y, level), unreal.Rotator(), se.x * 2, se.y * 2, level - MEER_BODEN + EXTRA_DEPTH,
                         "Meer", "Salzig", "Ash/Wasser", True)
        sea_bp.set_editor_property("WaveSource", sea)                # 30.10.: Schwimmer treiben auf den Oceanology-Wellen (AC_AshWater.WaveBob)
        floor = eas.spawn_actor_from_class(unreal.BlockingVolume, unreal.Vector(so.x, so.y, MEER_BODEN - 100.0), unreal.Rotator())
        floor.set_actor_scale3d(unreal.Vector(se.x / 100, se.y / 100, 1.0))   # Grund-Pinsel ist 200 cm groß
        floor.set_editor_property("is_spatially_loaded", False)
        floor.set_actor_label("AshWater_Meer_Boden" + nam)
        floor.set_folder_path("Ash/Wasser")
        print(f"{TAG} Meer: Paar {se.x * 2 / 100:.0f} x {se.y * 2 / 100:.0f} m, Spiegel {level / 100:.2f} m, Boden {MEER_BODEN / 100:.1f} m")

print(f"{TAG} {n} Paare gesetzt ({s0 / 100:.0f}..{s1 / 100:.0f} m von {length / 100:.0f} m), {len(old)} alte Actors entfernt, {save_if_clean()}")
