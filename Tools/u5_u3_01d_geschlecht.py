# U5 u3 Schritt 1 a/b (Freigabe Überwacher 09.11.): Ash hat nur MetaHuman-Spieler.
#   a) ThirdPersonCharacter „Get Gender Value“: Rückfall ohne Spielstand von Male (NewEnumerator0) auf Metahuman (NewEnumerator3), ein Pin-Wert.
#   b) Lokaler Spielstand SAV_Customization (Slot wie „Save Customization“ in BPC_LobbyComponent über BFL_SavingSystem „Get Customization Save Slot Name“):
#      GenderType = Metahuman schreiben, sonst nichts ändern, nichts löschen. Gibt es keinen Spielstand, wird keiner angelegt (Rückfall greift).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_01d_geschlecht.py" --project Ash --timeout 120
import re
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-01d"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary

# a) Rückfall
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
g = BT.get_graph(bp, "Get Gender Value")
vorher = str(BT.read_graph_dsl(g))
with open("H:/ASH/Saved/u5_u3/ThirdPersonCharacter__Get_Gender_Value__vorher.dsl", "w", encoding="utf-8") as h:
    h.write(vorher)
treffer, alle = [], []
for info in BT.get_node_infos(BT.find_nodes(g, "")):
    titel = str(getattr(info, "title", getattr(info, "name", "")))
    for p in info.input_pins:
        if str(p.value) == "NewEnumerator0":
            alle.append((titel, str(p.name)))
            if str(p.name) == "Gender":   # Rückgabe-Pins „Gender“ beider Return-Knoten; der verbundene (then) ignoriert den Vorgabewert
                treffer.append(p)
print(f"{TAG} a) Pins mit Male: {alle}")
if not alle and '(return "NewEnumerator3")' in vorher:
    print(f"{TAG} a) Rückfall steht schon auf Metahuman (Wiederholungslauf)")
else:
    if not treffer or len(treffer) > 2:
        raise RuntimeError(f"{TAG}: Rückfall-Pins unerwartet ({len(treffer)} von {len(alle)}); nichts geändert")
    for p in treffer:
        BT.set_pin_value(p.pin_id, "NewEnumerator3")
    nachher = str(BT.read_graph_dsl(g))
    if '(return "NewEnumerator3")' not in nachher:
        raise RuntimeError(f"{TAG}: Rückfall nicht gesetzt:\n{nachher}")
    BT.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(f"{TAG} a) Get Gender Value Rückfall Male → Metahuman, kompiliert, gespeichert\n{nachher}")

# b) Spielstand
slot = None
for pfad in eal.list_assets("/Game/Ash/Core", recursive=True, include_folder=False):
    if "Saving" in pfad.rsplit("/", 1)[1]:
        lib = unreal.load_asset(pfad.split(".")[0])
        cdo = unreal.get_default_object(lib.generated_class())
        for fn in ("Get Customization Save Slot Name", "GetCustomizationSaveSlotName"):
            try:
                slot = str(cdo.call_method(fn))
                break
            except Exception:  # noqa: BLE001
                continue
        if slot:
            print(f"{TAG} b) Slot-Name aus {pfad.rsplit('/', 1)[1]}: {slot}")
            break
if not slot:
    kandidaten = [p.stem for p in __import__("pathlib").Path("H:/ASH/Saved/SaveGames").glob("SAVE_*.sav")]
    print(f"{TAG} b) Slot-Funktion nicht aufrufbar; vorhandene SAVE_-Spielstände: {kandidaten}")
    slot = "SAVE_Customization" if "SAVE_Customization" in kandidaten else (kandidaten[0] if len(kandidaten) == 1 else None)
if not slot:
    print(f"{TAG} b) kein eindeutiger Spielstand-Slot – Rückfall aus a) gilt, nichts geschrieben")
else:
    save = unreal.GameplayStatics.load_game_from_slot(slot, 0)
    if save is None:
        print(f"{TAG} b) Slot {slot} leer – Rückfall aus a) gilt, nichts geschrieben")
    else:
        print(f"{TAG} b) Spielstand-Klasse {save.get_class().get_name()}")
        name = next((n for n in ("Customization Data", "CustomizationData") if True), None)
        daten = None
        for n in ("Customization Data", "CustomizationData"):
            try:
                daten = save.get_editor_property(n)
                name = n
                break
            except Exception:  # noqa: BLE001
                continue
        if daten is None:
            raise RuntimeError(f"{TAG}: Feld Customization Data nicht gefunden")
        text = daten.export_text()
        print(f"{TAG} b) vorher: {text[:300]}")
        neu = re.sub(r"(GenderType[A-Za-z0-9_]*=)NewEnumerator[0-9]+", r"\1NewEnumerator3", text)
        # Aussehen wie die Lobby bei Auswahl „Metahuman“ aus den neuen Listen (K1, erste Einträge) – nur mit Freigabe,
        # Schalter: Datei H:/ASH/Saved/qa/u5/AUSSEHEN_SCHREIBEN vorhanden.
        import csv, os
        if os.path.exists("H:/ASH/Saved/qa/u5/AUSSEHEN_SCHREIBEN"):
            def ref(pfad):
                return f'"{pfad}.{pfad.rsplit("/", 1)[1]}"'
            teile = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")))
            grooms = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")))
            kopf = next(r["asset"] for r in teile if r["art"] == "Kopf" and r["geschlecht"] == "M")
            erster = lambda praefix: next(r["asset"] for r in grooms if r["kopf"] == "Kopf_K1" and r["groom"].startswith(praefix))
            werte = {"FaceMesh": ref(kopf), "HairMesh": ref(erster("Haar_")), "BeardMesh": ref(erster("Bart_")), "Eyebrows": ref(erster("Brauen_"))}
            for feld, wert in werte.items():
                neu, n = re.subn(rf"({feld}_[0-9A-F_]+=)[^,()]*", rf"\g<1>{wert}", neu)
                print(f"{TAG} b) {feld} → {wert} ({n} Stelle)")
        if neu == text:
            print(f"{TAG} b) GenderType stand schon auf Metahuman oder Feld nicht gefunden – nichts geschrieben")
        else:
            daten.import_text(neu)
            try:
                save.set_editor_property(name, daten)
            except Exception:  # noqa: BLE001  Blueprint-Variable nicht „Instance Editable“ → Merkmal am SaveGame-Blueprint setzen (nur Editor-Flag, keine Logik)
                sav_bp = unreal.load_asset("/Game/Ash/Core/Save/SAV_Customization")
                BT.set_variable_instance_editable(sav_bp, name, True)
                BT.compile_blueprint(sav_bp)
                eal.save_loaded_asset(sav_bp, only_if_is_dirty=False)
                print(f"{TAG} b) SAV_Customization: Variable „{name}“ auf Instance Editable gesetzt und gespeichert")
                save = unreal.GameplayStatics.load_game_from_slot(slot, 0)
                daten = save.get_editor_property(name)
                daten.import_text(neu)
                save.set_editor_property(name, daten)
            ok = unreal.GameplayStatics.save_game_to_slot(save, slot, 0)
            print(f"{TAG} b) nachher: {save.get_editor_property(name).export_text()[:300]} | gespeichert={ok}")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
