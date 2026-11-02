# Testkarte V2 (02.11., Platz 26): vergleicht die Landschaft von oben mit landschaft.py hoehe_soll, 3-m-Raster, und schreibt ein Bild Ash/Saved/ash_v2_hoehe_ist.png (Rot = Abweichung, Lila = verdeckt). Vor dem Speichern laufen lassen. Speichert nichts.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/check_landschaft.py   → Log ASH-LANDCHECK PASSED / FAILED
import math, struct, zlib, unreal

TAG = "ASH-LANDCHECK"
GRENZE = 15.0     # cm
exec(open("G:/Game/Tools/testkarte_v2/landschaft.py", encoding="utf-8").read().split("def farbe(h):")[0])
w = ues.get_editor_world()
ls = next(a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape))
land = land_von(ls)
ze, gemessen, leer, falsch, schlimm = [], 0, 0, 0, []
y = land[2] + 1.0
while y < land[3]:
    z = bytearray([0]); x = land[0] + 1.0
    while x < land[1]:
        ist = None
        for t in unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x * 100, y * 100, 3000), unreal.Vector(x * 100, y * 100, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True) or []:
            u = t.to_tuple()
            if isinstance(u[9], unreal.Landscape): ist = u[4].z
        if ist is None:
            leer += 1; z += bytes((255, 0, 255))
        else:
            soll = hoehe_soll(x, y, land) * 100; gemessen += 1
            if abs(ist - soll) > GRENZE:
                falsch += 1; z += bytes((255, 0, 0))
                if len(schlimm) < 8: schlimm.append((round(x), round(y), round(ist), round(soll)))
            else:
                g = max(0, min(255, int(90 + ist / 3))); z += bytes((g, g, g))
        x += 3.0
    ze.append(bytes(z)); y += 3.0
block = lambda art, d: struct.pack(">I", len(d)) + art + d + struct.pack(">I", zlib.crc32(art + d))
with open("G:/Game/Ash/Saved/ash_v2_hoehe_ist.png", "wb") as f:
    f.write(bytes.fromhex("89504e470d0a1a0a") + block(b"IHDR", struct.pack(">IIBBBBB", (len(ze[0]) - 1) // 3, len(ze), 8, 2, 0, 0, 0)) + block(b"IDAT", zlib.compress(b"".join(ze))) + block(b"IEND", b""))
gut = gemessen > 0 and falsch == 0 and leer < (gemessen + leer) * 0.15
print(TAG, "PASSED" if gut else "FAILED", "Land", [round(v) for v in land], "gemessen", gemessen, "falsch", falsch, "verdeckt", leer, "Beispiele x, y, ist, soll", schlimm)
