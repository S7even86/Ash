# ED42 (Nacht 13.11.): Bau-Abschnitte. Von hm_menue.py per exec geladen (teilt dessen Globals). Abschnitte: ed42_titel | ed42_hide
P_LAGER = f"{MENUS}/WBP_AshLager"

if ABSCHNITT_HM == "ed42_titel":   # B: Weltname groß beim Start des Lagers, ca. 3 s, weich ein und aus (Zeitgeber, keine Tick-Änderung)
    bp = P_LAGER
    unreal.load_asset(bp)
    w = add(bp, C["TextBlock"], "WeltTitel", "Wurzel")
    text(w, "", font("F_AshCinzel", "SemiBold", 64, 200), lin("#F0CF7A"), upper=True, shadow=SCHATTEN)
    w.set_editor_property("justification", unreal.TextJustify.CENTER)
    w.set_editor_property("render_opacity", 0.0)
    slot(w, pad=(460, 230, 0, 0), h="CENTER", v="TOP")
    vis(w, "COLLAPSED")
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.WeltTitel"), bIsVariable=True)
    b = unreal.load_asset(bp)
    bt_dsl.ensure_vars(b, [("TitelT0", "float", {})])
    SCHRITT = """(fn TitelSchritt ()
  (bind t (- (Utilities|Time|GetUnpausedTimeSeconds) (Variables|Default|GetTitelT0)))
  (bind a (Math|Float|Clamp(Float) (Math|Float|Min(Float) (/ t 0.8) (/ (- 3.0 t) 0.8)) 0.0 1.0))
  (Widget|SetRenderOpacity (Variables|WBP_AshLager|GetWeltTitel) (* a (* a (- 3.0 (* 2.0 a)))))
  (if (>= t 3.0)
    (Utilities|Time|ClearTimerbyFunctionName self "TitelSchritt")
    (Widget|SetVisibility (Variables|WBP_AshLager|GetWeltTitel) "Collapsed")))"""
    START = """(fn TitelStart ()
  (bind key (Class|BPIGameInstance|BPIGameInstanceGetServerSaveName(Message) (Game|GetGameInstance)))
  (bind (d gef) (Utilities|Map|Find (Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance)) key))
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
  (if (and gef (not (Utilities|String|IsEmpty sn)))
    (Widget|SetText(Text) (Variables|WBP_AshLager|GetWeltTitel) (Utilities|Text|ToText(String) sn))
    (Variables|Default|SetTitelT0 (Utilities|Time|GetUnpausedTimeSeconds))
    (Widget|SetRenderOpacity (Variables|WBP_AshLager|GetWeltTitel) 0.0)
    (Widget|SetVisibility (Variables|WBP_AshLager|GetWeltTitel) "HitTestInvisible")
    (Utilities|Time|SetTimerbyFunctionName self "TitelSchritt" 0.02 true 0.0 0.0)))"""
    bt_dsl.write_fn(b, "TitelSchritt", (), SCHRITT, muss=("ClearTimerbyFunctionName", "SetRenderOpacity"))
    bt_dsl.write_fn(b, "TitelStart", (), START, muss=("SetTimerbyFunctionName", "GetServerSaveName"))
    ge = bt_dsl.graphs(b)["EventGraph"]
    if "TitelStart" not in str(BT.read_graph_dsl(ge)):
        neu, dsl = bt_dsl.hook_after(ge, "|SetLobby", "CallFunction|TitelStart", (3600, 400))
        print(TAG, "Hook ok", "TitelStart" in dsl)
    print(TAG, "Status", kompilieren(bp))
    meine.append(bp)

