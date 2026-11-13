# ED56 Schritt 2: BFL_AshSicher - Kopf-Funktionen (KopfBauen, KopfSchreiben, KopfNachschreiben, KopfLesen, KopfStand), SicherSchreiben und SicherLoeschen erweitert.
# Play darf nicht laufen. Speichert NICHT (Speichern in ed56_save.py nach Gegenlesen).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED56-A2: Play laeuft")
b = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher")
SG = unreal.SaveGame.static_class(); OB = unreal.Object.static_class()
KP = "/Game/Ash/Core/Save/SAV_AshKopf.SAV_AshKopf_C"; SD = "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C"


def cnt():
    return {k: len(BT.find_nodes(g, "")) for k, g in bt_dsl.graphs(b).items()}


print("ED56-A2 Knoten vorher", cnt())


def J(*t):
    acc = t[-1]
    for x in reversed(t[:-1]):
        acc = '(Utilities|String|Append %s (Utilities|String|Append "|" %s))' % (x, acc)
    return acc


def S(f, v):
    return "(Class|SAVAshKopf|Set%s :self _assav_ash_kopf :%s %s)" % (f, f, v)


def G(f):
    return "(Class|SAVAshKopf|Get%s :self _assav_ash_kopf)" % f


def SV(f):
    return "(Class|SAVServerData|Get%s :self _assav_server_data)" % f


def NM(n):
    return "(Utilities|String|ToString(Name) %s)" % n


F = {}
F["KopfBauen"] = ([("Spiel", SG), ("Kopf", SG, "out")], f"""(fn KopfBauen (Spiel)
  ; Kopf (nur die Felder der Menue-Listen) aus einem vollen SAV_ServerData oder SAV_AshCharacter bauen; KArt 0 = weder noch
  (bind ko (SaveGame|CreateSaveGameObject "{KP}"))
  (Utilities|Casting|CastToSAV_AshKopf :Object ko
    (:then
      (Class|SAVAshKopf|SetKVersion :self _assav_ash_kopf :KVersion 1)
      (Utilities|Casting|CastToSAV_ServerData :Object Spiel
        (:then
          {S("KArt", "1")}
          {S("KTag", SV("AshTag"))}
          {S("KUhr", SV("AshUhrzeit"))}
          {S("KSpielzeit", SV("AshSpielzeit"))}
          {S("KHerkunft", SV("AshHerkunft"))}
          {S("KStufe", SV("AshReiseStufe"))}
          {S("KWerDarf", SV("AshWerDarf"))}
          {S("KZuletzt", SV("AshZuletzt"))}
          {S("KSicherungen", "(Utilities|Map|Values " + SV("AshSicherungen") + ")")}
          (return ko))
        (:CastFailed
          (Utilities|Casting|CastToSAV_AshCharacter :Object Spiel
            (:then
              (bind (inv arm lvl xp hol unl cur sv ag pw) (Utilities|Struct|BreakSPlayerSave (Class|SAVAshCharacter|GetPlayerData :self _assav_ash_character)))
              (bind (sp1 ex1 l1) (Utilities|Struct|BreakSSkillDataSave sv))
              (bind (sp2 ex2 l2) (Utilities|Struct|BreakSSkillDataSave ag))
              (bind (sp3 ex3 l3) (Utilities|Struct|BreakSSkillDataSave pw))
              (bind (h c l f b v m s) (Utilities|Struct|BreakSPlayerArmor arm))
              {S("KArt", "2")}
              {S("KLevel", "lvl")}
              {S("KSkillS", "l1")}
              {S("KSkillA", "l2")}
              {S("KSkillP", "l3")}
              {S("KSpielzeit", "(Class|SAVAshCharacter|GetSpielzeit :self _assav_ash_character)")}
              {S("KWelt", "(Class|SAVAshCharacter|GetLetzteWelt :self _assav_ash_character)")}
              {S("KGetragen", J(NM("h"), NM("c"), NM("l"), NM("f"), NM("b"), NM("v"), NM("m"), NM("s")))}
              (return ko))
            (:CastFailed
              (return ko))))))
    (:CastFailed
      (return ko))))""", ("KopfBauen", "BreakSPlayerSave", "BreakSSkillDataSave", "BreakSPlayerArmor", "SetKSkillP", "SetKSicherungen"))
