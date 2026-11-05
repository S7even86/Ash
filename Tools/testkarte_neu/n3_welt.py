# Leere Testkarte H:\ASH: setzt Himmel/Wetter (Ultra Dynamic Sky), das Meer im Osten (Oceanology), den Fluss (Riverology) und
# den PlayerStart. Noch keine Stationen. Muster: Tools/wasser_plugins.py (V2, 29.10.) und Tools/setup_uds_sky.py.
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
    if a.get_actor_label() in EIGENE or isinstance(a, unreal.PlayerStart):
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

# ---------------------------------------------------------------- Meer im Osten (begrenzt, Westkante unter trockenem Strand)
mx = plan.MEER_WEST + plan.MEER_KACHEL * plan.MEER_KACHELN
meer = spawn("/Oceanology_Plugin/Design/Ocean/Blueprints/Ocean/BP_OceanologyInfiniteOcean", "Ash_Meer", unreal.Vector(mx * 100, 0, S), "Ash/Wasser")
qs = meer.get_editor_property("quad_tree_settings")
qs.set_editor_property("tile_size", plan.MEER_KACHEL * 100)
qs.set_editor_property("extent_in_tiles", unreal.IntPoint(plan.MEER_KACHELN, plan.MEER_KACHELN))
qs.set_editor_property("use_far_mesh", True)
qs.set_editor_property("far_distance_mesh_height_offset", -950.0)   # Fernring unter dem Meeresboden (−8 m), nur Horizont
meer.set_editor_property("quad_tree_settings", qs)
meer.set_editor_property("preset", unreal.load_asset("/Oceanology_Plugin/Presets/Beaufort/02_Beaufort_LightBreeze"))
inf = meer.get_editor_property("infinite_component")
for p in ("enable_infinity", "enable_infinity_in_editor", "enable_infinity_in_game"):
    inf.set_editor_property(p, False)
neu_bauen(meer); meer.reload_settings()
mb = meer.get_component_by_class(unreal.BoxComponent)        # Unterwasser-Box an die Küste und abfragbar machen (V2, 29.10.)
mb.set_world_location(unreal.Vector(plan.MEER_WEST * 100 + mb.get_scaled_box_extent().x, 0, mb.get_world_location().z), False, False)
mb.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
mb.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)

# ---------------------------------------------------------------- Start in der Mitte des flachen Felds
start = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, plan.hoehe(0, 0) * 100 + 120), unreal.Rotator(0, 0, 0))
start.set_actor_label("Ash_Start"); start.set_folder_path("Ash")

print(f"ASH-NEU Fluss {sp.get_number_of_spline_points()} Punkte, {sp.get_spline_length() / 100:.0f} m, {n_mesh} Stücke; "
      f"Meer x {plan.MEER_WEST:.0f}..{mx + plan.MEER_KACHEL * plan.MEER_KACHELN:.0f} m; gespeichert={les.save_current_level()}")
