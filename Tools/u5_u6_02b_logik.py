# U5 u6.2b (trocken vorbereitet 10.11. 00:15, nicht gelaufen): Graph-Logik von AC_AshFigur aus add_figur.mjs (Aufgabe 3 „logik“), portiert auf
# bt_dsl.write_fn und POSITIONAL geschriebene Pins (Pin-Reihenfolge der Engine-Funktionen; benannte :Pins verwirft der Schreiber).
# Neu gegenüber 26.10.: Wahl ist die Zahlenliste AshFigurCode (Index je Feld in die Liste der Art, Spalte reihenfolge; 0 = Standard) statt
# Zeilennamen → ZeileVon(Art, Index) liefert den Zeilennamen, der Rest läuft wie alt über FindeTeilIndex/FindeFarbeIndex/FindeBindungIndex.
# Bauteile kommen von außen: Verbinden(Body, Face, Hair, Beard, Brows, Lashes) wird in Update Customization vor Anwenden gerufen (UMPS-Komponenten
# heißen generisch, darum kein Suchen nach Namen wie im alten Init). Ohne ESRPG, ohne Schnurrbart (26.10. aus). Jede Funktion einzeln:
# schreiben → zurücklesen → kompilieren → Kompilierfehler zählen (bt_dsl.write_fn bricht ab). Reihenfolge: Aufgerufene zuerst.
# DSL-Lehren (Proben 10.11.): `bind` ist einmalig (kein Neu-Binden im Schleifenlauf) → Zähler über Mitgliedsvariablen Zaehler/ErsteZeile;
# negative Zahl nur als (- 0 1); unbekanntes Symbol oder Regelbruch verwirft den GANZEN Rumpf ohne Fehler → immer zurücklesen (write_fn).
# Namen Anwenden/Zufall/Verbinden tragen seit 10.11. 02:10 die Vorsilbe Figur (Kollision mit gleichnamigen Funktionen anderer Klassen, u6.2c).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_02b_logik.py" --project Ash --timeout 300
import unreal
import sys
sys.path.insert(0, "G:/Game/Tools")   # ue_remote führt das Skript im Editor aus; Tools liegt nicht im Pfad
import bt_dsl
import importlib
importlib.reload(bt_dsl)   # der Editor hält das Modul im Speicher; Änderungen sonst erst nach Editor-Neustart (10.11.)

TAG = "ASH-U6-02b"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
bp = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
bt_dsl.ensure_vars(bp, [("Zaehler", "int", {"category": "Ash|Figur|Intern"}), ("ErsteZeile", "name", {"category": "Ash|Figur|Intern"})])
I = "Variables|Ash|Figur|Intern|"
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for g in BT.list_graphs(bp):                          # Probe-Graphen der DSL-Proben vom 10.11. (PA–PK, Q*) entfernen, bevor gespeichert wird
    n = g.get_name()
    if (n.startswith("P") and len(n) == 2) or (n.startswith("Q") and len(n) <= 4 and n != "Zufall"):
        BT.remove_function_graph(bp, n) if "remove_function_graph" in dir(BT) else unreal.BlueprintEditorLibrary.remove_function_graph(bp, n)
        print(f"{TAG} Probe-Graph {n} entfernt")
SKC = unreal.SkeletalMeshComponent.static_class()
GRC = unreal.GroomComponent.static_class()
OBJ = unreal.Object.static_class()
V = lambda n: f"(Variables|Default|Get{n})"
L = lambda n: f"(Variables|Ash|Figur|Listen|Get{n})"
AT = lambda liste, i: f"(Utilities|Array|Get(acopy) {L(liste)} {i})"
OK = lambda x: f'(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {x}) "None")'
SKIN = '"Basecolor Global Multiply Post-Bake"'
FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Taetowierung2", "Taetowierung3",
          "Tattoofarbe", "Tattoofarbe2", "Tattoofarbe3", "Sommersprossen", "Alter", "Schmutz"]   # Reihenfolge laut u6-Entwurf (17 + Narbe = 18 Felder)
