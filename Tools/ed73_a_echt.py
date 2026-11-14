# ed73 Befund 27: Spielzeit unter einer Stunde in Minuten. Neue Funktion HmZeitText(Sek)->"8 min"/"2 h 5 min", in HmEcht hinter HmTraegtKopf eingehaengt,
# ersetzt dort an beiden Auswahl-Knoten (Option 1) den Stunden-Text. Satzform bleibt id;name;stufe;ZEIT;welt;koennen;traegt.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCharacters")
CODE = '''(fn HmZeitText (Sek)
  (bind _h (Math|Float|Truncate (/ Sek 3600.0)))
  (bind _m (Math|Float|Truncate (/ (- Sek (* _h 3600.0)) 60.0)))
  (if (> _h 0)
    (return (Utilities|String|Append (Utilities|String|ToString(Integer) _h) (Utilities|String|Append " h " (Utilities|String|Append (Utilities|String|ToString(Integer) _m) " min"))))
    (else
      (return (Utilities|String|Append (Utilities|String|ToString(Integer) (select (< _m 1) 1 _m)) " min")))))'''
bt_dsl.ensure_fn(bp, "HmZeitText", (("Sek", "float"), ("Satz", "string", "out")))
dsl = schreibe(bp, "HmZeitText", CODE, params=(("Sek", "float"), ("Satz", "string", "out")), muss=("Truncate", "min"))
print(dsl)
