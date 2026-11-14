"""ed64: Modelle mit NaN-Grenzen (Ursache des Matrix.h-Ensures, STAND 14.11.). Im Editor, kein Play.
Ohne --fix: je Modell Grenzen und Zahl der NaN-Punkte im LOD 0 melden. Mit --fix: Modelle ohne NaN-Punkte neu bauen
(Grenzen neu gerechnet) und speichern; Modelle mit NaN-Punkten bleiben unberührt (Quelle kaputt, neu einführen).
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ed64_nan_grenzen.py [--fix]" --timeout 180"""
import math, sys, unreal
FIX = "--fix" in sys.argv
NAMEN = ["/Game/Ash/Items/Resources/SM_AshPilz_Porcini_v1", "/Game/Ash/Items/Spear/SM_AshSpear_Wood_001",
         "/Game/Ash/Items/Farming/Seeds/SM_AshSeeds_Cabbage_001", "/Game/Ash/Items/Farming/Seeds/SM_AshSeeds_Pepper_001",
         "/Game/Ash/Items/Farming/Seeds/SM_AshSeeds_Pumpkin_001", "/Game/Ash/Items/Food/Egg/SM_AshEggCooked_001",
         "/Game/Ash/Items/Food/ShreddedCorn/SM_AshShreddedCorn_001"]
MQ = unreal.GeometryScript_MeshQueries
def kaputt(v): return any(math.isnan(x) or math.isinf(x) for x in (v.x, v.y, v.z))
for p in NAMEN:
    sm = unreal.load_asset(p)
    if not sm:
        print("ED64 FEHLT", p); continue
    b = sm.get_bounds()
    md = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, unreal.DynamicMesh(), unreal.GeometryScriptCopyMeshFromAssetOptions(),
                                                                      unreal.GeometryScriptMeshReadLOD())[0]
    pts = [q for q, ok in (MQ.get_vertex_position(md, i) for i in range(MQ.get_vertex_count(md))) if ok]
    nan = sum(kaputt(q) for q in pts)
    print(f"ED64 {p.rsplit('/', 1)[1]} punkte={len(pts)} nan={nan} grenze_kaputt={kaputt(b.box_extent) or kaputt(b.origin)}")
    if FIX and nan == 0:
        sm.modify(); sm.post_edit_change()  # baut neu, rechnet Grenzen neu
        b2 = sm.get_bounds()
        ok = not (kaputt(b2.box_extent) or kaputt(b2.origin))
        print(f"ED64   neu gebaut, grenze_ok={ok}")
        if ok: unreal.EditorAssetLibrary.save_loaded_asset(sm, only_if_is_dirty=False)
