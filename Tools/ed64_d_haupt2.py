# ed64 Befund 3 + 2: Startbild schluckt die Taste (Landing zu, kein Continue); Set out startet die in Worlds gewaehlte Welt.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
M = "/Game/Ash/UI/Menus/"
mm = unreal.load_asset(M + "WBP_AshMainMenu")
BT.compile_blueprint(mm)
print("VOR MainMenu", {k: v for k, v in zaehle(mm).items() if k in ("OnKeyDown", "Weiterspielen")})
SG = '''(fn StartGewaehlt ()
  (bind _name (|BPI_GameInstance_GetServerSaveName (Game|GetGameInstance)))
  (bind _saves (|BPI_GameInstance_GetSaves (Game|GetGameInstance)))
  (if (Utilities|Map|Contains _saves _name)
    (bind _value (Utilities|Map|Find _saves _name))
    (bind (_sn _lp _cr _lv) (Utilities|Struct|BreakSSaveSelectorData _value))
    (Development|PrintString "[AshStart] Set out: chosen world" false)
    (Class|BPCLobbyComponent|SetHostCountdownTime (select (> (Utilities|Array|Length (Class|GameStateBase|GetPlayerArray (Game|GetGameState))) 1) 5 0) (Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0)))
    (Class|WLobbyMenu|StartGame (Variables|Default|GetLobby) _lv)
    (else
      (CallFunction|Weiterspielen))))'''
schreibe(mm, "StartGewaehlt", SG, muss=("StartGame", "Weiterspielen", "GetSaves"))
BT.compile_blueprint(mm)
print("NACH MainMenu", {k: v for k, v in zaehle(mm).items() if k in ("OnKeyDown", "StartGewaehlt")})
