"""Inventar-Symbole für die getauschten Modelle der Asset-Leiter Stufe 1 (Block A: Tools/ash_tables/ash_meshes.csv,
Block B: Tools/building_meshes_plan.py). Ohne Play, ohne Karten-Speichern: jedes Modell wird kurz auf einer Bühne weit
außerhalb der Karte gespawnt (Himmel der Karte als Licht, keine Platte), zweimal aufgenommen – FinalColor (LDR) für die Farbe,
DeviceDepth für die Deckung (Himmel = 0, Modell > 0) – beide per export_render_target als PNG (read_render_target_raw liest
den Puffer zu früh), mit eigenem PNG-Decoder gelesen und zu einem PNG mit Transparenz zusammengesetzt (Ash/Saved/Icons/),
als Texture2D /Game/Ash/UI/Icons/T_AshIcon_<Zeile> importiert (256×256, UI-Gruppe, sRGB, ohne Mipmaps wie die ESRPG-Symbole)
und gespeichert. Danach Tools/ash_tables/apply_icons.py (Tabellen) und Tools/check_icons.py.
Aufruf: ue_remote.py "G:/Game/Tools/render_icons.py [Zeile,Zeile]" --timeout 900   (Editor offen, kein Play)
Balken (03.11.): Zeile=/Game/Modell#sz=<z-Skalierung>;pitch=90 mit ASH_ICON_RADIUS=<cm> (fester Ausschnitt, gleiche Länge = gleiche Größe im Bild)"""
import csv
import math
import os
import struct
import sys
import time
import zlib
import unreal

TAG = "ASH-ICONS"
exec(open("G:/Game/Tools/building_meshes_plan.py", encoding="utf-8").read())
SIZE = 256
OUT = "G:/Game/Ash/Saved/Icons"
DEST = "/Game/Ash/UI/Icons"
os.makedirs(OUT, exist_ok=True)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
rl = unreal.RenderingLibrary
stage = unreal.Vector(0.0, -400000.0, 20000.0)

jobs = [(r["row"], r["drop"]) for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_meshes.csv", encoding="utf-8"))]
_ns = {}
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read(), _ns)


def station_mesh(row, p):
    # Gegenstands-BPs (10.10.): Stationen tragen ihr Modell im BP (Bauteil StaticMesh) – PLAN ist dort nur Startwert
    if row not in _ns["STATIONS"]:
        return p["mesh"]
    bp = unreal.load_asset(_ns["STATIONS"][row]["bp"])
    sds, sdl = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None and o.get_name().startswith("StaticMesh"):
            m = sdl.get_object_for_blueprint(d, bp).static_mesh
            return m.get_path_name().split(".")[0] if m else p["mesh"]
    return p["mesh"]


jobs += [(row, station_mesh(row, p)) for row, p in PLAN.items()]
only = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] and not sys.argv[1].startswith("--") else None
if only:
    # Zeile=/Game/Modellpfad rendert ein Modell ohne Tabellen-Eintrag (z. B. Bau-Gegenstände der Schmiede-Erweiterungen, 11.10.)
    jobs = [j for j in jobs if j[0] in only] + [tuple(o.split("=", 1)) for o in only if "=" in o]
unreal.SystemLibrary.execute_console_command(world, "r.Streaming.FullyLoadUsedTextures 1")
rt = rl.create_render_target2d(world, SIZE, SIZE, unreal.TextureRenderTargetFormat.RTF_RGBA8)


