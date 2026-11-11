# Leere Testkarte H:\ASH: setzt Himmel/Wetter (Ultra Dynamic Sky), das Meer ringsum (Oceanology), den Fluss (Riverology) und
# den PlayerStart. Noch keine Stationen. Muster: Tools/archiv-altes-ash/wasser_plugins.py (V2, 29.10.) und Tools/archiv-altes-ash/setup_uds_sky.py.
# Wiederholbar (ersetzt die eigenen Actors). Speichert die Karte. Vorher n2_landschaft.py.
# Aufruf: ue_remote.py G:/Game/Tools/testkarte_neu/n3_welt.py --timeout 180
import unreal, sys
sys.path.insert(0, "G:/Game/Tools/testkarte_neu")
import importlib, plan; importlib.reload(plan)   # der Editor hält Module über Aufrufe hinweg (05.11.)
KARTE = "/Game/Ash/World/Maps/L_AshTests"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor() or not w.get_path_name().startswith(KARTE + "."):
    raise RuntimeError(f"ASH-NEU: Play läuft oder falsche Karte ({w.get_path_name()})")
EIGENE = ("Ash_Himmel", "Ash_Wetter", "Ash_Meer", "Ash_Fluss", "Ash_Start")
for a in eas.get_all_level_actors():
    if a.get_actor_label() in EIGENE or a.get_actor_label().startswith("Ash_Meer_") or isinstance(a, unreal.PlayerStart):
        eas.destroy_actor(a)
S = plan.SPIEGEL * 100
W = unreal.SplineCoordinateSpace.WORLD


def spawn(pfad, label, loc, ordner):
    a = eas.spawn_actor_from_object(unreal.load_asset(pfad), loc, unreal.Rotator())
    if not a: raise RuntimeError(f"ASH-NEU: {pfad} ließ sich nicht setzen (Plugin an? Inhalt da?)")
    a.set_actor_label(label); a.set_folder_path(ordner)
    return a


def neu_bauen(a):   # Python kennt kein RerunConstructionScripts; set_actor_transform lässt es laufen (29.10. gemessen)
    eas.set_actor_transform(a, a.get_actor_transform())


# ---------------------------------------------------------------- Himmel und Wetter
spawn("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky", "Ash_Himmel", unreal.Vector(0, 0, 0), "Ash/Himmel")
spawn("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather", "Ash_Wetter", unreal.Vector(0, 0, 0), "Ash/Himmel")

# ---------------------------------------------------------------- Fluss
fluss = spawn("/Riverology_Plugin/Advanced/Blueprints/BP_Riverology", "Ash_Fluss",
              unreal.Vector(plan.FLUSS_X0 * 100, plan.fluss_y(plan.FLUSS_X0) * 100, S), "Ash/Wasser")
fluss.set_editor_property("Enable Buoyancy", False)          # 30.10.: Riverology-Auftrieb trieb Gegenstände mit 4 m/s davon
sp = fluss.get_component_by_class(unreal.SplineComponent)
sp.clear_spline_points(False)
x = plan.FLUSS_X0
while x <= plan.FLUSS_X1 + 0.01:
    sp.add_spline_point(unreal.Vector(x * 100, plan.fluss_y(x) * 100, S), W, False)
    x += 10.0
for i in range(sp.get_number_of_spline_points()):
    sp.set_scale_at_spline_point(i, unreal.Vector(8.0, plan.FLUSS_BREITE / 1.024, 8.0), False)   # SM_Classic ist 1,024 m breit
sp.update_spline()
df = fluss.get_editor_property("DistanceField")              # 29.10.: Distanzfeld-Masken zeichneten dunkle Kleckse ins flache Bett
df.import_text(df.export_text().replace("=True", "=False", 1))
fluss.set_editor_property("DistanceField", df)
neu_bauen(fluss)
n_mesh = len(fluss.get_components_by_class(unreal.SplineMeshComponent))
if n_mesh < (plan.FLUSS_X1 - plan.FLUSS_X0) / 20:
    raise RuntimeError(f"ASH-NEU: Fluss hat nur {n_mesh} Flächenstücke, Construction Script lief nicht neu")

# ---------------------------------------------------------------- Meer ringsum (05.11.: vier Flächen ohne Überlappung, plan.MEERE)
for name, cx, cy, tx, ty in plan.MEERE:
    meer = spawn("/Oceanology_Plugin/Design/Ocean/Blueprints/Ocean/BP_OceanologyInfiniteOcean", f"Ash_Meer_{name}", unreal.Vector(cx * 100, cy * 100, S), "Ash/Wasser")
    qs = meer.get_editor_property("quad_tree_settings")
    qs.set_editor_property("tile_size", plan.MEER_KACHEL * 100)
    qs.set_editor_property("extent_in_tiles", unreal.IntPoint(tx, ty))
    # Fernring nur am Ostmeer, unter dem Meeresboden (−8 m), als Horizont; an den anderen läge er sichtbar tiefer (V2 02.11.)
    qs.set_editor_property("use_far_mesh", name == "Ost")
    if name == "Ost": qs.set_editor_property("far_distance_mesh_height_offset", -950.0)
    meer.set_editor_property("quad_tree_settings", qs)
    meer.set_editor_property("preset", unreal.load_asset("/Oceanology_Plugin/Presets/Beaufort/02_Beaufort_LightBreeze"))
    inf = meer.get_editor_property("infinite_component")
    for p in ("enable_infinity", "enable_infinity_in_editor", "enable_infinity_in_game"):
        inf.set_editor_property(p, False)
    # Nässe-Decal reicht ±1000 m um die Mitte und machte in V2 das Land nass (02.11.); das Preset setzt es bei jedem Laden neu
    gruppen = meer.get_editor_property("preset_inclusion_groups")
    if "EnableWetness" in gruppen: gruppen.remove("EnableWetness")
    meer.set_editor_property("preset_inclusion_groups", gruppen)
    meer.set_editor_property("enable_wetness", False)
    neu_bauen(meer); meer.reload_settings()
    m = meer.get_actor_location()
    if abs(m.x - cx * 100) > 1 or abs(m.y - cy * 100) > 1:
        raise RuntimeError(f"ASH-NEU: Meer {name} sitzt bei {m}, nicht auf dem 24-m-Raster")
    mb = meer.get_component_by_class(unreal.BoxComponent)    # Unterwasser-Box über die ganze Fläche, abfragbar (V2, 29.10.)
    mb.set_world_location(unreal.Vector(cx * 100, cy * 100, mb.get_world_location().z), False, False)
    mb.set_box_extent(unreal.Vector(tx * plan.MEER_KACHEL * 100, ty * plan.MEER_KACHEL * 100, mb.get_unscaled_box_extent().z), True)
    mb.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
    mb.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)

# ---------------------------------------------------------------- Start in der Mitte des flachen Felds
start = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, plan.hoehe(0, 0) * 100 + 120), unreal.Rotator(0, 0, 0))
start.set_actor_label("Ash_Start"); start.set_folder_path("Ash")

print(f"ASH-NEU Fluss {sp.get_number_of_spline_points()} Punkte, {sp.get_spline_length() / 100:.0f} m, {n_mesh} Stücke; "
      f"{len(plan.MEERE)} Meere ringsum; gespeichert={les.save_current_level()}")