ART = {"Kopf": "Kopf", "Hautton": "Hautton", "Haar": "Haar", "Haarfarbe": "Haarfarbe", "Bart": "Bart", "Bartfarbe": "Haarfarbe", "Brauen": "Brauen",
       "Augenfarbe": "Augenfarbe", "Narbe": "Narbe", "Taetowierung": "Taetowierung", "Taetowierung2": "Taetowierung", "Taetowierung3": "Taetowierung",
       "Tattoofarbe": "Tattoofarbe", "Tattoofarbe2": "Tattoofarbe", "Tattoofarbe3": "Tattoofarbe", "Sommersprossen": "Sommersprossen", "Alter": "Alter", "Schmutz": "Schmutz"}
FARB_ARTEN = ("Hautton", "Haarfarbe", "Augenfarbe", "Tattoofarbe")


def ZEILE(feld):
    """Zeilenname für Feld `feld` aus dem Code: ZeileVon(Art, Code[feld]) – Teile- oder Farbenliste je Art."""
    i = FELDER.index(feld)
    fn = "FarbZeileVon" if ART[feld] in FARB_ARTEN else "TeilZeileVon"
    return f'(CallFunction|{fn} :Art "{ART[feld]}" :Index (CallFunction|CodeFeld :I {i}))'   # eigene Aufrufe nur mit benannten Pins (Pin 1 wäre self, 10.11.)


bt_dsl.write_fn(bp, "CodeFeld", [("I", "int"), ("Wert", "int", "out")], """(fn CodeFeld (I)
  ; Feld I des Codes; fehlt es (kürzere Liste aus altem Spielstand) -> 0 = Standard
  (if (< I (Utilities|Array|Length (Variables|Ash|Figur|GetAshFigurCode)))
    (return (Utilities|Array|Get(acopy) (Variables|Ash|Figur|GetAshFigurCode) I)))
  (return 0))""", muss=("Length",))

bt_dsl.write_fn(bp, "TeilZeileVon", [("Art", "name"), ("Index", "int"), ("Zeile", "name", "out")], f"""(fn TeilZeileVon (Art Index)
  ; Index-te Zeile der Art (Reihenfolge der CSV); nicht gefunden -> erste Zeile der Art, sonst "None". Zähler in Mitgliedsvariablen (bind ist einmalig)
  ({I}SetZaehler (- 0 1))
  ({I}SetErsteZeile "None")
  (for k (range (Utilities|Array|Length {L("TeileArt")}))
    (if (== {AT("TeileArt", "k")} Art)
      ({I}SetZaehler (+ ({I}GetZaehler) 1))
      (if (== ({I}GetErsteZeile) "None") ({I}SetErsteZeile {AT("TeileZeile", "k")}))
      (if (== ({I}GetZaehler) Index) (return {AT("TeileZeile", "k")}))))
  (return ({I}GetErsteZeile)))""", muss=("TeileArt", "TeileZeile", "SetZaehler"))

bt_dsl.write_fn(bp, "FarbZeileVon", [("Art", "name"), ("Index", "int"), ("Zeile", "name", "out")], f"""(fn FarbZeileVon (Art Index)
  ; Index-te Zeile der Art (Reihenfolge der CSV); nicht gefunden -> erste Zeile der Art, sonst "None". Zähler in Mitgliedsvariablen (bind ist einmalig)
  ({I}SetZaehler (- 0 1))
  ({I}SetErsteZeile "None")
  (for k (range (Utilities|Array|Length {L("FarbenArt")}))
    (if (== {AT("FarbenArt", "k")} Art)
      ({I}SetZaehler (+ ({I}GetZaehler) 1))
      (if (== ({I}GetErsteZeile) "None") ({I}SetErsteZeile {AT("FarbenZeile", "k")}))
      (if (== ({I}GetZaehler) Index) (return {AT("FarbenZeile", "k")}))))
  (return ({I}GetErsteZeile)))""", muss=("FarbenArt", "FarbenZeile", "SetZaehler"))

