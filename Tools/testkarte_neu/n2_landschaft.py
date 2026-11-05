# Leere Testkarte H:\ASH: formt die Landschaft nach plan.py (flaches Mittelfeld, Hügel, Flussbett, Strand im Osten).
# Die Landschaft selbst legt S7even von Hand an (Python 5.8 kann keine Bauteile anlegen, siehe n0_probe.py): Landscape-Modus,
# Manage → New, Material M_Landscape (UMPS-Platzhalter), Section Size 63×63, Sections per Component 1×1,
# Number of Components 32×32, Location 0/0/0 (zentriert), erste Schicht Grass = Grass_LayerInfo, Create.
# Weg wie testkarte_v2/landschaft.py: Höhen als PNG (Rot = oberes Byte, Grün = unteres), über ein Render-Target eingespielt.
# Speichert nicht; danach n3_welt.py. Aufruf: ue_remote.py G:/Game/Tools/testkarte_neu/n2_landschaft.py --timeout 300
import unreal, sys, struct, zlib
sys.path.insert(0, "G:/Game/Tools/testkarte_neu")
import importlib, plan; importlib.reload(plan)   # der Editor hält Module über Aufrufe hinweg (05.11.)
KARTE = "/Game/Ash/World/Maps/L_AshTests"
FLACH = 32768
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
RL = unreal.RenderingLibrary
w = ues.get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor() or not w.get_path_name().startswith(KARTE + "."):
    raise RuntimeError(f"ASH-NEU: Play läuft oder falsche Karte ({w.get_path_name()})")
ls = next((a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape)), None)
if not ls:
    raise RuntimeError("ASH-NEU: keine Landschaft, erst von Hand anlegen (siehe Kopf)")
k = ls.get_components_by_class(unreal.LandscapeComponent)
xs, ys = [c.get_editor_property("section_base_x") for c in k], [c.get_editor_property("section_base_y") for c in k]
if min(xs) != 0 or min(ys) != 0 or len(k) != len(set(xs)) * len(set(ys)):
    raise RuntimeError(f"ASH-NEU: Bauteile ab {min(xs)}, {min(ys)}, Anzahl {len(k)}, Höhen-Import braucht ein volles Rechteck ab 0")
p, s = ls.get_actor_location(), ls.get_actor_scale3d()
if abs(s.x - 100) > 0.01 or abs(s.z - 100) > 0.01:
    raise RuntimeError(f"ASH-NEU: Maßstab {s}, erwartet 100 (1 m je Punkt, Höhe ±256 m)")
x0, y0 = p.x / 100, p.y / 100
breite, hoehe_px = max(xs) + 64, max(ys) + 64
print(f"ASH-NEU Landschaft {breite}×{hoehe_px} Punkte ab {x0:.0f}/{y0:.0f} m, z {p.z / 100:.2f} m")
zeilen = []
for j in range(hoehe_px):
    z = bytearray([0])
    for i in range(breite):
        v = int(round(FLACH + (plan.hoehe(x0 + i, y0 + j) - p.z / 100) * 128))
        z += bytes((v // 256, v % 256, 0, 255))
    zeilen.append(bytes(z))
import time
pfad = f"H:/ASH/Saved/ash_neu_hoehe_{int(time.time())}.png"   # je Lauf neuer Name: gleicher Name lieferte das alte Bild (05.11.)
def block(art, daten): return struct.pack(">I", len(daten)) + art + daten + struct.pack(">I", zlib.crc32(art + daten))
with open(pfad, "wb") as f:
    f.write(bytes.fromhex("89504e470d0a1a0a") + block(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe_px, 8, 6, 0, 0, 0))
            + block(b"IDAT", zlib.compress(b"".join(zeilen), 1)) + block(b"IEND", b""))
bild = RL.import_file_as_texture2d(w, pfad)
bild.set_editor_property("srgb", False); bild.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
rt = RL.create_render_target2d(w, breite, hoehe_px, unreal.TextureRenderTargetFormat.RTF_RGBA16F)
c, _, ctx = RL.begin_draw_canvas_to_render_target(w, rt)
c.draw_texture(bild, unreal.Vector2D(0, 0), unreal.Vector2D(breite, hoehe_px), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1),
               unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE)
RL.end_draw_canvas_to_render_target(w, ctx)
for i, j in ((5, 5), (breite // 2, hoehe_px // 2), (breite - 40, hoehe_px // 2), (300, 1400)):
    px = RL.read_render_target_raw_pixel(w, rt, i, j)
    soll = int.from_bytes(zeilen[j][1 + i * 4:3 + i * 4], "big")
    ist = round(px.r * 255) * 256 + round(px.g * 255)
    if ist != soll:
        raise RuntimeError(f"ASH-NEU: Bild weicht ab bei {i},{j} ({ist} statt {soll}), nichts eingespielt")
ok = ls.landscape_import_heightmap_from_render_target(rt, True)
# Schicht Grass ganz füllen: ohne Gewicht liefert das Brushify-Automaterial Schwarz ohne Rauheit, die Fläche spiegelt (05.11. „glänzt“).
# Hänge und Felsen malt das Automaterial selbst nach Neigung
rt_g = RL.create_render_target2d(w, breite, hoehe_px, unreal.TextureRenderTargetFormat.RTF_RGBA8)
RL.clear_render_target2d(w, rt_g, unreal.LinearColor(1, 1, 1, 1))
ok_g = ls.landscape_import_weightmap_from_render_target(rt_g, "Grass")
print(f"ASH-NEU {'PASSED' if ok and ok_g else 'FAILED'} Höhe eingespielt={ok}, Grass gefüllt={ok_g}, NICHT gespeichert")
