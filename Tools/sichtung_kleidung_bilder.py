"""Kontrollbilder der Kleidungs-Sichtungskarte (L_Sichtung_12_Kleidung, 25.10.; Kopie von sichtung_bogen_bilder.py): je Reihe (Ordner Bögen / Pfeile / Halter) Abschnitte von
JE_BILD Modellen schräg von hinten (+y, so sind die Schilder lesbar), Editor-Ansicht + HighResShot 1920x800 im Takt (ein Bild je 1,2 s).
Bilder: G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor/kleidung_<reihe>_<n>.png und kleidung_uebersicht.png.
Aufruf im offenen Lager (Karte offen oder nicht, kein Play):  python Tools/ue_remote.py "G:/Game/Tools/sichtung_kleidung_bilder.py" --project AshLager
Danach Tools/sichtung_bogen_bilder_zusammen.py (fügt je Reihe die Abschnitte untereinander zu einem JPEG).
Lehre 19.10.: SceneCapture2D + export_render_target lieferte ohne Fenster keine Datei und im Fenster fast schwarze Bilder (Sonne 10 lux) –
der Editor-Viewport mit Auto-Belichtung ist der sichere Weg (wie sichtung_fx_bilder.py)."""
import builtins
import math
import re
import unreal

MAP = "/Game/Sichtung/L_Sichtung_12_Kleidung"
JE_BILD, FOV, TAKT = 1, 90.0, 1.2   # 25.10.: ein Kleidungsstück je Bild, näher und flacher (Kleidung ist klein, Vierergruppen waren winzig)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()
if not world or not world.get_path_name().startswith(MAP):
    if not les.load_level(MAP):
        raise RuntimeError(f"ASH-BILD {MAP} nicht geladen")

reihen = {}
for a in eas.get_all_level_actors():
    if isinstance(a, (unreal.StaticMeshActor, unreal.SkeletalMeshActor)) and re.match(r"^\d{3}_", a.get_actor_label()):
        reihen.setdefault(str(a.get_folder_path()), []).append(a)
if not reihen:
    raise RuntimeError("ASH-BILD keine nummerierten Modelle auf der Karte")
# Reihen-Schilder standen mit dem Rücken zur Kamera (+y): auf lesbar drehen und die Karte speichern (einmalig)
gedreht = False
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.TextRenderActor) and a.text_render.get_editor_property("world_size") == 90 and a.get_actor_rotation().yaw != 90:
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90), False)
        a.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)
        gedreht = True
if gedreht:
    les.save_current_level()


def grenzen(actors):
    lo, hi = None, None
    for a in actors:
        o, e = a.get_actor_bounds(False)
        mn, mx = o - e, o + e
        lo = mn if lo is None else unreal.Vector(min(lo.x, mn.x), min(lo.y, mn.y), min(lo.z, mn.z))
        hi = mx if hi is None else unreal.Vector(max(hi.x, mx.x), max(hi.y, mx.y), max(hi.z, mx.z))
    return lo, hi


def blick(pos, ziel):
    v = ziel - pos
    return unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))


plan = []   # (Name, Kameraort, Blick)
for reihe, actors in reihen.items():
    actors.sort(key=lambda a: int(a.get_actor_label()[:3]))
    kurz = {"Rogue": "rogue", "Cultist": "cultist"}.get(reihe.split("/")[-1].split(" ")[0], "rog")
    for n in range(0, len(actors), JE_BILD):
        lo, hi = grenzen(actors[n:n + JE_BILD])
        lo.y -= 120   # Nummern-Schild liegt vor dem Modell (−y) mit im Bild
        cx, cy, breite = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2, max(hi.x - lo.x, hi.z - lo.z, 200)
        dist = (breite / 2) / math.tan(math.radians(FOV / 2)) * 2.0   # 25.10.: 1,3 schnitt das Stück ab, Nummern-Schild fehlte
        pos = unreal.Vector(cx, cy + dist * math.cos(math.radians(30)), (lo.z + hi.z) / 2 + dist * math.sin(math.radians(30)))
        plan.append((f"kleidung_{kurz}_{n // JE_BILD + 1}", pos, blick(pos, unreal.Vector(cx, cy, (lo.z + hi.z) / 2 - 20))))
alle_lo, alle_hi = grenzen([a for r in reihen.values() for a in r])
cx, cy = (alle_lo.x + alle_hi.x) / 2, (alle_lo.y + alle_hi.y) / 2
spanne = max(alle_hi.x - alle_lo.x, (alle_hi.y - alle_lo.y) * 1600 / 700)
plan.append(("kleidung_uebersicht", unreal.Vector(cx, cy, alle_hi.z + (spanne / 2) / math.tan(math.radians(FOV / 2)) * 1.1),
             unreal.Rotator(roll=0, pitch=-90, yaw=-90)))

alt = getattr(builtins, "_ash_kleidung_bilder", None)
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
st = {"t": 0.0, "i": -1, "phase": "naechster"}


def takt(dt):
    st["t"] += dt
    if st["phase"] == "naechster":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_kleidung_bilder)
            builtins._ash_kleidung_bilder = None
            unreal.log_warning(f"ASH-BILD fertig: {len(plan)} Bilder -> Saved/Screenshots/WindowsEditor")
            return
        name, pos, rot = plan[st["i"]]
        ues.set_level_viewport_camera_info(pos, rot)
        st["phase"], st["t"] = "bild", 0.0
    elif st["phase"] == "bild" and st["t"] > TAKT:
        unreal.AutomationLibrary.take_high_res_screenshot(1920, 800, plan[st["i"]][0] + ".png")
        st["phase"], st["t"] = "pause", 0.0
    elif st["phase"] == "pause" and st["t"] > 0.5:
        st["phase"] = "naechster"


builtins._ash_kleidung_bilder = unreal.register_slate_post_tick_callback(takt)
print(f"ASH-BILD gestartet: {len(plan)} Bilder, {sum(len(v) for v in reihen.values())} Modelle in {len(reihen)} Reihen")
