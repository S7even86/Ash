# U4b Schritt 2: Karten L_Redirector -> L_AshStart, L_Lobby -> L_AshLobby, alte Kartennamen in Blueprints ersetzen.
# Abschnitte einzeln: ue_remote.py "G:/Game/Tools/u4b_karten.py <abschnitt>" --project Ash --timeout 600   (kein Play, Oberfläche Englisch)
#   pruefen    nur lesen: Verweise, ungespeicherte Pakete, Level-Blueprint der Startkarte
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "Ash karten:"
MAPS = "/Game/Ash/World/Maps"
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
ar = unreal.AssetRegistryHelpers.get_asset_registry()


def verweise(pfad):
    opt = unreal.AssetRegistryDependencyOptions(True, True, True, True, True)
    return [str(r) for r in ar.get_referencers(pfad, opt) or []]


def lsb(karte):
    return unreal.find_object(None, f"{MAPS}/{karte}.{karte}:PersistentLevel.{karte}")


if ABSCHNITT == "pruefen":
    print(TAG, "offen:", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
    dirty += [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    print(TAG, "ungespeichert:", dirty)
    for k in ["L_Redirector", "L_Lobby"]:
        print(TAG, k, "Verweise:", verweise(f"{MAPS}/{k}"))
    unreal.load_asset(f"{MAPS}/L_Redirector")
    b = lsb("L_Redirector")
    print(TAG, "LSB:", b)
    if b:
        for g in BT.list_graphs(b):
            print(TAG, g.get_name(), str(BT.read_graph_dsl(g)).replace("\n", " | "))


def pin_setzen(bp, graph, titel, pin, alt, neu):
    g = BT.get_graph(bp, graph)
    n_treffer = 0
    for n in BT.find_nodes(g, title=titel):
        for p in n.list_all_pins():
            if str(p.get_pin_name()) == pin and str(p.get_pin_value()) == alt:
                if not p.set_pin_value(neu):
                    raise RuntimeError(f"{bp.get_name()}.{graph}: {titel}.{pin} nicht gesetzt")
                n_treffer += 1
    print(TAG, f"{bp.get_name()} | {graph} | {titel}.{pin}: {alt} -> {neu} ({n_treffer}x)")
    if n_treffer == 0:
        raise RuntimeError("kein Treffer")


def kompilieren_speichern(bp, paket):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    ok = unreal.EditorAssetLibrary.save_asset(paket, only_if_is_dirty=False)
    print(TAG, "gespeichert" if ok else "NICHT gespeichert", paket)


if ABSCHNITT == "umbenennen":
    # 1) Startkarte öffnet die Menükarte unter neuem Namen
    unreal.load_asset(f"{MAPS}/L_Redirector")
    b = lsb("L_Redirector")
    pin_setzen(b, "EventGraph", "Open Level", "LevelName", "L_Lobby", "L_AshLobby")
    kompilieren_speichern(b, f"{MAPS}/L_Redirector")
    # 2) Karten umbenennen
    for alt, neu in [("L_Redirector", "L_AshStart"), ("L_Lobby", "L_AshLobby")]:
        ok = unreal.EditorAssetLibrary.rename_asset(f"{MAPS}/{alt}", f"{MAPS}/{neu}")
        print(TAG, "umbenannt" if ok else "NICHT umbenannt", alt, "->", neu)
    # 3) Kartennamen als Text
    pc = unreal.load_asset("/Game/Ash/Core/BP_PlayerController")
    pin_setzen(pc, "EventGraph", "Open Level", "LevelName", "L_Redirector", "L_AshStart")
    pin_setzen(pc, "Begin Play", "Not Equal Exactly", "B", "L_Demo", "L_AshLobby")
    kompilieren_speichern(pc, "/Game/Ash/Core/BP_PlayerController")
    sc = unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Shortcuts")
    pin_setzen(sc, "Is Current Level Saveable", "Make Array", "[0]", "L_Demo", "L_AshLobby")
    kompilieren_speichern(sc, "/Game/Ash/Core/Libraries/BFL_Shortcuts")

if ABSCHNITT == "nur_umbenennen":   # zweiter Versuch, nachdem die ini-Dateien die neuen Namen tragen
    for alt, neu in [("L_Redirector", "L_AshStart"), ("L_Lobby", "L_AshLobby")]:
        if unreal.EditorAssetLibrary.does_asset_exist(f"{MAPS}/{alt}"):
            ok = unreal.EditorAssetLibrary.rename_asset(f"{MAPS}/{alt}", f"{MAPS}/{neu}")
            print(TAG, "umbenannt" if ok else "NICHT umbenannt", alt, "->", neu)

if ABSCHNITT == "demonamen":   # L_Showcase und L_Demo in Spielstand-Fenstern und Bibliothek ersetzen
    # Kartenwahl: Eintrag „Testing Hub“ zeigte auf die Paket-Demokarte, jetzt auf die Ash-Testkarte
    ss = unreal.load_asset("/Game/Ash/UI/W_SaveSelector")
    moe = unreal.find_object(None, "/Game/Ash/UI/W_SaveSelector.W_SaveSelector:WidgetTree.W_LevelChooser_Moe")
    print(TAG, "Testing Hub:", moe.get_editor_property("Level Name"), "-> L_AshTests")
    moe.set_editor_property("Level Name", "L_AshTests")
    try:
        pin_setzen(ss, "EventGraph", "CreateModifySave", "Save Data_Level_12_425DE04748A6B4EEDCDF5A9A28471620", "L_Showcase", "L_AshWorld")
    except Exception as e:
        print(TAG, "Pin CreateModifySave nicht gesetzt:", e)
    kompilieren_speichern(ss, "/Game/Ash/UI/W_SaveSelector")
    # Platzhalter-Texte im Designer und Standardwert des Eintrags
    for pfad, widget in [("/Game/Ash/UI/W_SaveSelectorItem", "MapName"), ("/Game/Ash/UI/W_LevelChooser", "MapDescription")]:
        b = unreal.load_asset(pfad)
        tb = unreal.find_object(None, f"{pfad}.{pfad.rsplit('/', 1)[1]}:WidgetTree.{widget}")
        print(TAG, widget, str(tb.get_editor_property("text")), "-> L_AshWorld")
        tb.set_editor_property("text", unreal.Text("L_AshWorld"))
        if widget == "MapName":
            cdo = unreal.get_default_object(b.generated_class())
            d = cdo.get_editor_property("Save Selector Data")
            d.import_text(d.export_text().replace('"L_Showcase"', '"L_AshWorld"'))
            cdo.set_editor_property("Save Selector Data", d)
            print(TAG, "Standardwert:", cdo.get_editor_property("Save Selector Data").export_text()[-60:])
        kompilieren_speichern(b, pfad)
    # Bild je Karte: Fälle der Paket-Karten auf die Ash-Karten umstellen (Bilder bleiben)
    fl = unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Ash")
    g = BT.get_graph(fl, "Get Level Save Image")
    alt = str(BT.read_graph_dsl(g))
    neu = alt.replace("(:L_Showcase", "(:L_AshWorld").replace("(:L_Demo", "(:L_AshTests")
    if neu == alt:
        raise RuntimeError("BFL_Ash: Fälle nicht gefunden")
    BT.write_graph_dsl(g, neu)
    zurueck = str(BT.read_graph_dsl(g))
    print(TAG, "BFL_Ash nachgelesen:", zurueck.replace("\n", " "))
    if zurueck.split() != neu.split():
        raise RuntimeError("BFL_Ash weicht nach dem Schreiben ab, NICHT gespeichert")
    kompilieren_speichern(fl, "/Game/Ash/Core/Libraries/BFL_Ash")

if ABSCHNITT == "bild_faelle":   # Switch-Fälle in BFL_Ash.GetLevelSaveImage umbenennen und neu an die Rückgaben hängen
    BILD = {"L_AshWorld": "T_ScreenshotTemplate_02", "L_AshTests": "T_Demo_Template"}
    fl = unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Ash")
    g = BT.get_graph(fl, "Get Level Save Image")
    sw = BT.find_nodes(g, title="Switch on String")[0]
    if [str(x) for x in sw.get_editor_property("pin_names")] != ["L_AshWorld", "L_AshTests"]:
        sw.set_editor_property("pin_names", ["L_AshWorld", "L_AshTests"])
    rueck = BT.find_nodes(g, title="Return Node")
    for fall, bild in BILD.items():
        p = sw.find_output_pin(fall)
        if p.list_connected_pins():
            continue
        ziel = [r for r in rueck if any(bild in str(x.get_pin_value()) for x in r.list_input_pins())]
        if len(ziel) != 1:
            raise RuntimeError(f"Rückgabe für {bild}: {len(ziel)} Treffer")
        if not p.try_create_connection(ziel[0].find_execute_pin()):
            raise RuntimeError(f"{fall} nicht verbunden")
    zurueck = str(BT.read_graph_dsl(g))
    print(TAG, "BFL_Ash:", " ".join(zurueck.split()))
    erwartet = "(:L_AshWorld (return \"/Game/Ash/Shared/BaseAssets/Assets/Art/UI/T_ScreenshotTemplate_02.T_ScreenshotTemplate_02\")) (:L_AshTests (return \"/Game/Ash/Shared/BaseAssets/Assets/Art/UI/T_Demo_Template.T_Demo_Template\"))"
    if " ".join(erwartet.split()) in " ".join(zurueck.split()):
        kompilieren_speichern(fl, "/Game/Ash/Core/Libraries/BFL_Ash")
    else:
        print(TAG, "BFL_Ash NICHT gespeichert")

if ABSCHNITT == "weiterleitungen":   # Weiterleitungen unter Maps auflösen
    reds = [a for a in ar.get_assets_by_path(MAPS, recursive=True) if str(a.asset_class_path.asset_name) == "ObjectRedirector"]
    print(TAG, "Weiterleitungen:", [str(a.package_name) for a in reds])
    if reds:
        objs = [unreal.load_asset(str(a.package_name)) for a in reds]
        unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers(objs)
        print(TAG, "aufgelöst")

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem) if hasattr(unreal, "LevelEditorSubsystem") else None


def widgets(w, pfad):   # Widgets einer Klasse in der Play-Welt
    cls = unreal.load_class(None, pfad)
    return [o for o in unreal.ObjectIterator(cls) if o.get_path_name().startswith("/Engine/Transient") and "Default__" not in o.get_path_name()]


def pie_welt():
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False) if hasattr(unreal.EditorLevelLibrary, "get_pie_worlds") else []
    return ws[0] if ws else None


