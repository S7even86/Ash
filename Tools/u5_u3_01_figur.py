# U5 u3 Schritt 1 (trocken vorbereitet 09.11.): MH_Ash_M wird die Spielfigur in H:\ASH (Metahuman-Zweig von UMPS, Entscheidung 09.11.).
#  a) BFL_Ash „Get Gender Body“: Select-Eingang Metahuman (bisher Oskar m_tal_nrw_body) → SKM_MH_Ash_M_BodyMesh (Pin-Wert).
#  b) BFL_Ash Vorgaben (Klassen-Standardwerte): Default Torso[Metahuman] leer, Default Bottom[Metahuman] = SK_AshBruche_Knie_MH, Boots leer.
#  c) BFL_Ash Listen Face/Hair/Beard/Eyebrows Customization[Metahuman]: Kopf K1 (ash_figur_teile.csv) und die K1-Grooms mit Bindungen
#     (ash_figur_grooms.csv, ash_figur_bindungen.csv) statt Oskars Teilen. Erster Eintrag je Liste = Standard.
#  d) Ash-Körper: Material Slot 0 = M_AshSkinBaked (Kleidung-Kapitel), Körper nicht in der Strahlverfolgung (visible_in_ray_tracing aus).
# Jede Änderung wird vorher/nachher ausgegeben (gegenlesen), danach kompilieren und speichern. Abbruch bei Play oder fehlenden Assets.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_01_figur.py" --project Ash --timeout 120
import csv
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-01"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
KOERPER = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
OSKAR = "/Game/MetaHumans/Oskar/Male/Tall/NormalWeight/Body/m_tal_nrw_body.m_tal_nrw_body"
BRUCHE = "/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH"
HAUT = "/Game/Ash/Characters/Player/Kleidung/M_AshSkinBaked"
eal = unreal.EditorAssetLibrary
for pfad in (KOERPER, BRUCHE, HAUT):
    if not eal.does_asset_exist(pfad):
        raise RuntimeError(f"{TAG}: fehlt {pfad}")