bt_dsl.write_fn(bp, "AnzahlVon", [("Art", "name"), ("Anzahl", "int", "out")], f"""(fn AnzahlVon (Art)
  ; Zeilen der Art in Teile- oder Farbenliste (für Zufall und die ‹ ›-Grenzen des Fensters)
  ({I}SetZaehler 0)
  (for k (range (Utilities|Array|Length {L("TeileArt")}))
    (if (== {AT("TeileArt", "k")} Art) ({I}SetZaehler (+ ({I}GetZaehler) 1))))
  (for k (range (Utilities|Array|Length {L("FarbenArt")}))
    (if (== {AT("FarbenArt", "k")} Art) ({I}SetZaehler (+ ({I}GetZaehler) 1))))
  (return ({I}GetZaehler)))""", muss=("TeileArt", "FarbenArt", "SetZaehler"))

bt_dsl.write_fn(bp, "FindeTeilIndex", [("Zeile", "name"), ("Index", "int", "out")], f"""(fn FindeTeilIndex (Zeile)
  (return (Utilities|Array|FindItem {L("TeileZeile")} Zeile)))""", muss=("FindItem",))
bt_dsl.write_fn(bp, "FindeFarbeIndex", [("Zeile", "name"), ("Index", "int", "out")], f"""(fn FindeFarbeIndex (Zeile)
  (return (Utilities|Array|FindItem {L("FarbenZeile")} Zeile)))""", muss=("FindItem",))
bt_dsl.write_fn(bp, "FindeBindungIndex", [("Kopf", "name"), ("Groom", "name"), ("Index", "int", "out")], f"""(fn FindeBindungIndex (Kopf Groom)
  ; Kopf x Groom -> Index in BindKopf/BindGroom (gleiche Länge), -1 = keine Bindung
  (for k (range (Utilities|Array|Length {L("BindKopf")}))
    (if (and (== {AT("BindKopf", "k")} Kopf) (== {AT("BindGroom", "k")} Groom))
      (return k)))
  (return (- 0 1)))""", muss=("BindKopf", "BindGroom"))

bt_dsl.write_fn(bp, "SetzeMaske", [("Comp", SKC), ("Param", "name"), ("Tex", OBJ)], """(fn SetzeMaske (Comp Param Tex)
  ; Textur-Parameter auf alle dynamischen Instanzen eines Meshes (SetScalarParameterValueOnMaterials legt sie vorher an)
  (for i (range (Rendering|Material|GetNumMaterials Comp))
    (bind mid (Utilities|Casting|CastToMaterialInstanceDynamic (Rendering|Material|GetMaterial Comp i)))
    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName mid) "None")
      (Rendering|Material|SetTextureParameterValue mid Param (Utilities|Casting|CastToTexture Tex)))))""", muss=("SetTextureParameterValue",))

bt_dsl.write_fn(bp, "FigurVerbinden", [("Body", SKC), ("Face", SKC), ("Hair", GRC), ("Beard", GRC), ("Brows", GRC), ("Lashes", GRC)], """(fn FigurVerbinden (Body Face Hair Beard Brows Lashes)
  ; Bauteile der Figur merken (UMPS legt sie in Update Customization an; Namen sind generisch)
  (Variables|Default|SetBody Body)
  (Variables|Default|SetFace Face)
  (Variables|Default|SetHair Hair)
  (Variables|Default|SetBeard Beard)
  (Variables|Default|SetBrows Brows)
  (Variables|Default|SetLashes Lashes))""", muss=("SetLashes",))


