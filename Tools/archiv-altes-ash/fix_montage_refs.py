# Paket 2: Montagen in /Game/Ash/Characters/Animations/Retargeted auf die umgerechneten _MH-Animationen zeigen lassen.
# Hintergrund: Beim Umrechnen einer Montage, deren Animation schon als _MH existiert, legt der Umrechner eine Kopie
# <Name>_MH1 an, benennt sie danach um – die Montage behält aber den Verweis auf das nicht mehr vorhandene _MH1
# (19 Montagen, Befund 29.09.). Die ESRPG-Originalmontage gibt die richtige Reihenfolge der Abschnitte vor:
# Abschnitt i der _MH-Montage bekommt <Animation von Original-Abschnitt i>_MH.
# DRY = True zeigt nur an. Mehrfach ausführbar.
import unreal

DRY = False
OUT = "/Game/Ash/Characters/Animations/Retargeted"
reg = unreal.AssetRegistryHelpers.get_asset_registry()


def source_montage(name):
    """ESRPG-Original zu AM_<X>_MH (gleicher Name ohne _MH)."""
    found = [a for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "AnimMontage"))
             if str(a.asset_name) == name[:-3] and str(a.package_name).startswith("/Game/EasySurvivalRPG/")]
    return unreal.load_asset(str(found[0].package_name)) if found else None


def segments(montage):
    out = []
    for t, track in enumerate(montage.get_editor_property("slot_anim_tracks")):
        for s, seg in enumerate(track.get_editor_property("anim_track").get_editor_property("anim_segments")):
            out.append((t, s, seg))
    return out


opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)


def bad_deps(pkg):
    """Verweise der gespeicherten Datei auf fehlende Pakete oder auf Jess."""
    out = []
    for dep in reg.get_dependencies(pkg, opts) or []:
        dep = str(dep)
        if dep.startswith("/Game/") and (not reg.get_assets_by_package_name(dep) or "/Characters/Jess/" in dep):
            out.append(dep.split("/")[-1])
    return out


fixed, ok, problems = [], 0, []
for ad in reg.get_assets_by_path(OUT, recursive=True):
    if str(ad.asset_class_path.asset_name) != "AnimMontage":
        continue
    name = str(ad.asset_name)
    montage = unreal.load_asset(str(ad.package_name))
    src = source_montage(name)
    if not src:
        problems.append(f"{name}: kein ESRPG-Original")
        continue
    src_segs, dst_segs = segments(src), segments(montage)
    if len(src_segs) != len(dst_segs):
        problems.append(f"{name}: {len(src_segs)} Original-Abschnitte, {len(dst_segs)} umgerechnet")
        continue
    plan = []  # (Spur, Abschnitt, gewünschte Animation) – erst sammeln, damit DRY nichts verändert
    for (t, s, sseg), (_, _, dseg) in zip(src_segs, dst_segs):
        sref, dref = sseg.get_editor_property("anim_reference"), dseg.get_editor_property("anim_reference")
        if not sref:
            continue
        want = unreal.load_asset(f"{OUT}/{sref.get_name()}_MH")
        if not want:
            problems.append(f"{name}: {sref.get_name()}_MH fehlt")
        elif dref != want:
            plan.append((t, s, want))
    on_disk = bad_deps(ad.package_name)
    if not plan and not on_disk:
        ok += 1
        continue
    fixed.append(f"{name} ({len(plan)} Abschnitte, Datei: {on_disk})")
    if DRY:
        continue
    montage.modify()
    tracks = montage.get_editor_property("slot_anim_tracks")
    for t, s, want in plan:
        track = tracks[t]
        anim_track = track.get_editor_property("anim_track")
        segs = anim_track.get_editor_property("anim_segments")
        seg = segs[s]
        seg.set_editor_property("anim_reference", want)
        segs[s] = seg
        anim_track.set_editor_property("anim_segments", segs)
        track.set_editor_property("anim_track", anim_track)
        tracks[t] = track
    montage.set_editor_property("slot_anim_tracks", tracks)
    unreal.EditorAssetLibrary.save_loaded_asset(montage, only_if_is_dirty=False)

# Kontrolle nach dem Speichern: keine Datei im Ordner darf auf ein fehlendes Paket oder auf Jess zeigen
bad = [f"{ad.asset_name}->{d}" for ad in reg.get_assets_by_path(OUT, recursive=True) for d in bad_deps(ad.package_name)]
print("ASH-MONTAGE repariert:", len(fixed), fixed[:25], "| schon richtig:", ok, "| Probleme:", problems)
print("ASH-MONTAGE fehlende/Jess-Verweise im Ordner:", len(bad), bad[:20])
