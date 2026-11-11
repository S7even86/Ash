"""Listet alle Abhängigkeiten eines Pack-Unterordners (ohne Maps) im Lager und schreibt die Migrationsliste.
Aufruf: ue_remote.py "lager_deps.py <Pack> <Unterordner>" --project AshLager"""
import sys
import unreal

TAG = "ASH-LAGER"


def fail(msg):
    print(f"{TAG} FAILED {msg}")
    raise RuntimeError(msg)


if len(sys.argv) < 3:
    fail("Parameter <Pack> <Unterordner> fehlen")
pack, sub = sys.argv[1], sys.argv[2]
root = f"/Game/Vendor/{pack}"
ar = unreal.AssetRegistryHelpers.get_asset_registry()
opts = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=False,
    include_hard_management_references=False)
seeds = sorted({str(a.package_name) for a in ar.get_assets_by_path(f"{root}/{sub}", recursive=True)
                if "/Maps/" not in str(a.package_name)})
if not seeds:
    fail(f"keine Assets unter {root}/{sub}")
seen, todo = set(seeds), list(seeds)
while todo:
    for dep in ar.get_dependencies(todo.pop(), opts) or []:
        dep = str(dep)
        if not dep.startswith("/Script/") and dep not in seen:
            seen.add(dep)
            todo.append(dep)
outside = sorted(p for p in seen if p.startswith("/Game/") and not p.startswith(root + "/"))
engine = sorted(p for p in seen if not p.startswith("/Game/"))  # /Engine/ und Plugin-Inhalte (z. B. /ACLPlugin/)
for p in outside:
    print(f"{TAG} OUTSIDE {p}")
mounts = sorted({"/" + p.split("/")[1] + "/" for p in engine})
print(f"{TAG} ENGINE/PLUGIN {mounts}")
out = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + f"lager_{pack}_{sub.replace(chr(47), chr(95))}.txt"
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(seeds) + "\n")
print(f"{TAG} DEPS seeds={len(seeds)} gesamt={len(seen)} engine={len(engine)} outside={len(outside)} liste={out}")
