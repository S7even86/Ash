# U5 u6.5b (10.11. nachts): Eintrag „Appearance“ im Band „Lager vor dem Aufbruch“ (WBP_AshLager, U4b Nacharbeit Schritt 7).
# Reihenfolge neu: Aufbrechen · Bereit · Freunde einladen · Welt-Einstellungen · Appearance · Zurück (6 Einträge; L4 wird Appearance,
# L5 neu = Zurück mit Esc). Appearance öffnet WBP_AshCharacterPick im SecondaryMenu von W_LobbyMenu (Muster Welt-Einstellungen → WBP_AshCoop),
# für Host und Gast. Die Lager-Logik (Zeigen, Schritt, Bestaetigen, OnKeyDown, EventGraph) wird aus den U4b-Vorlagen mit 6 statt 5
# Einträgen neu geschrieben; die Vorlagen bleiben in u4b_menue.py die Quelle. Wiederholbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_05b_lager_eintrag.py" --project Ash --timeout 300
import sys
import unreal

sys.argv = [sys.argv[0], "-"]   # u4b_menue.py nur als Helfer und Vorlagen-Quelle laden
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)
TAG = "ASH-U6-05b"
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
PICK_C = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick.WBP_AshCharacterPick_C"
bp = P_LAGER
b = unreal.load_asset(bp)
if not b:
    raise RuntimeError(f"{TAG}: {P_LAGER} fehlt (U4b Nacharbeit 7 zuerst)")

# --- Designer: L4 = Appearance, L5 = Zurück ---
l4 = w_(bp, "L4")
l4.set_editor_property("Label", unreal.TextLibrary.text_from_string_table(ST_ID, "fig.appearance"))
l4.set_editor_property("TasteZeichen", unreal.Text(""))
l5 = w_(bp, "L5")
if l5:
    l5.set_editor_property("Label", unreal.Text("Back"))          # Mangel c: englisch wie die anderen Einträge
    l5.set_editor_property("TasteZeichen", unreal.Text(""))      # Mangel b: kein Tasten-Kästchen (Menüs nur Klicken)
slot(l4, pad=(0, 0, 0, 8), h="LEFT")
slot(w_(bp, "L3"), pad=(0, 0, 0, 8), h="LEFT")
slot(l4, pad=(0, 0, 0, 30), h="LEFT")
if not w_(bp, "L5"):
    e = add(bp, f"{bp_pfad(P_ITEM)}_C", "L5", "Liste")
    e.set_editor_property("Label", unreal.Text("Back"))
    e.set_editor_property("TasteZeichen", unreal.Text("Esc"))
    slot(e, pad=(0, 0, 0, 8), h="LEFT")
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.L5"), bIsVariable=True)
kompilieren(bp)

# --- Logik: Vorlagen aus u4b_menue.py auf 6 Einträge ---
zeigen = L_ZEIGEN.replace("(range 5)", "(range 6)")
schritt = L_SCHRITT.replace("(select (< roh 0) 4 (select (> roh 4) 0 roh))", "(select (< roh 0) 5 (select (> roh 5) 0 roh))") \
                   .replace("(select (< roh2 0) 4 (select (> roh2 4) 0 roh2))", "(select (< roh2 0) 5 (select (> roh2 5) 0 roh2))")
assert "5 (select (> roh 5)" in schritt and "5 (select (> roh2 5)" in schritt
alt4 = """    (:4
      (if (Variables|Default|GetIstHost)
        (Widget|RemovefromParent self)"""
assert alt4 in L_BEST
best = L_BEST.replace(alt4, f"""    (:4
      (bind w (UserInterface|CreateWidget "{PICK_C}" (Widget|GetOwningPlayer)))
      (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
      (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
      (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))
    (:5
      (if (Variables|Default|GetIstHost)
        (Widget|RemovefromParent self)""")
key = L_KEY.replace("(:Back (Variables|Default|SetAuswahl 4) (CallFunction|Bestaetigen)", "(:Back (Variables|Default|SetAuswahl 5) (CallFunction|Bestaetigen)")
assert "SetAuswahl 5" in key
eg_code = L_EG.replace("(range 5)", "(range 6)")
# Mangel c (Überwacher 10.11.): gemischte Sprachen im Lager → Englisch als Quelle (Regel 09.11.); Deutsch kommt über die String-Tabelle
for de, en in (("nur der Host", "host only"), ("noch nicht bereit", "not ready yet"), ("du bist bereit", "you are ready"),
               ("Lager des Gastgebers", "Host's camp"), ("Eigene Welt", "Own world"), ("Aufbruch in ", "Setting out in "), ("Code ", "Code ")):
    eg_code = eg_code.replace(f'"{de}"', f'"{en}"')
assert eg_code.count("(range 6)") == 2

leeren(BT.get_graph(b, "EventGraph"))
for gn, code in (("Zeigen", zeigen), ("Schritt", schritt), ("Bestaetigen", best), ("OnKeyDown", key)):
    schreiben(graph_neu(b, gn, []), code)
BT.compile_blueprint(b, True)
schreiben(BT.get_graph(b, "EventGraph"), eg_code)
st = kompilieren(bp)
_, n0 = bt_dsl.compile_errors(b.get_name())
BT.compile_blueprint(b, True)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
for gn in ("Zeigen", "Bestaetigen"):
    d = str(BT.read_graph_dsl(BT.get_graph(b, gn)))
    print(TAG, gn, "range 6" in d or "WBP_AshCharacterPick" in d, len(d))
meine.append(bp)
speichern()
print(f"{TAG} PASSED Lager: 6 Einträge, Appearance öffnet {PICK_C.split('/')[-1]}; Status {st}")