if ABSCHNITT == "test_laden":   # Startkarte in den Editor laden (Testkarte hat nichts Ungespeichertes)
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("ungespeicherte Karte offen")
    print(TAG, "geladen", LES.load_level(f"{MAPS}/L_AshStart"))

if ABSCHNITT == "test_stand":   # wo steht das Play gerade?
    w = pie_welt()
    print(TAG, "PIE", LES.is_in_play_in_editor(), "Welt", w.get_path_name() if w else None)
    if w:
        menues = widgets(w, "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C")
        print(TAG, "W_LobbyMenu offen:", len(menues))

if ABSCHNITT == "test_start":   # Host drückt Start -> Spielstand-Fenster -> ersten Stand wählen
    w = pie_welt()
    menu = widgets(w, "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu_C")[0]
    menu.call_method("Start")
    sel = widgets(w, "/Game/Ash/UI/W_SaveSelector.W_SaveSelector_C")
    items = widgets(w, "/Game/Ash/UI/W_SaveSelectorItem.W_SaveSelectorItem_C")
    print(TAG, "Spielstand-Fenster:", len(sel), "Stände:", len(items))
    for it in items:
        print(TAG, "Stand:", it.get_editor_property("Save Selector Data").export_text()[-60:])
    ziel = [it for it in items if '"L_AshWorld"' in it.get_editor_property("Save Selector Data").export_text()] or items
    if ziel:
        print(TAG, "wähle:", ziel[0].get_editor_property("Save Selector Data").export_text()[-60:])
        ziel[0].call_method("Select")

if ABSCHNITT == "test_verlassen":   # Verlassen aus der Spielwelt -> L_AshStart -> L_AshLobby
    w = pie_welt()
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    print(TAG, "PC", pc.get_class().get_name())
    pc.call_method("BPI_PlayerController_Disconnect")