def GROOM(comp, feld, farbfeld):
    return f"""
  (bind z{comp} {ZEILE(feld)})
  (bind i{comp} (CallFunction|FindeTeilIndex :Zeile z{comp}))
  (if (and (>= i{comp} 0) {OK(V(comp))})
    (bind j{comp} (CallFunction|FindeBindungIndex :Kopf kopf :Groom z{comp}))
    (bind ga{comp} (select (>= j{comp} 0) {AT("BindGroomAsset", f"j{comp}")} {AT("TeileAsset", f"i{comp}")}))
    (if {OK(f"ga{comp}")}
      (Groom|SetGroomAsset {V(comp)} (Utilities|Casting|CastToGroomAsset ga{comp}))
      (if (>= j{comp} 0)
        (Groom|SetBindingAsset {V(comp)} (Utilities|Casting|CastToGroomBindingAsset {AT("BindAsset", f"j{comp}")})))
      (else
        (Groom|SetGroomAsset {V(comp)}))))
  (bind f{comp} (CallFunction|FindeFarbeIndex :Zeile {ZEILE(farbfeld)}))
  (if (and (>= f{comp} 0) {OK(V(comp))})
    {" ".join(f'(Rendering|Material|SetScalarParameterValueonMaterials {V(comp)} "{pre}Melanin" (+ (* {AT("FarbenP1", f"f{comp}")} grau) (* 0.12 alterA))) (Rendering|Material|SetScalarParameterValueonMaterials {V(comp)} "{pre}Redness" (* {AT("FarbenP2", f"f{comp}")} grau))' for pre in ("hair", "Ombre", "Highlights", "Region"))})"""


def AUFLAGE(feld, maske, staerke):
    return f"""
  (bind i{feld} (CallFunction|FindeTeilIndex :Zeile {ZEILE(feld)}))
  (bind t{feld} (select (>= i{feld} 0) {AT("TeileAsset", f"i{feld}")} {AT("TeileAsset", "0")}))
  (bind s{feld} (select (and (>= i{feld} 0) {OK(f"t{feld}")}) {AT("TeileStaerke", f"i{feld}")} 0.0))
  (Rendering|Material|SetScalarParameterValueonMaterials {V("Face")} "{staerke}" s{feld})
  (if (and (>= i{feld} 0) {OK(f"t{feld}")})
    (CallFunction|SetzeMaske :Comp {V("Face")} :Param "{maske}" :Tex t{feld}))"""


def TATTOO(feld, farbfeld, n):
    return f"""
  (bind ti{n} (CallFunction|FindeTeilIndex :Zeile {ZEILE(feld)}))
  (bind tq{n} (Math|Integer|Max(Integer) ti{n} 0))
  (bind tg{n} {AT("TeileAsset", f"tq{n}")})
  (bind tk{n} {AT("TeileMaterial", f"tq{n}")})
  (bind og{n} (and (>= ti{n} 0) {OK(f"tg{n}")}))
  (bind ok{n} (and (>= ti{n} 0) {OK(f"tk{n}")}))
  (Rendering|Material|SetScalarParameterValueonMaterials {V("Face")} "AshTattooStrength{n}" (select og{n} {AT("TeileStaerke", f"tq{n}")} 0.0))
  (if og{n} (CallFunction|SetzeMaske :Comp {V("Face")} :Param "AshTattoo{n}" :Tex tg{n}))
  (Rendering|Material|SetScalarParameterValueonMaterials {V("Body")} "AshTattooStrength{n}" (select ok{n} 1.0 0.0))
  (if ok{n} (CallFunction|SetzeMaske :Comp {V("Body")} :Param "AshTattoo{n}" :Tex tk{n}))
  (bind cf{n} (CallFunction|FindeFarbeIndex :Zeile {ZEILE(farbfeld)}))
  (bind ci{n} (select (>= cf{n} 0) cf{n} tinte))
  (if (>= ci{n} 0)
    (Rendering|Material|SetVectorParameterValueonMaterials {V("Face")} "AshTattooColor{n}" {AT("FarbenFarbe", f"ci{n}")})
    (Rendering|Material|SetVectorParameterValueonMaterials {V("Body")} "AshTattooColor{n}" {AT("FarbenFarbe", f"ci{n}")}))"""


