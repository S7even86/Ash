# ed64 Befund 1: Laden-Fenster (WBP_AshSaveWindow). Laufende Welt nicht loeschbar (Knopf gesperrt, Grund), sonst beiseitelegen (_DELETED),
# Rueckfrage nennt die Welt, Cancel ist der Hauptknopf (Enter bricht ab).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
S = "/Game/Ash/UI/Menus/WBP_AshSaveWindow"
bp = unreal.load_asset(S)
BT.compile_blueprint(bp)
print("VOR", zaehle(bp))
V = "Variables|WBP_AshSaveWindow|Get"
LAUF = '''(fn LaufPruefen ()
  (bind _keys (Variables|Default|GetKeys))
  (if (> (Utilities|Array|Length _keys) 0)
    (bind _k (Utilities|Array|Get(acopy) _keys (Variables|Default|GetAuswahl)))
    (bind _ln (|BPI_GameInstance_GetServerSaveName (Game|GetGameInstance)))
    (if (Utilities|String|EqualExactly(String) _k _ln)
      (Widget|SetIsEnabled (Variables|WBP_AshSaveWindow|GetKnopfLoeschen) false)
      (Widget|SetRenderOpacity (Variables|WBP_AshSaveWindow|GetKnopfLoeschen) 0.5)
      (bind _t (Class|BFLAshMenuDaten|Fmt "hm.w.running"))
      (Widget|SetText(Text) (Variables|WBP_AshSaveWindow|GetLaufGrund) _t)
      (Widget|SetVisibility (Variables|WBP_AshSaveWindow|GetLaufGrund) "HitTestInvisible")
      (else
        (Widget|SetIsEnabled (Variables|WBP_AshSaveWindow|GetKnopfLoeschen) true)
        (Widget|SetRenderOpacity (Variables|WBP_AshSaveWindow|GetKnopfLoeschen) 1.0)
        (Widget|SetVisibility (Variables|WBP_AshSaveWindow|GetLaufGrund) "Collapsed")))
    (else
      (Widget|SetVisibility (Variables|WBP_AshSaveWindow|GetLaufGrund) "Collapsed"))))'''
ZEIGEN = '''(fn Zeigen ()
  (for _index (range (Utilities|Array|Length (Variables|Default|GetKeys)))
    (bind _aswbp_ash_save_row (Utilities|Casting|CastToWBP_AshSaveRow (Widget|Panel|GetChildAt (Variables|WBP_AshSaveWindow|GetListe) _index)))
    (Class|WBPAshSaveRow|Zustand _aswbp_ash_save_row (== _index (Variables|Default|GetAuswahl))))
  (CallFunction|Detail)
  (CallFunction|LaufPruefen))'''
schreibe(bp, "Zeigen", ZEIGEN, muss=("LaufPruefen", "Zustand"))
LOESCHEN = '''(fn Loeschen ()
  (bind _auswahl (Variables|Default|GetAuswahl))
  (bind _keys (Variables|Default|GetKeys))
  (Widget|SetVisibility (Variables|WBP_AshSaveWindow|GetRueckfrage) "Collapsed")
  (if (> (Utilities|Array|Length _keys) 0)
    (bind _output (Utilities|Array|Get(acopy) _keys _auswahl))
    (bind _ln (|BPI_GameInstance_GetServerSaveName (Game|GetGameInstance)))
    (if (not (Utilities|String|EqualExactly(String) _output _ln))
      (bind _ok (Class|BFLAshSicher|SicherBeiseite self _output))
      (if _ok
        (Class|BPIGameInstance|BPIGameInstanceRemoveSavebyName(Message) (Game|GetGameInstance) _output)
        (Variables|Default|SetAuswahl 0)
        (CallFunction|Fuellen)
        (CallFunction|Zeigen)))))'''
schreibe(bp, "Loeschen", LOESCHEN, muss=("SicherBeiseite", "RemoveSaveByName"))
FRAGE = '''(fn FrageAuf ()
  (bind _keys (Variables|Default|GetKeys))
  (if (> (Utilities|Array|Length _keys) 0)
    (bind _k (Utilities|Array|Get(acopy) _keys (Variables|Default|GetAuswahl)))
    (bind _ln (|BPI_GameInstance_GetServerSaveName (Game|GetGameInstance)))
    (if (not (Utilities|String|EqualExactly(String) _k _ln))
      (bind _saves (|BPI_GameInstance_GetSaves (Game|GetGameInstance)))
      (bind _value (Utilities|Map|Find _saves _k))
      (bind _n (Utilities|String|ToString(Name) (Utilities|Struct|BreakSSaveSelectorData _value)))
      (bind _t (Class|BFLAshMenuDaten|Fmt :Key "hm.w.del_ask" :A0 (select (Utilities|String|EqualExactly(String) _n "New Save Game") "Testwelt" _n) :A1 "" :A2 "" :A3 ""))
      (Widget|SetText(Text) (Variables|WBP_AshSaveWindow|GetFrageText) _t)
      (Widget|SetVisibility (Variables|WBP_AshSaveWindow|GetRueckfrage) "Visible")
      (Class|WBPAshWindowFrame|Oeffnen (Variables|WBP_AshSaveWindow|GetFrageRahmen)))))'''
schreibe(bp, "FrageAuf", FRAGE, muss=("hm.w.del_ask", "Oeffnen"))
KEY = '''(fn OnKeyDown (MyGeometry InKeyEvent)
  (if (or (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))) "Delete") (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))) "Entf"))
    (CallFunction|FrageAuf)
    (return (Widget|EventReply|Handled))
    (else
      (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
        (:Accept
          (if (Widget|IsVisible (Variables|WBP_AshSaveWindow|GetRueckfrage))
            (Widget|SetVisibility (Variables|WBP_AshSaveWindow|GetRueckfrage) "Collapsed")
            (else
              (CallFunction|Laden)))
          (return (Widget|EventReply|Handled)))
        (:Back
          (if (Widget|IsVisible (Variables|WBP_AshSaveWindow|GetRueckfrage))
            (Widget|SetVisibility (Variables|WBP_AshSaveWindow|GetRueckfrage) "Collapsed")
            (else
              (Widget|RemoveFromParent self)))
          (return (Widget|EventReply|Handled)))
        (:Invalid
          (if (Widget|IsVisible (Variables|WBP_AshSaveWindow|GetRueckfrage))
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
                  (return (Widget|EventReply|Unhandled)))))))))))'''
schreibe(bp, "OnKeyDown", KEY, muss=("FrageAuf", "Schritt"))
print("NACH", zaehle(bp))
print(str(BT.read_graph_dsl(bt_dsl.graphs(bp)["Loeschen"])))