if ABSCHNITT_HM == "ed42_probe":   # DSL-Text aus Datei in eine Funktion schreiben, Rückgabe zeigen: ed42_probe <BP> <Funktion> <Datei>
    bp_ = unreal.load_asset(ARG_HM[0] if ARG_HM[0].startswith("/") else f"{MENUS}/{ARG_HM[0]}")
    g_ = bt_dsl.graphs(bp_)[ARG_HM[1]]
    for k in BT.find_nodes(g_, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
    print(TAG, "RUECKGABE", BT.write_graph_dsl(g_, open(ARG_HM[2], encoding="utf-8").read()))
    print(TAG, "DSL", str(BT.read_graph_dsl(g_)).replace(chr(10), " | "))

if ABSCHNITT_HM == "ed42_baum":   # Widgetbaum eines Blueprints in Datei: ed42_baum <voller BP-Pfad> <Datei>
    open(ARG_HM[1], "w", encoding="utf-8").write("\n".join(str(e) for e in baum(ARG_HM[0])))


if ABSCHNITT_HM == "ed42_hide":   # C: Knopf „Hide clothing“ im Aussehen-Fenster (nur Ansicht an der Vorschau-Figur, nichts am Spielstand)
    bp = P_PK2 = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
    unreal.load_asset(bp)
    k = knopf(bp, "KnopfKleidung", "Knoepfe", "", "", False)
    w_(bp, "KnopfKleidungText").set_editor_property("text", st("fig.hide_clothing"))
    slot(k, pad=(8, 0, 0, 0))
    reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.KnopfKleidung"),
        newParent=ref(f"{bp_pfad(bp)}:WidgetTree.Knoepfe"), childIndex=1)   # Reihenfolge: Zufall, Kleidung, Gesicht, Fertig, Zurueck
    slot(w_(bp, "KnopfGesicht"), pad=(8, 0, 0, 0))
    vis(k, "COLLAPSED")   # erscheint erst, wenn die Vorschau-Figur Kleidung trägt (HmKleidungPruefen)
    knopf_schein(bp, "KnopfKleidung")
    for n in ("KnopfKleidung", "KnopfKleidungText"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), bIsVariable=True)

