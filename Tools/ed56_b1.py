# ED56 Schritt 3: WBP_AshCharacters - HmEcht liest den Kopf <Platz>_kopf statt den vollen Charakter-Stand; neue Hilfsfunktion HmTraegtKopf.
# Play darf nicht laufen. Speichert NICHT (ed55_save1.py nach Gegenlesen).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED56-B1: Play laeuft")
P = "/Game/Ash/UI/Menus/WBP_AshCharacters"
b = unreal.load_asset(P)
ST = '"/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"'
BFLM = "Class|BFLAshMenuDaten|"
KOP = "Class|SAVAshKopf|"


def zaehle():
    return {k: len(BT.find_nodes(g, "")) for k, g in bt_dsl.graphs(b).items()}


def aufrufe():
    r = {}
    for k, g in bt_dsl.graphs(b).items():
        ns = BT.find_nodes(g, ""); inf = BT.get_node_infos(ns)
        r[k] = sum(1 for i in inf if "CallFunction" in str(i.type_id) or "|" in str(i.type_id) and "Class" in str(i.type_id))
    return r


v0, a0 = zaehle(), aufrufe()
print("ED56-B1 Knoten vorher", v0)


def TX(key):
    return f'(Utilities|String|ToString(Text) (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {ST} :Key "{key}"))'


def JOIN(teile):
    acc = teile[-1]
    for t in reversed(teile[:-1]):
        acc = f'(Utilities|String|Append {t} (Utilities|String|Append ";" {acc}))'
    return acc


def GK(f):
    return f"({KOP}Get{f} :self _assav_ash_kopf)"


PLATZ = '(Utilities|String|Append "CHAR_" (Utilities|String|Append (Utilities|String|ToString(Text) k) (select (Development|IsPackagedforDistribution) "" "_Host")))'
STD = '(select (> sz 0.0) (Utilities|String|ToString(Integer) (Math|Float|Truncate (/ sz 3600.0))) "")'


def REC(welt):
    return JOIN(["(Utilities|String|ToString(Text) k)", "(Utilities|String|ToString(Text) nm)", f"(Utilities|String|ToString(Integer) {GK('KLevel')})", STD, welt, "kt", "tt"])


REC_OHNE = JOIN(["(Utilities|String|ToString(Text) k)", "(Utilities|String|ToString(Text) nm)", '"1"', '""', '""', "ns", "ng"])
ADD = "(Utilities|Array|Add (Variables|Default|GetRecs) %s)"

TRAEGT = f"""(fn HmTraegtKopf (G)
  ; getragene Ausruestung aus der Kennungs-Liste des Kopfes (Kopf, Hals ... Schild, mit | getrennt) in Anzeigenamen, leer = Leer-Satz
  (bind p (Utilities|String|ParseIntoArray G "|" false))
  (bind n1 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 0)))
  (bind n2 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 1)))
  (bind n3 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 2)))
  (bind n4 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 3)))
  (bind n5 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 4)))
  (bind n6 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 5)))
  (bind n7 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 6)))
  (bind n8 ({BFLM}NameVonId :Id (Utilities|Array|Get(acopy) p 7)))
  (bind teile (Utilities|String|ParseIntoArray {JOIN(["n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8"]).replace('";"', '"|"')} "|" true))
  (if (== (Utilities|Array|Length teile) 0)
    (return {TX("hm.ch.nogear")})
    (else
      (return (Utilities|String|JoinStringArray teile ", ")))))"""

ECHT = f"""(fn HmEcht ()
  ; echte Charaktere: Namen aus AshCharacters der Optionen-Datei, Stufe/Spielzeit/Welt/Koennen/Traegt aus dem Kopf <Platz>_kopf (ed56), nicht mehr aus dem vollen Charakter-Stand
  (bind saves (Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance)))
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
  (bind ns {TX("hm.ch.noskills")})
  (bind ng {TX("hm.ch.nogear")})
  (Utilities|Casting|CastToSAV_Options :Object lok
    (:then
      (bind chars (Class|SAVOptions|GetAshCharacters :self _assav_options))
      (for k (Utilities|Map|Keys chars)
        (bind (nm gef) (Utilities|Map|Find chars k))
        (bind kf (Class|BFLAshSicher|KopfLesen :WorldContextObject self :Slot {PLATZ}))
        (Utilities|Casting|CastToSAV_AshKopf :Object kf
          (:then
            (if (== {GK('KArt')} 2)
              (bind sz {GK('KSpielzeit')})
              (bind lws {GK('KWelt')})
              (bind (d2 gef2) (Utilities|Map|Find saves lws))
              (bind ktx ({BFLM}Fmt :Key "hm.ch.skills_line" :A0 (Utilities|String|ToString(Integer) {GK('KSkillS')}) :A1 (Utilities|String|ToString(Integer) {GK('KSkillA')}) :A2 (Utilities|String|ToString(Integer) {GK('KSkillP')}) :A3 ""))
              (bind kt (Utilities|String|ToString(Text) ktx))
              (bind tt (CallFunction|HmTraegtKopf :G {GK('KGetragen')}))
              (if gef2
                (bind (sn2 lp2 ct2 lv2) (Utilities|Struct|BreakSSaveSelectorData d2))
                {ADD % REC("(Utilities|String|ToString(Name) sn2)")}
                (else
                  {ADD % REC('""')}))
              (else
                {ADD % REC_OHNE})))
          (:CastFailed
            {ADD % REC_OHNE}))))
    (:CastFailed)))"""

bt_dsl.ensure_fn(b, "HmTraegtKopf", [("G", "string"), ("Satz", "string", "out")])
BT.compile_blueprint(b, True)
print(bt_dsl.write_fn(b, "HmTraegtKopf", [("G", "string"), ("Satz", "string", "out")], TRAEGT, muss=("NameVonId", "nogear", "JoinStringArray"))[:200])
print(bt_dsl.write_fn(b, "HmEcht", [], ECHT, muss=("KopfLesen", "GetKSkillS", "GetKGetragen", "HmTraegtKopf", "skills_line", "noskills"))[:200])
v1, a1 = zaehle(), aufrufe()
print("ED56-B1 Knoten nachher", v1)
print("ED56-B1 Aufrufe je Graph vorher", a0)
print("ED56-B1 Aufrufe je Graph nachher", a1)
open("H:/ASH/Saved/qa/hm/ed56_chars_neu.txt", "w", encoding="utf-8").write("\n".join("#### %s\n%s" % (k, BT.read_graph_dsl(g)) for k, g in bt_dsl.graphs(b).items() if k in ("HmEcht", "HmTraegtKopf")))
print("ED56-B1 fertig, nicht gespeichert")