ANWENDEN = f"""(fn FigurAnwenden (Code)
  ; Code (AshFigurCode) auf die verbundenen Bauteile anwenden; wiederholbar. Felder: {", ".join(FELDER)}
  (Variables|Ash|Figur|SetAshFigurCode Code)
  (if (and {OK(V("Face"))} {OK(V("Body"))})
    (bind kopf {ZEILE("Kopf")})
    (bind ik (CallFunction|FindeTeilIndex :Zeile kopf))
    (if (>= ik 0)
      (bind km {AT("TeileAsset", "ik")})
      (if {OK("km")}
        (Components|SkeletalMesh|SetSkeletalMeshAsset {V("Face")} (Utilities|Casting|CastToSkeletalMesh km))
        (bind kmat {AT("TeileMaterial", "ik")})
        (if {OK("kmat")}
          (Rendering|Material|SetMaterialByName {V("Face")} "head_LOD1_shader_shader" (Utilities|Casting|CastToMaterialInterface kmat)))
        (bind skin0 (Rendering|Material|GetMaterial {V("Face")} (Rendering|Material|GetMaterialIndex {V("Face")} "head_LOD1_shader_shader")))
        (Rendering|Material|SetMaterialByName {V("Face")} "head_LOD3_shader_shader" skin0)
        (Rendering|Material|SetMaterialByName {V("Face")} "head_LOD57_shader_shader" skin0)))
    (bind fh (CallFunction|FindeFarbeIndex :Zeile {ZEILE("Hautton")}))
    (if (>= fh 0)
      (bind tint (Utilities|Struct|MakeLinearColor {AT("FarbenP1", "fh")} (* {AT("FarbenP2", "fh")} 0.95) (* {AT("FarbenP2", "fh")} 0.85) 1.0))
      (Rendering|Material|SetVectorParameterValueonMaterials {V("Face")} {SKIN} tint)
      (Rendering|Material|SetVectorParameterValueonMaterials {V("Body")} {SKIN} tint))
    (bind alterI (CallFunction|FindeTeilIndex :Zeile {ZEILE("Alter")}))
    (bind alterS (select (>= alterI 0) {AT("TeileStaerke", "alterI")} 0.0))
    (bind alterA (* alterS (* alterS alterS)))
    (bind grau (- 1.0 alterA))
    {GROOM("Hair", "Haar", "Haarfarbe")}
    {GROOM("Beard", "Bart", "Bartfarbe")}
    {GROOM("Brows", "Brauen", "Haarfarbe")}
    (bind jl (CallFunction|FindeBindungIndex :Kopf kopf :Groom "Wimpern"))
    (if (and (>= jl 0) {OK(V("Lashes"))})
      (Groom|SetGroomAsset {V("Lashes")} (Utilities|Casting|CastToGroomAsset {AT("BindGroomAsset", "jl")}))
      (Groom|SetBindingAsset {V("Lashes")} (Utilities|Casting|CastToGroomBindingAsset {AT("BindAsset", "jl")})))
    (bind fa (CallFunction|FindeFarbeIndex :Zeile {ZEILE("Augenfarbe")}))
    (if (>= fa 0)
      (Rendering|Material|SetMaterialByName {V("Face")} "eyeLeft_shader_shader" "/Game/Ash/Characters/Player/Figur/MI_AshEye_L.MI_AshEye_L")
      (Rendering|Material|SetMaterialByName {V("Face")} "eyeRight_shader_shader" "/Game/Ash/Characters/Player/Figur/MI_AshEye_R.MI_AshEye_R")
      (Rendering|Material|SetScalarParameterValueonMaterials {V("Face")} "Iris Primary Color Hue" {AT("FarbenP1", "fa")})
      (Rendering|Material|SetScalarParameterValueonMaterials {V("Face")} "Iris Primary Color Value" {AT("FarbenP2", "fa")}))
    {AUFLAGE("Narbe", "AshScar", "AshScarStrength")}
    (bind tinte (CallFunction|FindeFarbeIndex :Zeile "Tattoo_Tinte"))
    {TATTOO("Taetowierung", "Tattoofarbe", "")}
    {TATTOO("Taetowierung2", "Tattoofarbe2", "2")}
    {TATTOO("Taetowierung3", "Tattoofarbe3", "3")}
    {AUFLAGE("Sommersprossen", "AshFreckles", "AshFrecklesStrength")}
    {AUFLAGE("Schmutz", "AshDirt", "AshDirtStrength")}
    (if (>= iSchmutz 0)
      (Rendering|Material|SetScalarParameterValueonMaterials {V("Body")} "AshDirtStrength" sSchmutz)
      (if {OK("tSchmutz")}
        (CallFunction|SetzeMaske :Comp {V("Body")} :Param "AshDirt" :Tex "/Game/Ash/Characters/Player/Figur/Masken/T_AshDirt_Body.T_AshDirt_Body")))
    (Rendering|Material|SetScalarParameterValueonMaterials {V("Face")} "AshAge" alterS)
    (Rendering|Material|SetScalarParameterValueonMaterials {V("Body")} "AshAge" alterS)
    (Rendering|Material|SetScalarParameterValueonMaterials {V("Face")} "Micro Skin Normal Strength" (+ 1.0 (* alterS 2.0)))))"""