F["KopfSchreiben"] = ([("WorldContextObject", OB), ("Spiel", SG), ("Slot", "string"), ("Ok", "bool"), ("Fertig", "bool", "out")], """(fn KopfSchreiben (WorldContextObject Spiel Slot Ok)
  ; nach erfolgreichem Speichern: Kopf nach <Slot>_kopf (einfaches Speichern genuegt, der Kopf ist aus dem vollen Stand neu herstellbar)
  (if (or (not Ok) (Utilities|String|Contains Slot "_DELETED"))
    (return false)
    (else
      (bind ko (CallFunction|KopfBauen :Spiel Spiel))
      (Utilities|Casting|CastToSAV_AshKopf :Object ko
        (:then
          (if (== (Class|SAVAshKopf|GetKArt :self _assav_ash_kopf) 0)
            (return false)
            (else
              (bind w (SaveGame|SaveGameToSlot ko (Utilities|String|Append Slot "_kopf")))
              (Development|PrintString WorldContextObject (Utilities|String|Append "[AshKopf] geschrieben " Slot) false)
              (return w))))
        (:CastFailed
          (return false))))))""", ("KopfBauen", "_kopf", "GetKArt"))
F["KopfNachschreiben"] = ([("WorldContextObject", OB), ("Slot", "string"), ("Kopf", SG, "out")], """(fn KopfNachschreiben (WorldContextObject Slot)
  ; Kopf fehlt oder ist unlesbar: vollen Stand laden (mit Neben-Slot-Fallback), Kopf bauen und nachschreiben
  (bind voll (CallFunction|SicherLaden :WorldContextObject WorldContextObject :Slot Slot :Erwartet "SAV_"))
  (bind ko (CallFunction|KopfBauen :Spiel voll))
  (Utilities|Casting|CastToSAV_AshKopf :Object ko
    (:then
      (if (== (Class|SAVAshKopf|GetKArt :self _assav_ash_kopf) 0)
        (return ko)
        (else
          (bind w (SaveGame|SaveGameToSlot ko (Utilities|String|Append Slot "_kopf")))
          (Development|PrintString WorldContextObject (Utilities|String|Append "[AshKopf] nachgeschrieben " Slot) false)
          (return ko))))
    (:CastFailed
      (return ko))))""", ("SicherLaden", "KopfBauen", "nachgeschrieben"))
F["KopfLesen"] = ([("WorldContextObject", OB), ("Slot", "string"), ("Kopf", SG, "out")], """(fn KopfLesen (WorldContextObject Slot)
  ; Kopf lesen; fehlt er oder ist er unlesbar (Version/Art), den vollen Stand laden und den Kopf nachschreiben
  (bind ko (SaveGame|LoadGameFromSlot (Utilities|String|Append Slot "_kopf")))
  (Utilities|Casting|CastToSAV_AshKopf :Object ko
    (:then
      (if (and (== (Class|SAVAshKopf|GetKVersion :self _assav_ash_kopf) 1) (!= (Class|SAVAshKopf|GetKArt :self _assav_ash_kopf) 0))
        (Development|PrintString WorldContextObject (Utilities|String|Append "[AshKopf] aus Kopf " Slot) false)
        (return ko)
        (else
          (bind nk (CallFunction|KopfNachschreiben :WorldContextObject WorldContextObject :Slot Slot))
          (return nk))))
    (:CastFailed
      (bind nk (CallFunction|KopfNachschreiben :WorldContextObject WorldContextObject :Slot Slot))
      (return nk))))""", ("KopfNachschreiben", "aus Kopf"))
