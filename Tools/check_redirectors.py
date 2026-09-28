# Prüft nach dem Content-Umzug, wer noch auf Redirectors (alte Pfade) zeigt.
# Ausgabe: Anzahl Redirectors, Verweiser gruppiert nach Bereich. "REDIRECTOR CHECK PASSED" nur, wenn kein
# echtes Asset (außer anderen Redirectors) mehr auf einen Redirector verweist – dann dürfen die alten Ordner weg.
import unreal

AR = unreal.AssetRegistryHelpers.get_asset_registry()
REDIRECTOR = unreal.TopLevelAssetPath("/Script/CoreUObject", "ObjectRedirector")
all_redirectors = {str(a.package_name) for a in AR.get_assets_by_class(REDIRECTOR)}
# Nur Projekt-Redirectors (/Game/…); Engine- und Plugin-Inhalte (/Engine, /Niagara, /Landmass …) bringen eigene mit.
redirector_pkgs = {p for p in all_redirectors if p.startswith("/Game/")}
print("ASH-REDIR redirectors:", len(redirector_pkgs), "(engine/plugins ignored:", len(all_redirectors) - len(redirector_pkgs), ")")

groups = {}
for pkg in sorted(redirector_pkgs):
    for ref in AR.get_referencers(pkg, unreal.AssetRegistryDependencyOptions()):
        ref = str(ref)
        if ref in redirector_pkgs:
            continue
        key = "/".join(ref.split("/")[:5])
        groups.setdefault(key, set()).add(ref)

total = sum(len(v) for v in groups.values())
for key, refs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    print(f"ASH-REDIR {len(refs):5d} referencers under {key}  e.g. {sorted(refs)[0]}")
print("ASH-REDIR referencing packages:", total)
print("REDIRECTOR CHECK PASSED" if total == 0 else "REDIRECTOR CHECK FAILED")
