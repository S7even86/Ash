"""ed64: Modelle mit NaN-Grenzen (Ursache des Matrix.h-Ensures, STAND 14.11.). Im Editor, kein Play.
Lesen 14.11.: Quell-Punkte LOD 0 heil, get_bounds nach dem Laden gültig -> kaputt ist die Render-Daten-Seite.
Ohne --fix: je Modell Nanite, LOD-Zahl, NaN-Punkte je LOD in Quelle und Render-Daten melden.
Mit --fix: neu bauen (Render-Daten neu), danach Render-Daten erneut prüfen; nur wenn alle heil sind speichern.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ed64_nan_grenzen.py [--fix]" --timeout 30"""
import math, sys, unreal
FIX = "--fix" in sys.argv
NAMEN = ["/Game/Ash/Items/Resources/SM_AshPilz_Porcini_v1", "/Game/Ash/Items/Spear/SM_AshSpear_Wood_001",
         "/Game/Ash/Items/Farming/Seeds/SM_AshSeeds_Cabbage_001", "/Game/Ash/Items/Farming/Seeds/SM_AshSeeds_Pepper_001",
         "/Game/Ash/Items/Farming/Seeds/SM_AshSeeds_Pumpkin_001", "/Game/Ash/Items/Food/Egg/SM_AshEggCooked_001",
         "/Game/Ash/Items/Food/ShreddedCorn/SM_AshShreddedCorn_001"]
MQ, AU = unreal.GeometryScript_MeshQueries, unreal.GeometryScript_AssetUtils
T = unreal.GeometryScriptLODType
def kaputt(v): return any(math.isnan(x) or math.isinf(x) for x in (v.x, v.y, v.z))
def nan_punkte(sm, art, i):
    lod = unreal.GeometryScriptMeshReadLOD(); lod.lod_type, lod.lod_index = art, i
    md, res = AU.copy_mesh_from_static_mesh(sm, unreal.DynamicMesh(), unreal.GeometryScriptCopyMeshFromAssetOptions(), lod)
    if res != unreal.GeometryScriptOutcomePins.SUCCESS: return None
    pts = [q for q, ok in (MQ.get_vertex_position(md, k) for k in range(MQ.get_vertex_count(md))) if ok]
    return sum(kaputt(q) for q in pts)
def befund(sm):
    n = sm.get_num_lods()
    src = [nan_punkte(sm, T.SOURCE_MODEL, i) for i in range(n)]
    ren = [nan_punkte(sm, T.RENDER_DATA, i) for i in range(n)]
    b = sm.get_bounds()
    return n, src, ren, kaputt(b.box_extent) or kaputt(b.origin)
for p in NAMEN:
    sm = unreal.load_asset(p)
    if not sm:
        print("ED64 FEHLT", p); continue
    nanite = sm.get_editor_property("nanite_settings").enabled
    n, src, ren, gk = befund(sm)
    print(f"ED64 {p.rsplit('/', 1)[1]} nanite={nanite} lods={n} nan_quelle={src} nan_render={ren} grenze_kaputt={gk}")
    if FIX and not any(src):
        sm.modify(); sm.post_edit_change()  # baut neu
        n, src, ren, gk = befund(sm)
        ok = not gk and not any(x for x in ren if x)
        print(f"ED64   neu gebaut: nan_render={ren} grenze_kaputt={gk} -> {'gespeichert' if ok else 'NICHT gespeichert'}")
        if ok: unreal.EditorAssetLibrary.save_loaded_asset(sm, only_if_is_dirty=False)