teile = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")))
grooms = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")))
bindungen = {(r["kopf"], r["groom"]): r["binding"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_bindungen.csv", encoding="utf-8"))}
koepfe = [r for r in teile if r["art"] == "Kopf" and r["geschlecht"] == "M"]
if not koepfe:
    raise RuntimeError(f"{TAG}: kein Kopf in ash_figur_teile.csv")


def soft(pfad):
    return unreal.SoftObjectPath(pfad if "." in pfad.rsplit("/", 1)[1] else f"{pfad}.{pfad.rsplit('/', 1)[1]}")


def schluessel_metahuman(karte):
    for k in karte.keys():
        if "Metahuman" in str(k) or "NewEnumerator3" in str(k):
            return k
    raise RuntimeError(f"{TAG}: Schlüssel Metahuman fehlt in {list(karte.keys())}")


def feld(struktur, name):
    """Blueprint-Struktur: Feld per Anzeigename, sonst über den verlängerten Namen (Name_12_ABC…)."""
    try:
        return struktur.get_editor_property(name)
    except Exception:  # noqa: BLE001
        kandidat = next(k for k in dir(struktur) if k.lower().startswith(name.lower() + "_"))
        return struktur.get_editor_property(kandidat)


def setze_feld(struktur, name, wert):
    try:
        struktur.set_editor_property(name, wert)
    except Exception:  # noqa: BLE001
        kandidat = next(k for k in dir(struktur) if k.lower().startswith(name.lower() + "_"))
        struktur.set_editor_property(kandidat, wert)


bp = unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Ash")

# a) Select-Pin in „Get Gender Body“
g = BT.get_graph(bp, "Get Gender Body")
getroffen = 0
for info in BT.get_node_infos(BT.find_nodes(g, "")):
    for p in info.input_pins:
        if "m_tal_nrw_body" in str(p.value):
            neu = str(p.value).replace(OSKAR, f"{KOERPER}.SKM_MH_Ash_M_BodyMesh")
            BT.set_pin_value(p.pin_id, neu)
            getroffen += 1
            print(f"{TAG} a) Pin {p.name}: {p.value} → {neu}")
if getroffen != 1:
    raise RuntimeError(f"{TAG}: Oskar-Pin in Get Gender Body nicht eindeutig ({getroffen}); nichts weiter geändert")

# b) Vorgaben
cdo = unreal.get_default_object(bp.generated_class())
def vorgabe(namen, wert):
    for n in namen:
        try:
            karte = cdo.get_editor_property(n)
        except Exception:  # noqa: BLE001
            continue
        k = schluessel_metahuman(karte)
        print(f"{TAG} b) {n}[Metahuman]: {karte[k]} → {wert}")
        karte[k] = wert
        cdo.set_editor_property(n, karte)
        return True
    print(f"{TAG} b) WARNUNG: Eigenschaft {namen} nicht gefunden")
    return False
vorgabe(("Default Torso", "DefaultTorso"), unreal.SoftObjectPath())
vorgabe(("Default Bottom", "DefaultBottom"), soft(BRUCHE))
vorgabe(("Default Boots", "DefaultBoots", "Default Boots Mesh"), unreal.SoftObjectPath())

# c) Listen: Gesicht und Grooms K1 (Reihenfolge: erster Eintrag = Standard)
def liste_setzen(eigenschaft, eintraege):
    karte = cdo.get_editor_property(eigenschaft)
    k = schluessel_metahuman(karte)
    liste_struct = karte[k]
    alt = feld(liste_struct, "CustomizationList")
    if len(alt) == 0:
        raise RuntimeError(f"{TAG}: {eigenschaft}[Metahuman] ist leer, keine Vorlage für den Eintrag")
    vorlage = alt[0]
    neu = unreal.Array(type(vorlage))
    for name, mesh, binding in eintraege:
        e = vorlage.copy()
        setze_feld(e, "ItemName", unreal.Text(name))
        setze_feld(e, "ItemMesh", soft(mesh))
        if binding:
            setze_feld(e, "BindingAsset", soft(binding))
        neu.append(e)
    print(f"{TAG} c) {eigenschaft}[Metahuman]: {len(alt)} Einträge → {len(neu)}: {[n for n, _, _ in eintraege]}")
    setze_feld(liste_struct, "CustomizationList", neu)
    karte[k] = liste_struct
    cdo.set_editor_property(eigenschaft, karte)

liste_setzen("Face Customization", [(r["name_en"], r["asset"], "") for r in koepfe])
def groom_eintraege(praefix):
    out = []
    for r in grooms:
        if r["kopf"] == "Kopf_K1" and r["groom"].startswith(praefix):
            out.append((r["groom"].split("_", 1)[1], r["asset"], bindungen.get((r["kopf"], r["groom"]), "")))
    return out
liste_setzen("Hair Customization", groom_eintraege("Haar_"))
liste_setzen("Beard Customization", groom_eintraege("Bart_"))
liste_setzen("Eyebrows Customization", groom_eintraege("Brauen_"))

BT.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(BT.read_graph_dsl(g))

# d) Körper-Material und Strahlverfolgung
koerper = unreal.load_asset(KOERPER)
mats = koerper.get_editor_property("materials")
alt0 = mats[0].get_editor_property("material_interface")
mats[0].set_editor_property("material_interface", unreal.load_asset(HAUT))
koerper.set_editor_property("materials", mats)
print(f"{TAG} d) Körper-Material Slot 0: {alt0.get_name() if alt0 else None} → M_AshSkinBaked")
eal.save_loaded_asset(koerper, only_if_is_dirty=False)
print(f"{TAG} fertig – im Play prüfen: Tools/u5_u3_check_figur.py (Schritt 01), Bild u3_01_figur_vorn.png")