def write_png(path, w, h, rows):
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def decode_png(path):
    d = open(path, "rb").read()
    w, h = struct.unpack(">II", d[16:24])
    pos, idat = 33, b""
    while pos < len(d):
        n = struct.unpack(">I", d[pos:pos + 4])[0]
        t = d[pos + 4:pos + 8]
        if t == b"IDAT":
            idat += d[pos + 8:pos + 8 + n]
        pos += 12 + n
    raw = zlib.decompress(idat)
    bpp, stride = 4, w * 4
    prev, out, i = bytearray(stride), [], 0
    for y in range(h):
        f, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        if f:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                if f == 1:
                    line[x] = (line[x] + a) & 255
                elif f == 2:
                    line[x] = (line[x] + b) & 255
                elif f == 3:
                    line[x] = (line[x] + (a + b) // 2) & 255
                else:
                    pp = a + b - c
                    pa, pb, pc = abs(pp - a), abs(pp - b), abs(pp - c)
                    line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        out.append(bytes(line))
        prev = line
    return w, h, out


def shoot(actor, source, fname, zoom=1.0, versatz=None, fest=None):
    o, ext = fest if fest else actor.get_actor_bounds(False)   # fest: Kamera eines anderen Modells (03.11.: Balken im Rahmen des Pfeilers)
    if versatz:
        o = o + versatz
    radius = float(os.environ.get("ASH_ICON_RADIUS", 0)) or max(ext.x, ext.y, ext.z, 10.0)   # 03.11.: fester Ausschnitt (Balken 1/2 m im selben Maßstab)
    fov = 30.0
    dist = (radius / math.tan(math.radians(fov / 2)) * 1.15 + radius) * zoom
    yaw, pitch_down = math.radians(float(os.environ.get("ASH_ICON_YAW", "-145"))), math.radians(25.0)   # 01.11.: Kleidung schaut nach +Y und braucht eine Aufnahme von vorn (55)
    cam = unreal.Vector(o.x + math.cos(yaw) * dist * math.cos(pitch_down), o.y + math.sin(yaw) * dist * math.cos(pitch_down), o.z + dist * math.sin(pitch_down))
    v = o - cam
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam, rot)
    cc = cap.capture_component2d
    cc.set_editor_property("texture_target", rt)
    cc.set_editor_property("capture_source", source)
    cc.set_editor_property("fov_angle", fov)
    if os.environ.get("ASH_ICON_NUR_MODELL"):   # 29.10.: auf L_AshTests_V2 deckt der Himmel (Ultra Dynamic Sky) die ganze Aufnahme -> nur das Modell zeichnen
        cc.set_editor_property("primitive_render_mode", unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
        cc.show_only_actor_components(actor)
    # 27.10.: kleine Teile (rohes Ei, 6 cm) rücken mit dem Zoom auf ~11 cm heran – die Standard-Schnittebene (10 cm) schnitt sie an
    cc.set_editor_property("override_custom_near_clipping_plane", True)
    cc.set_editor_property("custom_near_clipping_plane", 1.0)
    pp = cc.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", float(os.environ.get("ASH_EXPOSURE", "7.0")))
    cc.set_editor_property("post_process_settings", pp)
    cc.capture_scene()
    rl.export_render_target(world, rt, OUT, fname)
    eas.destroy_actor(cap)
    for _ in range(20):   # 02.11.: die Datei kam einmal halb geschrieben an (Abbruch mitten in der Reihe)
        try:
            return decode_png(os.path.join(OUT, fname))[2]
        except (struct.error, zlib.error):
            time.sleep(0.25)
    return decode_png(os.path.join(OUT, fname))[2]


def import_png(path, name):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", path)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    t = unreal.load_asset(f"{DEST}/{name}")
    if t is None:
        raise RuntimeError(f"{TAG}: Import von {path} ergab kein Asset")
    t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    t.set_editor_property("srgb", True)
    t.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    t.set_editor_property("never_stream", True)
    t.modify()
    return eal.save_loaded_asset(t, only_if_is_dirty=False)


done, failed = [], []
for row, mesh_path in jobs:
    mesh_path, _, mat_path = mesh_path.partition("@")   # Zeile=/Game/Modell@/Game/Material: anderes Material (28.10.: Wollmütze = Form der Leinenhaube)
    mesh_path, _, opt = mesh_path.partition("#")   # 03.11.: Zeile=/Game/Modell#sz=0.36;pitch=90: Modell gestaucht und gekippt (Balken liegend)
    opt = dict(kv.split("=") for kv in opt.split(";") if "=" in kv)
    mesh = unreal.load_asset(mesh_path)
    rahmen = unreal.load_asset(opt["rahmen"]) if "rahmen" in opt else None   # 03.11.: #rahmen=/Game/Modell: Kamera und Zoom wie für dieses Modell, dann das eigene aufnehmen
    act = eas.spawn_actor_from_object(rahmen or mesh, stage, unreal.Rotator(0, float(opt.get("pitch", 0)), 0)) if mesh else None
    if act and "sz" in opt and not rahmen:
        act.set_actor_scale3d(unreal.Vector(1.0, 1.0, float(opt["sz"])))
    if act and mat_path:
        for c in act.get_components_by_class(unreal.MeshComponent):
            for i in range(c.get_num_materials()):
                c.set_material(i, unreal.load_asset(mat_path))
    if not act:
        failed.append((row, "spawn")); print(f"{TAG} {row}: Modell {mesh_path} nicht spawnbar"); continue
    try:
        # 01.11.: wartet, bis Shader fertig sind; sonst nimmt die Aufnahme das graue Ersatzmaterial auf (Engine-Funktion für Screenshots, lädt auch die Texturen)
        unreal.AutomationLibrary.finish_loading_before_screenshot()
        try:
            act.prestream_textures(2.0, True)
        except Exception:
            pass
        # zwei Durchgänge: erst die Tiefe, daraus die Bildfüllung des Modells (dünne Werkzeuge füllten nur 4 %), dann mit
        # passendem Zoom (Ziel: längste Seite 85 % des Bildes) Farbe und Tiefe neu aufnehmen
        depth = shoot(act, unreal.SceneCaptureSource.SCS_DEVICE_DEPTH, f"_roh_{row}_tiefe.png")
        von = SIZE // 2 if os.environ.get("ASH_ICON_EINE_SEITE") else 0   # 02.11.: Handschuhe: nur die rechte Bildhälfte zählt, sonst bleiben zwei winzige Hände
        xs = [x for y in range(SIZE) for x in range(von, SIZE) if depth[y][x * 4] or depth[y][x * 4 + 1] or depth[y][x * 4 + 2]]
        ys = [y for y in range(SIZE) for x in range(von, SIZE, 2) if depth[y][x * 4] or depth[y][x * 4 + 1] or depth[y][x * 4 + 2]]
        fill = max((max(xs) - min(xs) + 1) / SIZE, (max(ys) - min(ys) + 1) / SIZE) if xs and ys else 1.0
        versatz = None
        if os.environ.get("ASH_ICON_MITTIG") and xs and ys:   # 01.11.: Kleidung liegt nicht in der Mitte ihrer Grenzen und wurde beim Heranzoomen angeschnitten: Kamera aufs Modell richten
            y0, p0 = math.radians(float(os.environ.get("ASH_ICON_YAW", "-145"))), math.radians(25.0)
            _, e = act.get_actor_bounds(False)
            r0 = max(e.x, e.y, e.z, 10.0)
            bild = 2 * (r0 / math.tan(math.radians(15.0)) * 1.15 + r0) * math.tan(math.radians(15.0)) / SIZE   # Welt-Einheiten je Bildpunkt bei Zoom 1
            dx, dy = ((min(xs) + max(xs)) / 2 - SIZE / 2) * bild, ((min(ys) + max(ys)) / 2 - SIZE / 2) * bild
            versatz = unreal.Vector(math.sin(y0) * dx + math.cos(y0) * math.sin(p0) * dy, -math.cos(y0) * dx + math.sin(y0) * math.sin(p0) * dy, -math.cos(p0) * dy)
        zoom = max(0.15, min(1.0, fill / float(os.environ.get("ASH_FILL", "0.85"))))  # 28.10.: ASH_FILL kleiner = mehr Rand (Rübe 0.7)
        if os.environ.get("ASH_ICON_RADIUS"):   # fester Maßstab: nicht heranzoomen
            zoom = 1.0
        fest = None
        if rahmen:   # Rahmen steht: Modell tauschen, gestaucht, Kamera bleibt
            fest = act.get_actor_bounds(False)
            act.static_mesh_component.set_static_mesh(mesh)
            if "sz" in opt:
                act.set_actor_scale3d(unreal.Vector(1.0, 1.0, float(opt["sz"])))
            unreal.AutomationLibrary.finish_loading_before_screenshot()
            depth = shoot(act, unreal.SceneCaptureSource.SCS_DEVICE_DEPTH, f"_roh_{row}_tiefe.png", zoom, versatz, fest)
        elif zoom < 0.95 or versatz:   # 02.11.: sonst passt die Tiefe nicht zur verschobenen Farbaufnahme (blauer Himmelsrand)
            depth = shoot(act, unreal.SceneCaptureSource.SCS_DEVICE_DEPTH, f"_roh_{row}_tiefe.png", zoom, versatz)
        unreal.AutomationLibrary.finish_loading_before_screenshot()   # die Tiefenaufnahme kann weitere Shader angestoßen haben
        color = shoot(act, unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, f"_roh_{row}_farbe.png", zoom, versatz, fest)
        rows, opaque = [], 0
        farbe = [float(v) for v in os.environ.get("ASH_ICON_FARBE", "1,1,1").split(",")]   # 03.11.: Farbausgleich je Kanal (Balken wie das alte Pfeiler-Symbol)
        for y in range(SIZE):
            c, d = color[y], depth[y]
            line = bytearray()
            for x in range(SIZE):
                a = 255 if (d[x * 4] or d[x * 4 + 1] or d[x * 4 + 2]) else 0
                opaque += a == 255
                line += bytes(min(255, round(c[x * 4 + k] * farbe[k])) for k in range(3)) + bytes((a,))
            rows.append(bytes(line))
        png = os.path.join(OUT, f"T_AshIcon_{row}.png")
        write_png(png, SIZE, SIZE, rows)
        ok = None if os.environ.get("ASH_ICON_KEIN_IMPORT") else import_png(png, f"T_AshIcon_{row}")   # 03.11.: nur PNG (Vergleichsbild)
        done.append(row)
        print(f"{TAG} {row}: Zoom {zoom:.2f}, {opaque * 100 // (SIZE * SIZE)} % gedeckt, importiert {ok}")
    finally:
        eas.destroy_actor(act)
unreal.SystemLibrary.execute_console_command(world, "r.Streaming.FullyLoadUsedTextures 0")
print(f"{TAG} fertig: {len(done)} Symbole, Fehler {failed}")
