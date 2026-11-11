# Reparatur der Verweise im Paket Vendor/ROG_Medieval_Beds in Ash (23.10.): Das Paket wurde im Lager in Unterordnern nacheinander
# einsortiert (bekannte Falle, vendor-migrationen.md 04.10.), darum zeigen Modelle auf /Game/ROG_Medieval_Beds/Materials/… und
# Materialien auf …/Textures/…, die es in Ash nicht gibt (Umleitungen fehlen). Weg ohne Mapping-Raterei:
# 1. Texturen und Materialien vorübergehend auf den alten Pfad verschieben, 2. Master, Instanzen und Modelle von der Platte neu laden
# (alle gespeichert, nichts offen), 3. zurück nach Vendor verschieben (geladene Verweise folgen), 4. alles erzwungen speichern,
# 5. die dabei entstandenen Umleitungen am alten Ort entfernen (eigene Reste von heute, nichts verweist mehr darauf).
# Aufruf im Ash-Editor (kein Play): ue_remote.py "G:/Game/Tools/bett_vendor_reparatur.py" --timeout 600
import unreal

TAG = "ASH-ROGREP"
NEU, ALT = "/Game/Vendor/ROG_Medieval_Beds", "/Game/ROG_Medieval_Beds"
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG} Play läuft")
if unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
    raise RuntimeError(f"{TAG} ungespeicherte Inhaltspakete: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")


def pakete(ordner):
    return sorted({p.split(".")[0] for p in eal.list_assets(ordner, True, False)})


def ist_umleitung(pkg):
    ad = eal.find_asset_data(pkg)
    return ad is not None and str(ad.asset_class_path.asset_name) == "ObjectRedirector"


def verschieben(von, nach):
    daten = []
    for pkg in pakete(von):
        if ist_umleitung(pkg):
            continue
        a = unreal.load_asset(pkg)
        if a is None:
            raise RuntimeError(f"{TAG} {pkg} nicht ladbar")
        daten.append(unreal.AssetRenameData(a, nach, a.get_name()))
    if not at.rename_assets(daten):
        raise RuntimeError(f"{TAG} Verschieben {von} -> {nach} fehlgeschlagen")
    print(f"{TAG} {len(daten)} Assets {von} -> {nach}")


def umleitungen_loeschen(ordner):
    n = 0
    for pkg in pakete(ordner):
        if ist_umleitung(pkg):
            refs = [str(r) for r in (ar.get_referencers(pkg, unreal.AssetRegistryDependencyOptions()) or [])]
            if refs:
                raise RuntimeError(f"{TAG} Umleitung {pkg} wird noch verwendet von {refs[:3]}")
            if not eal.delete_asset(pkg):
                raise RuntimeError(f"{TAG} Umleitung {pkg} nicht löschbar")
            n += 1
    return n


# 1. auf den alten Pfad
verschieben(NEU + "/Textures", ALT + "/Textures")
verschieben(NEU + "/Materials", ALT + "/Materials")
# 2. neu laden: Master, Instanzen, Modelle (jetzt lösen sich ihre Verweise am alten Ort auf)
zu_laden = [p for p in pakete(ALT + "/Materials") + pakete(NEU + "/Meshes") if not ist_umleitung(p)]
ok, _ = unreal.EditorLoadingAndSavingUtils.reload_packages([unreal.load_package(p) for p in zu_laden], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
print(f"{TAG} neu geladen: {len(zu_laden)} Pakete, ok={ok}")
# 3. Vendor-seitige Umleitungen (aus Schritt 1) weg, dann zurück nach Vendor
print(f"{TAG} Vendor-Umleitungen gelöscht: {umleitungen_loeschen(NEU + '/Textures') + umleitungen_loeschen(NEU + '/Materials')}")
verschieben(ALT + "/Materials", NEU + "/Materials")
verschieben(ALT + "/Textures", NEU + "/Textures")
# 4. erzwungen speichern (direkte Vendor-Pfade)
gespeichert = 0
for pkg in pakete(NEU) + ["/Game/Ash/Items/Bed/SM_AshBed_002"]:
    if ist_umleitung(pkg):
        continue
    if not eal.save_asset(pkg, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG} {pkg} nicht gespeichert")
    gespeichert += 1
print(f"{TAG} gespeichert: {gespeichert}")
# 5. alte Umleitungen weg, Ordner weg
print(f"{TAG} alte Umleitungen gelöscht: {umleitungen_loeschen(ALT + '/Textures') + umleitungen_loeschen(ALT + '/Materials')}")
if pakete(ALT):
    raise RuntimeError(f"{TAG} am alten Ort liegt noch etwas: {pakete(ALT)}")
eal.delete_directory(ALT)
# Kontrolle
fehler = []
for pkg in pakete(NEU + "/Meshes"):
    sm = unreal.load_asset(pkg)
    for m in sm.static_materials:
        if m.material_interface is None or not m.material_interface.get_path_name().startswith(NEU):
            fehler.append((sm.get_name(), m.material_interface.get_path_name() if m.material_interface else None))
for pkg in pakete(NEU + "/Materials"):
    a = unreal.load_asset(pkg)
    if isinstance(a, unreal.MaterialInstanceConstant):
        for tp in a.texture_parameter_values:
            t = tp.parameter_value
            if t is None or not t.get_path_name().startswith(NEU):
                fehler.append((a.get_name(), str(tp.parameter_info.name), t.get_path_name() if t else None))
print(f"{TAG} Kontrolle Fehler: {fehler}")
print(f"{TAG} fertig")