F["KopfStand"] = ([("WorldContextObject", OB), ("Slot", "string"), ("Stand", SG, "out")], f"""(fn KopfStand (WorldContextObject Slot)
  ; leichter SAV_ServerData nur mit den Anzeige-Feldern der Weltliste (aus dem Kopf); sonst der Kopf selbst (Cast auf SAV_ServerData scheitert wie bei einem fehlenden Stand)
  (bind ko (CallFunction|KopfLesen :WorldContextObject WorldContextObject :Slot Slot))
  (Utilities|Casting|CastToSAV_AshKopf :Object ko
    (:then
      (if (== (Class|SAVAshKopf|GetKArt :self _assav_ash_kopf) 1)
        (bind so (SaveGame|CreateSaveGameObject "{SD}"))
        (Utilities|Casting|CastToSAV_ServerData :Object so
          (:then
            (Class|SAVServerData|SetAshTag :self _assav_server_data :AshTag {G("KTag")})
            (Class|SAVServerData|SetAshUhrzeit :self _assav_server_data :AshUhrzeit {G("KUhr")})
            (Class|SAVServerData|SetAshSpielzeit :self _assav_server_data :AshSpielzeit {G("KSpielzeit")})
            (Class|SAVServerData|SetAshHerkunft :self _assav_server_data :AshHerkunft {G("KHerkunft")})
            (Class|SAVServerData|SetAshReiseStufe :self _assav_server_data :AshReiseStufe {G("KStufe")})
            (Class|SAVServerData|SetAshWerDarf :self _assav_server_data :AshWerDarf {G("KWerDarf")})
            (Class|SAVServerData|SetAshZuletzt :self _assav_server_data :AshZuletzt {G("KZuletzt")})
            (for e {G("KSicherungen")}
              (bind teile (Utilities|String|ParseIntoArray e "|" false))
              (Utilities|Map|Add (Class|SAVServerData|GetAshSicherungen :self _assav_server_data) (Utilities|Array|Get(acopy) teile 0) e))
            (return so))
          (:CastFailed
            (return ko)))
        (else
          (return ko))))
    (:CastFailed
      (return ko))))""", ("KopfLesen", "SetAshZuletzt", "GetAshSicherungen"))
F["SicherSchreiben"] = ([("Spiel", SG), ("Slot", "string"), ("WorldContextObject", OB)], """(fn SicherSchreiben (Spiel Slot WorldContextObject)
  (bind a (SaveGame|SaveGameToSlot Spiel (Utilities|String|Append Slot "_neu")))
  (if a
    (bind b (SaveGame|SaveGameToSlot Spiel Slot))
    (bind kk (CallFunction|KopfSchreiben :WorldContextObject WorldContextObject :Spiel Spiel :Slot Slot :Ok b))
    (return b)
    (else
      (Development|PrintString WorldContextObject (Utilities|String|Append "[AshSave] Neben-Slot FEHLER " Slot) false)
      (return false))))""", ("KopfSchreiben", "_neu", "FEHLER"))
F["SicherLoeschen"] = ([("Slot", "string")], """(fn SicherLoeschen (Slot)
  (bind ok (SaveGame|DeleteGameInSlot Slot))
  (SaveGame|DeleteGameInSlot (Utilities|String|Append Slot "_neu"))
  (SaveGame|DeleteGameInSlot (Utilities|String|Append Slot "_kopf"))
  (return ok))""", ("_kopf", "_neu"))
ORD = ["KopfBauen", "KopfSchreiben", "KopfNachschreiben", "KopfLesen", "KopfStand", "SicherSchreiben", "SicherLoeschen"]
import sys as _s
NUR = [a for a in _s.argv[1:]] or ORD
for n in NUR:
    g0 = bt_dsl.graphs(b).get(n)
    if g0 is not None and n.startswith("Kopf") and "(return" not in str(BT.read_graph_dsl(g0)):
        BT.remove_function_graph(b, n); print("ED56-A2 leere Funktion entfernt", n)
    bt_dsl.ensure_fn(b, n, F[n][0])
    BT.compile_blueprint(b, True)
    prm, code, must = F[n]
    d = bt_dsl.write_fn(b, n, prm, code, muss=must)
    print("ED56-A2", n, "ok", len(d.splitlines()), "Zeilen")
print("ED56-A2 Knoten nachher", cnt())
open("H:/ASH/Saved/qa/hm/ed56_bfl_neu.txt", "w", encoding="utf-8").write("\n".join("#### %s\n%s" % (k, BT.read_graph_dsl(g)) for k, g in bt_dsl.graphs(b).items()))
print("ED56-A2 fertig, nicht gespeichert")
