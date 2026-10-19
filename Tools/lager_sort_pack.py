"""Verschiebt /Game/<Pack> im Lager nach /Game/Vendor/<Pack> (Editor-Move), räumt den alten Ort auf, speichert.
Aufruf: ue_remote.py "lager_sort_pack.py <Pack> [Unterordner1,Unterordner2,...]" --project AshLager
Darf erneut laufen: Ist das Pack schon verschoben, wird nur noch der alte Ort aufgeräumt.
Aufräumen: Redirectors am alten Ort bleiben stehen, solange Lager-Karten (Demo, Showroom) darauf verweisen,
sonst werden sie gelöscht; liegengebliebene Duplikate (01.10. Animal Variety Pack: 57 von 220 – vermutlich
ebenfalls Redirectors) → löschen, aber nur, wenn von außerhalb des alten Ordners nichts mehr darauf verweist."""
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
# Zielname abweichend vom Quellpfad (19.10.: /Game/EssentialAnimation/BowAndArrow -> /Game/Vendor/EssentialBowAndArrow): Umgebungsvariable ASH_LAGER_DST
import os
src, dst = f"/Game/{pack}", f"/Game/Vendor/{os.environ.get('ASH_LAGER_DST') or pack}"
eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
refs_opts = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=False,
    include_hard_management_references=False)


def assets_in(path):
    # Paketnamen statt Objektpfade: list_assets liefert bei Redirectors mehrere Objekte je Paket (BP, _C, Default__)
    if not eal.does_directory_exist(path):
        return []
    return sorted({p.split(".")[0] for p in eal.list_assets(path, recursive=True, include_folder=False)})


def sort_one(src, dst):
    n_src, n_dst = len(assets_in(src)), len(assets_in(dst))
    if n_src == 0 and n_dst == 0:
        fail(f"weder {src} noch {dst} enthalten Assets")
    if n_dst == 0:
        if not eal.rename_directory(src, dst):
            fail(f"rename_directory {src} -> {dst} fehlgeschlagen")
        print(f"{TAG} verschoben: {n_src} Assets")
    else:
        print(f"{TAG} {dst} schon belegt ({n_dst}) – nur Aufräumen")
    return n_src, n_dst


def is_redirector(pkg):
    # Python folgt Redirectors beim Laden (load_object/find_object liefern das Ziel), daher Klasse aus der Registry lesen.
    ad = eal.find_asset_data(pkg)
    return ad is not None and str(ad.asset_class_path.asset_name) == "ObjectRedirector"


def cleanup(src, dst, n_src, n_dst):
    kept, orphans = [], []
    for pkg in assets_in(src):
        outside = [str(r) for r in (ar.get_referencers(pkg, refs_opts) or []) if not str(r).startswith(src + "/")]
        if is_redirector(pkg):
            # Redirectors NIE hier löschen (04.10.): Ohne Editor-Fenster kennt die Registry die gerade verschobenen Pakete
            # noch nicht und meldet "keine Verweise" -> gelöschte Redirectors hinterließen tote Pfade (Texturen fehlten).
            # Erst ResavePackages auf Vendor/<Pack>, dann Alt-Ordner statisch prüfen und Redirectors von Hand entfernen.
            kept.append(pkg)
            continue
        if outside:
            fail(f"{pkg} liegt noch am alten Ort und wird verwendet von {outside[:3]}")
        orphans.append(pkg)
    for pkg in orphans:
        if not eal.delete_asset(pkg):
            fail(f"Duplikat/Redirector {pkg} ließ sich nicht löschen")
    eal.save_directory(dst, only_if_is_dirty=False, recursive=True)
    if eal.does_directory_exist(src) and not assets_in(src):
        eal.delete_directory(src)
    left = [p for p in assets_in(src) if not is_redirector(p)]
    n_after = len(assets_in(dst))
    print(f"{TAG} vorher={max(n_src, n_dst)} nachher={n_after} redirectors_behalten={len(kept)} geloescht={len(orphans)} rest_alt={len(left)}")
    if left or n_after < max(n_src, n_dst):
        fail("Anzahl stimmt nicht oder am alten Ort liegen noch echte Assets")


# Optional: nur bestimmte Unterordner verschieben (Komma-Liste). Demo-Karten (Maps/Levels) bleiben so im Lager;
# rename_directory über das ganze Pack bricht ab, wenn eine Demo-Karte in der MRU-Liste der Editor-ini steht
# (Dialog "Source code, config INI ... may need Find/Replace", unbeaufsichtigt = Cancel, 04.10.).
subs = [s.strip("/") for s in sys.argv[2].split(",")] if len(sys.argv) > 2 else [""]
for sub in subs:
    s_src, s_dst = (f"{src}/{sub}", f"{dst}/{sub}") if sub else (src, dst)
    cleanup(s_src, s_dst, *sort_one(s_src, s_dst))
print(f"{TAG} SORTED {pack} {','.join(subs) if subs != [''] else ''}")