if ABSCHNITT_HM in ("ed42_hide", "ed43_hide"):   # Funktionen; ed43: Standard-Unterhose (SK_AshBruche_Knie_MH) bleibt immer sichtbar
    bp = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
    unreal.load_asset(bp)
    b = unreal.load_asset(bp)
    bt_dsl.ensure_vars(b, [("KleidungAus", "bool", {}), ("HoseMerk", "bool", {}), ("HoseSkin", unreal.SkeletalMesh.static_class(), {}), ("HoseAltMat", unreal.MaterialInterface.static_class(), {}),
                           ("BrucheSkin", unreal.SkeletalMesh.static_class(), {}), ("BrucheMat", unreal.MaterialInterface.static_class(), {})])
    cdo_ = unreal.get_default_object(b.generated_class())   # Standard-Unterhose: Defaults der Variablen (kein neues Asset)
    cdo_.set_editor_property("BrucheSkin", unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH"))
    cdo_.set_editor_property("BrucheMat", unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/MI_AshBruche_Leinen"))
    POD = "(Variables|Default|GetPod)"
    VP = "Variables|WBP_AshCharacterPick|Get"
    TEILE = ("Torso", "Bottom", "Feet", "Vest", "Backpack", "Mask")
    bt_dsl.write_fn(b, "KleidungTeil", (("Teil", unreal.SceneComponent.static_class(), "in"), ("Aus", "bool", "in")),
                    """(fn KleidungTeil (Teil Aus)
  (Utilities|IsValid Teil
    (:"Is Valid"
      (Rendering|SetVisibility Teil (not Aus) false))))""", muss=("SetVisibility",))
    bt_dsl.write_fn(b, "KleidungGetragen", (("Teil", unreal.SkinnedMeshComponent.static_class(), "in"), ("Ja", "bool", "out")),
                    """(fn KleidungGetragen (Teil)
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName Teil) "None")
    (return (and (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset Teil)) "None") (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset Teil)) "SK_AshBruche_Knie_MH")))
    (else
      (return false))))""", muss=("GetSkinnedAsset",))
    bt_dsl.write_fn(b, "KleidungHose", (("Aus", "bool", "in"),), f"""(fn KleidungHose (Aus)
  (bind bt (Class|BPLobbyPod|GetBottom {POD}))
  (Utilities|IsValid bt
    (:"Is Valid"
      (if Aus
        (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset bt)) "SK_AshBruche_Knie_MH")
          (Variables|Default|SetHoseSkin (Utilities|Casting|CastToSkeletalMesh :Object (Components|SkinnedMesh|GetSkinnedAsset bt)))
          (Variables|Default|SetHoseAltMat (Rendering|Material|GetMaterial bt 0))
          (Variables|Default|SetHoseMerk true)
          (Components|SkeletalMesh|SetSkeletalMeshAsset bt (Variables|Default|GetBrucheSkin))
          (Rendering|Material|SetMaterial bt 0 (Variables|Default|GetBrucheMat))
          (Rendering|SetVisibility bt true false))
        (else
          (if (Variables|Default|GetHoseMerk)
            (Components|SkeletalMesh|SetSkeletalMeshAsset bt (Variables|Default|GetHoseSkin))
            (Rendering|Material|SetMaterial bt 0 (Variables|Default|GetHoseAltMat))
            (Variables|Default|SetHoseMerk false)))))))""", muss=("GetBrucheSkin", "SetHoseMerk"))
    teile = "\n".join(f"      (CallFunction|KleidungTeil :Teil (Class|BPLobbyPod|Get{t} {POD}) :Aus Aus)" for t in TEILE if t != "Bottom") + "\n      (CallFunction|KleidungHose :Aus Aus)"
    bt_dsl.write_fn(b, "FensterKleidung", (("Aus", "bool", "in"),), f"""(fn FensterKleidung (Aus)
  ({'Variables|Default|'}SetKleidungAus Aus)
  (Widget|SetText(Text) ({VP}KnopfKleidungText) (select Aus {STK('"fig.show_clothing"')} {STK('"fig.hide_clothing"')}))
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {POD}) "None")
{teile}))""", muss=("KleidungTeil", "fig.show_clothing"))
    binds = chr(10).join(f"    (bind a{i} (CallFunction|KleidungGetragen :Teil (Class|BPLobbyPod|Get{t} {POD})))" for i, t in enumerate(TEILE))
    bt_dsl.write_fn(b, "HmKleidungPruefen", (), f"""(fn HmKleidungPruefen ()
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {POD}) "None")
{binds}
    (if (or (or (or (or (or (or a0 a1) a2) a3) a4) a5) (Variables|Default|GetHoseMerk))
      (Widget|SetVisibility ({VP}KnopfKleidung) "Visible")
      (else
        (Widget|SetVisibility ({VP}KnopfKleidung) "Collapsed")))
    (else
      (Widget|SetVisibility ({VP}KnopfKleidung) "Collapsed"))))""", muss=("KleidungGetragen", "Collapsed"))
    print(TAG, "Funktionen ok", kompilieren(bp))

if ABSCHNITT_HM == "ed42_hide2":   # C: Verdrahtung: Klick-Ereignis, Prüfung bei FensterAnwenden, Wiedereinblenden bei FensterSchliessen
    bp = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
    b = unreal.load_asset(bp)
    gs = bt_dsl.graphs(b)
    ge = gs["EventGraph"]
    n0 = len(BT.find_nodes(ge, ""))
    dsl0 = str(BT.read_graph_dsl(ge))
    if "OnClicked(KnopfKleidung)" not in dsl0:
        BT.write_graph_dsl(ge, "(event OnClicked(KnopfKleidung)\n  (CallFunction|FensterKleidung :Aus (not (Variables|Default|GetKleidungAus))))")
    dsl1 = str(BT.read_graph_dsl(ge))
    n1 = len(BT.find_nodes(ge, ""))
    print(TAG, "EventGraph Knoten", n0, "->", n1, "| alte Ereignisse noch da:", dsl0.count("(event "), "->", dsl1.count("(event "), "| Klick da:", "OnClicked(KnopfKleidung)" in dsl1)
    if "HmKleidungPruefen" not in str(BT.read_graph_dsl(gs["FensterAnwenden"])):
        bt_dsl.write_fn(b, "FensterAnwenden", (), """(fn FensterAnwenden ()
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetFigur)) "None")
    (Class|ACAshFigur|FigurAnwenden (Variables|Default|GetFigur) (Variables|Default|GetCode))
    (Class|ACAshFigur|FigurSpeichern (Variables|Default|GetFigur)))
  (CallFunction|FensterAnzeigen)
  (CallFunction|HmKleidungPruefen))""", muss=("FigurSpeichern", "FensterAnzeigen", "HmKleidungPruefen"))
    if "FensterKleidung" not in str(BT.read_graph_dsl(gs["FensterSchliessen"])):
        bt_dsl.write_fn(b, "FensterSchliessen", (), """(fn FensterSchliessen ()
  (CallFunction|FensterKleidung :Aus false)
  (bind _returnvalue (Game|GetPlayerController 0))
  (bind _bp_lobbycomponent (Class|BFLLobby|GetLobbyComponent _returnvalue))
  (Utilities|IsValid _bp_lobbycomponent
    (:"Is Valid"
      (Class|BPCLobbyComponent|FigurAktualisieren _bp_lobbycomponent)
      (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetAlteSicht)) "None")
        (Game|Player|SetViewTargetWithBlend (Game|GetPlayerController 0) (Variables|Default|GetAlteSicht) 0.6 "VTBlend_Cubic" 2.0))
      (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetPod)) "None")
        (Actor|DestroyActor (Variables|Default|GetPod)))
      (CallFunction|FensterLager true)
      (CallFunction|HmMenue false)
      (Widget|RemoveFromParent self))
    (:"Is Not Valid")))""", muss=("FensterKleidung", "DestroyActor", "FensterLager", "SetViewTargetWithBlend", "FigurAktualisieren"))
    print(TAG, "Status", kompilieren(bp))

if ABSCHNITT_HM == "ed42_hide3":   # C: Klick verdrahten wie im Fenster-Generator (Bind-Knoten in EventConstruct, Delegat an eigenes Ereignis)
    bp = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
    b = unreal.load_asset(bp)
    ge = bt_dsl.graphs(b)["EventGraph"]
    if "KlickKleidung" not in str(BT.read_graph_dsl(ge)):
        BT.write_graph_dsl(ge, "(event Custom|KlickKleidung" + chr(10) + "  (CallFunction|FensterKleidung :Aus (not (Variables|Default|GetKleidungAus))))")
    print(TAG, "Ereignis da:", "Custom|KlickKleidung" in str(BT.read_graph_dsl(ge)))
    alle = BT.find_nodes(ge, "")
    hat_bind = False
    for ni in BT.get_node_infos(alle):
        if "BindEventtoOnClicked" in str(ni.type_id):
            for p in ni.input_pins:
                if str(p.name) == "self":
                    for c in p.connected_pins:
                        if "GetKnopfKleidung" in str(c):
                            hat_bind = True
    print(TAG, "Bind schon da:", hat_bind)
    if not hat_bind:
        neu, dsl = bt_dsl.hook_after(ge, "HmNameSetzen", "Button|Event|BindEventtoOnClicked", (4200, 600))
        get = BT.create_node(ge, "Variables|WBP_AshCharacterPick|GetKnopfKleidung", unreal.IntPoint(3900, 800))
        gi = BT.get_node_infos([get])[0]
        out = next(p for p in gi.output_pins)
        selfp = next(p for p in neu.input_pins if str(p.name) == "self")
        BT.connect_pins(out.pin_id, selfp.pin_id)
    knopf_delegaten(ge, {"GetKnopfKleidung": "KlickKleidung"})
    print(TAG, "Status", kompilieren(bp))

if ABSCHNITT_HM == "ed42_dbg":
    import re as _re
    b = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
    ge = bt_dsl.graphs(b)["EventGraph"]
    alle = BT.find_nodes(ge, "")
    infos = BT.get_node_infos(alle)
    kk = _re.sub(r"\(0x[0-9A-Fa-f]+\)", "", "")
    for n, ni in zip(alle, infos):
        t = str(ni.type_id)
        if "GetKnopfKleidung" in t or "KlickKleidung" in t:
            print(TAG, "knoten", n.get_name(), t, [(str(p.name), len(list(p.connected_pins))) for p in list(ni.input_pins) + list(ni.output_pins)])
        if "BindEventtoOnClicked" in t:
            sp = next(p for p in ni.input_pins if str(p.name) == "self")
            dp = next(p for p in ni.input_pins if str(p.name) == "Delegate")
            if len(list(sp.connected_pins)) == 0 or "Kleidung" in str([str(c) for c in sp.connected_pins]):
                print(TAG, "bind", n.get_name(), "self", len(list(sp.connected_pins)), [str(c)[:120] for c in sp.connected_pins], "delegate", len(list(dp.connected_pins)))

if ABSCHNITT_HM == "ed42_dbg2":
    b = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
    ge = bt_dsl.graphs(b)["EventGraph"]
    by = {n.get_name(): n for n in BT.find_nodes(ge, "")}
    bi = BT.get_node_infos([by["K2Node_AddDelegate_49"]])[0]
    gi = BT.get_node_infos([by["K2Node_VariableGet_364"]])[0]
    print(TAG, "bind pins", [(str(p.name), str(p.type_id)) for p in bi.input_pins])
    print(TAG, "get pins", [(str(p.name), str(p.type_id)) for p in gi.output_pins])
    sp = next(p for p in bi.input_pins if str(p.name) == "self")
    out = list(gi.output_pins)[0]
    print(TAG, "connect", BT.connect_pins(out.pin_id, sp.pin_id))
    gi2 = BT.get_node_infos([by["K2Node_VariableGet_364"]])[0]
    print(TAG, "nach", [(str(p.name), len(list(p.connected_pins))) for p in gi2.output_pins])

if ABSCHNITT_HM == "ed42_dbg3":   # falschen Bind-Knoten (Akteur-OnClicked) entfernen, Kette überbrücken, richtigen Typ anzeigen
    b = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
    ge = bt_dsl.graphs(b)["EventGraph"]
    alle = BT.find_nodes(ge, "")
    by = {n.get_name(): n for n in alle}
    infos = {n.get_name(): ni for n, ni in zip(alle, BT.get_node_infos(alle))}
    for nm, ni in infos.items():
        if "BindEventtoOnClicked" in str(ni.type_id):
            sp = next(p for p in ni.input_pins if str(p.name) == "self")
            print(TAG, "typ", nm, str(ni.type_id), [(str(p.name), str(p.type_id)) for p in ni.input_pins][:3])
            break
    bad = infos["K2Node_AddDelegate_49"]
    ex = next(p for p in bad.input_pins if str(p.name) == "execute")
    th = next(p for p in bad.output_pins if str(p.name) == "then")
    vor = list(ex.connected_pins)
    nach = list(th.connected_pins)
    print(TAG, "vor", len(vor), "nach", len(nach))
    if len(vor) == 1 and len(nach) == 1:
        BT.break_pins(vor[0], ex.pin_id)
        BT.break_pins(th.pin_id, nach[0])
        BT.connect_pins(vor[0], nach[0])
        BT.delete_node(by["K2Node_AddDelegate_49"])
        print(TAG, "entfernt und überbrückt")
    BT.delete_node(by["K2Node_VariableGet_364"])
