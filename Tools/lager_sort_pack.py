"""Verschiebt /Game/<Pack> im Lager nach /Game/Vendor/<Pack> (Editor-Move), räumt den alten Ort auf, speichert.
Aufruf: ue_remote.py "lager_sort_pack.py <Pack>" --project AshLager
Darf erneut laufen: Ist das Pack schon verschoben, wird nur noch der alte Ort aufgeräumt.
Aufräumen: Redirectors → Verweise umbiegen und löschen; liegengebliebene Duplikate (rename_directory lässt
bei manchen Paketen die alten Dateien stehen, 01.10. beim Animal Variety Pack: 57 von 220) → löschen, aber nur,
wenn von außerhalb des alten Ordners nichts mehr darauf verweist."""
import sys
import unreal

TAG = "ASH-LAGER"


def fail(msg):
    print(f"{TAG} FAILED {msg}")
    raise RuntimeError(msg)


if len(sys.argv) < 2:
    fail("Parameter <Pack> fehlt")
if not unreal.Paths.get_project_file_path().endswith("AshLager.uproject"):
    fail("läuft nicht im Lager")
pack = sys.argv[1]
src, dst = f"/Game/{pack}", f"/Game/Vendor/{pack}"
eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
refs_opts = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=False,
    include_hard_management_references=False)


def assets_in(path):
    return eal.list_assets(path, recursive=True, include_folder=False) if eal.does_directory_exist(path) else []


n_src, n_dst = len(assets_in(src)), len(assets_in(dst))
if n_src == 0 and n_dst == 0:
    fail(f"weder {src} noch {dst} enthalten Assets")
if n_dst == 0:
    if not eal.rename_directory(src, dst):
        fail(f"rename_directory {src} -> {dst} fehlgeschlagen")
    print(f"{TAG} verschoben: {n_src} Assets")
else:
    print(f"{TAG} {dst} schon belegt ({n_dst}) – nur Aufräumen")

redirectors, orphans = [], []
for p in assets_in(src):
    obj = unreal.find_object(None, p) or unreal.load_object(None, p)
    if obj is not None and obj.get_class().get_name() == "ObjectRedirector":
        redirectors.append(obj)
        continue
    pkg = p.split(".")[0]
    outside = [str(r) for r in (ar.get_referencers(pkg, refs_opts) or []) if not str(r).startswith(src + "/")]
    if outside:
        fail(f"{pkg} liegt noch am alten Ort und wird verwendet von {outside[:3]}")
    orphans.append(p)
if redirectors:
    unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers(redirectors)
for p in orphans:
    if not eal.delete_asset(p):
        fail(f"Duplikat {p} ließ sich nicht löschen")
eal.save_directory(dst, only_if_is_dirty=False, recursive=True)
if eal.does_directory_exist(src) and not assets_in(src):
    eal.delete_directory(src)
left = assets_in(src)
n_after = len(assets_in(dst))
print(f"{TAG} vorher={max(n_src, n_dst)} nachher={n_after} redirectors={len(redirectors)} duplikate_geloescht={len(orphans)} rest_alt={len(left)}")
if left or n_after < max(n_src, n_dst):
    fail("Anzahl stimmt nicht oder alter Ordner nicht leer")
print(f"{TAG} SORTED {pack}")
