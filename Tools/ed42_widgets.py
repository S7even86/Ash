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
    bp_ = unreal.load_asset(f"{MENUS}/{ARG_HM[0]}")
    g_ = bt_dsl.graphs(bp_)[ARG_HM[1]]
    for k in BT.find_nodes(g_, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
    print(TAG, "RUECKGABE", BT.write_graph_dsl(g_, open(ARG_HM[2], encoding="utf-8").read()))
    print(TAG, "DSL", str(BT.read_graph_dsl(g_)).replace(chr(10), " | "))