for n in ("FigurAnwenden", "FigurZufall"):                      # Doppelgänger „_0“ aus dem Entfern-Versuch 10.11. (remove_function_graph ließ den Namen kurz belegt) zurückbenennen
    gs = bt_dsl.graphs(bp)
    if f"{n}_0" in gs and n not in gs:
        unreal.BlueprintEditorLibrary.rename_graph(gs[f"{n}_0"], n)
        print(f"{TAG} {n}_0 -> {n} umbenannt")
    elif f"{n}_0" in gs:
        BT.remove_function_graph(bp, f"{n}_0")
        print(f"{TAG} {n}_0 entfernt")
dsl = bt_dsl.write_fn(bp, "FigurAnwenden", [("Code", "int", "in", "ARRAY")], ANWENDEN,
                      muss=("SetSkeletalMeshAsset", "SetGroomAsset", "SetBindingAsset", "AshTattooColor3", "Micro Skin Normal Strength"))
print(f"{TAG} Anwenden: {len(dsl)} Zeichen DSL")

bt_dsl.write_fn(bp, "FigurZufall", [("Code", "int", "out", "ARRAY")], f"""(fn FigurZufall ()
  ; Zufallscode: je Feld Zufallsindex in der Liste der Art; Tattoos meist leer (27.10.: nur jedes vierte Mal)
  (bind code (Utilities|Array|MakeArray 0))
  (Utilities|Array|Clear code)
  {" ".join(f'(Utilities|Array|Add code (Math|Random|RandomIntegerInRange 0 (- (CallFunction|AnzahlVon :Art "{ART[f]}") 1)))' if not f.startswith("Taetowierung") else f'(Utilities|Array|Add code (select (== (Math|Random|RandomIntegerInRange 0 3) 0) (Math|Random|RandomIntegerInRange 0 (- (CallFunction|AnzahlVon :Art "{ART[f]}") 1)) 0))' for f in FELDER)}
  (return code))""", muss=("RandomIntegerInRange",)) if "AnzahlVon" in bt_dsl.graphs(bp) else print(f"{TAG} Zufall übersprungen: AnzahlVon fehlt (zuerst anlegen)")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
