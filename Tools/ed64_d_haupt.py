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
    (bind _level_12_425de04748a6b4eedcdf5a9a28471620 (Utilities|Struct|BreakSSaveSelectorData _value))
    (Development|PrintString "[AshStart] Set out: chosen world" false)
    (Class|BPCLobbyComponent|SetHostCountdownTime (select (> (Utilities|Array|Length (Class|GameStateBase|GetPlayerArray (Game|GetGameState))) 1) 5 0) (Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0)))
    (Class|WLobbyMenu|StartGame (Variables|Default|GetLobby) _level_12_425de04748a6b4eedcdf5a9a28471620)
    (else
      (CallFunction|Weiterspielen))))'''
schreibe(mm, "StartGewaehlt", SG, muss=("StartGame", "Weiterspielen", "GetSaves"))
KEY = '''(fn OnKeyDown (MyGeometry InKeyEvent)
  (bind _ls (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Menus/WBP_AshLanding.WBP_AshLanding_C"))
  (if (> (Utilities|Array|Length _ls) 0)
    (bind _al (Utilities|Casting|CastToWBP_AshLanding (Utilities|Array|Get(acopy) _ls))
      (:then
        (Class|WBPAshLanding|HmWeiter _al)
        (return (Widget|EventReply|Handled)))
      (:CastFailed
        (return (Widget|EventReply|Handled)))))
  (if (Widget|Panel|HasAnyChildren (Class|WLobbyMenu|GetSecondaryMenu (Variables|Default|GetLobby)))
    (return (Widget|EventReply|Unhandled))
    (elif (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))) "E")
      (CallFunction|Annehmen)
      (return (Widget|EventReply|Handled))
      (else
        (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
          (:Accept
            (CallFunction|Annehmen)
            (return (Widget|EventReply|Handled)))
          (:Back
            (CallFunction|Zurueck)
            (return (Widget|EventReply|Handled)))
          (:Invalid
            (if (Widget|IsVisible (Variables|WBP_AshMainMenu|GetRueckfrage))
              (return (Widget|EventReply|Unhandled))
              (else
                (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
                  (:Up
                    (CallFunction|Schritt self -1)
                    (return (Widget|EventReply|Handled)))
                  (:Down
                    (CallFunction|Schritt self 1)
                    (return (Widget|EventReply|Handled)))
                  (:Invalid
                    (return (Widget|EventReply|Unhandled))))))))))))'''
schreibe(mm, "OnKeyDown", KEY, muss=("HmWeiter", "Annehmen", "Zurueck"))
BT.compile_blueprint(mm)
print("NACH MainMenu", {k: v for k, v in zaehle(mm).items() if k in ("OnKeyDown", "StartGewaehlt")})
