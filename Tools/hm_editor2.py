# Aufgabe 8 (a, b, d): Aussehen-Fenster am Editor-Platz der Karte. Von hm_menue.py per exec geladen (teilt dessen Globals, auch hm_chars.py).
# Abschnitte: ed_vars | ed_pick | ed_chars | ed_main | ed_alles
# Die Figur ist BP_AshEditorFigur (Kind von BP_LobbyPod, Skript hm_editor.py anlegen), wird erst beim Öffnen auf Marke_Editor_Platz erzeugt (nicht auf der Karte,
# weil das Lager jeden BP_LobbyPod als Spielerplatz zählt). Kameras und Marke werden über die Objektnamen der Karte gefunden.
P_PK = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
VPK2 = "Variables|WBP_AshCharacterPick|Get"
VD2 = "Variables|Default|"
EDF_C = "/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur.BP_AshEditorFigur_C"
ACC2 = "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"
OPT2 = "(Class|BPIGameInstance|BPIGameInstanceGetLocalSaveObject(Message) (Game|GetGameInstance))"
# Gefunden werden Kameras und Marke über die Anzeigenamen (Label) auf L_AshLobby; die alten Objektnamen gelten als Rückfall (im gepackten Spiel gibt es keine Label, dort ist der Anzeigename der Objektname)
LABEL_PLATZ, LABEL_KAM_GANZ, LABEL_KAM_GESICHT = "Marke_Editor_Platz", "Kamera_Editor_Ganz", "Kamera_Editor_Gesicht"
NAME_PLATZ, NAME_KAM_GANZ, NAME_KAM_GESICHT = "StaticMeshActor_15", "CameraActor_0", "CameraActor_2"
HEISST = lambda x, lab, alt: f'(or (Utilities|String|EqualExactly(String) (Utilities|GetDisplayName {x}) "{lab}") (Utilities|String|EqualExactly(String) (Utilities|GetObjectName {x}) "{alt}"))'  # noqa: E731
OK2 = lambda x: f'(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {x}) "None")'  # noqa: E731
PC0 = "(Game|GetPlayerController 0)"
STK = lambda expr: f'(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "{ST_ID}" :Key {expr})'  # noqa: E731
AC_C2 = "/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur_C"
POD2 = "(Variables|Default|GetPod)"
ACV = "(Variables|Default|GetFigur)"
SLOT_AUS = "(Utilities|String|Append \"CHAR_\" (Utilities|String|Append {id} (select (Development|IsPackagedforDistribution) \"\" \"_Host\")))"

ED_OEFFNEN = f"""(fn HmOeffnen (Modus Erst)
  ; vom Öffner vor dem Einblenden gerufen: 0 = Appearance des gewählten Charakters, 1 = New Character; Erst = erster Start (danach weiter zum gemerkten Ziel)
  ({VD2}SetModus Modus)
  ({VD2}SetErsterStart Erst))"""

ED_POD = f"""(fn FensterPod ()
  ; Editor-Platz der Karte: Kameras und Marke über Anzeigenamen (Rückfall Objektnamen), eigene Figur BP_AshEditorFigur auf der Marke (Blick zur Kamera), Aussehen und Standard-Kleidung wie CLIENTLoadPod im Lager
  (bind kams (Actor|GetAllActorsOfClass "/Script/Engine.CameraActor"))
  (for k kams
    (if {HEISST("k", LABEL_KAM_GANZ, NAME_KAM_GANZ)}
      ({VD2}SetKameraGanz k))
    (if {HEISST("k", LABEL_KAM_GESICHT, NAME_KAM_GESICHT)}
      ({VD2}SetKameraGesicht k)))
  (bind marken (Actor|GetAllActorsOfClass "/Script/Engine.StaticMeshActor"))
  (for m marken
    (if {HEISST("m", LABEL_PLATZ, NAME_PLATZ)}
      ({VD2}SetPlatz m)))
  (if (not {OK2(f"({VD2}GetPlatz)")})
    (Development|PrintString "Aussehen: Akteur {LABEL_PLATZ} nicht auf der Karte gefunden, Editor-Platz faellt aus"))
  (if (not {OK2(f"({VD2}GetKameraGanz)")})
    (Development|PrintString "Aussehen: Akteur {LABEL_KAM_GANZ} nicht auf der Karte gefunden, Editor-Platz faellt aus"))
  (if (not {OK2(f"({VD2}GetKameraGesicht)")})
    (Development|PrintString "Aussehen: Akteur {LABEL_KAM_GESICHT} nicht auf der Karte gefunden, Gesichts-Kamera faellt aus"))
  (if (and {OK2(f"({VD2}GetPlatz)")} {OK2(f"({VD2}GetKameraGanz)")})
    (bind ort (Transformation|GetActorLocation ({VD2}GetPlatz)))
    (bind blick (Math|Rotator|FindLookatRotation ort (Transformation|GetActorLocation ({VD2}GetKameraGanz))))
    (bind sp (Game|SpawnActorfromClass :Class "{EDF_C}" :SpawnTransform (Math|Transform|MakeTransform (+ ort (Math|Vector|MakeVector 0.0 0.0 (- 0.0 3.0))) (Math|Rotator|MakeRotator 0.0 0.0 (+ (.yaw blick) 180.0)) (Math|Vector|MakeVector 1.0 1.0 1.0))))
    (bind pod (Utilities|Casting|CastToBP_LobbyPod :Object sp))
    ({VD2}SetPod pod)
    (Class|BPLobbyPod|OccupiePod pod true)
    (bind lok {OPT2})
    (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance)))
    (bind cur (select (and (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi) (not (== ({VD2}GetModus) 1))) (Utilities|String|ToString(Text) (Class|SAVOptions|GetAshCurrentCharacter :self lok)) ""))
    (bind platz {SLOT_AUS.format(id="cur")})
    ; Spielerdaten erst nach der Aussehen-Datei: ApplyArmor sucht das Kleidungs-Mesh nach dem Geschlecht des Pods (GenderType), und das setzt erst ApplyCustomization (sonst nur Standard-Unterwäsche)
    ; Cast nur bei vorhandener Datei: ein fehlgeschlagener Cast hat keinen Ausgang, FensterPod bräche sonst ab (kein Menü-Ausblenden, kein HmNeuStart)
    (bind slot (SavingSystem|GetCustomizationSaveSlotName))
    (if (SaveGame|DoesSaveGameExist slot)
      (bind cs (Utilities|Casting|CastToSAV_Customization :Object (SaveGame|LoadGameFromSlot slot)))
      (Class|BPLobbyPod|ApplyCustomization pod (Class|SAVCustomization|GetCustomizationData :self cs))
      (else
        (bind cs2 (Utilities|Casting|CastToSAV_Customization :Object (SaveGame|CreateSaveGameObject "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")))
        (Class|BPLobbyPod|ApplyCustomization pod (Class|SAVCustomization|GetCustomizationData :self cs2))))
    (if (and (not (Utilities|String|IsEmpty cur)) (SaveGame|DoesSaveGameExist platz))
      (bind cso (SaveGame|LoadGamefromSlot :SlotName platz :UserIndex 0))
      (bind cc (Utilities|Casting|CastToSAV_AshCharacter :Object cso))
      (Class|BPLobbyPod|LoadPlayerData pod (Class|SAVAshCharacter|GetPlayerData :self cc))
      (else
        (Class|BPLobbyPod|LoadPlayerData pod (Utilities|Struct|MakeSPlayerSave))))
    (if (== ({VD2}GetModus) 1)
      (CallFunction|HmNeuStart)))
  (CallFunction|HmMenue :An true))"""

ED_FIGUR = f"""(fn FensterFigur ()
  ; AC_AshFigur an der Editor-Figur (zur Laufzeit angehängt), mit den Bauteilen verbinden, dann den gespeicherten Figur-Code (SAV_Customization) anwenden
  (if {OK2(POD2)}
    (bind ac (Utilities|Casting|CastToAC_AshFigur :Object (Actor|GetComponentbyClass :self {POD2} :ComponentClass "{AC_C2}")))
    (if (not {OK2("ac")})
      (bind neu (Game|AddComponentbyClass :self {POD2} :Class "{AC_C2}"))
      (bind ac2 (Utilities|Casting|CastToAC_AshFigur :Object neu))
      ({VD2}SetFigur ac2)
      (else
        ({VD2}SetFigur ac)))
    (Class|ACAshFigur|FigurVerbinden :self {ACV} :Body (Utilities|Casting|CastToSkeletalMeshComponent :Object (Class|BPLobbyPod|GetRetargetBody :self {POD2})) :Face (Utilities|Casting|CastToSkeletalMeshComponent :Object (Class|BPLobbyPod|GetFaceComponent :self {POD2})) :Hair (Utilities|Casting|CastToGroomComponent :Object (Class|BPLobbyPod|GetHairComponent :self {POD2})) :Beard (Utilities|Casting|CastToGroomComponent :Object (Class|BPLobbyPod|GetBeardComponent :self {POD2})) :Brows (Utilities|Casting|CastToGroomComponent :Object (Class|BPLobbyPod|GetEyebrowsComponent :self {POD2})))
    (bind slot (SavingSystem|GetCustomizationSaveSlotName))
    (if (SaveGame|DoesSaveGameExist slot)
      (bind cs3 (Utilities|Casting|CastToSAV_Customization :Object (SaveGame|LoadGameFromSlot slot)))
      (bind code (Class|SAVCustomization|GetAshFigurCode :self cs3))
      (if (> (Utilities|Array|Length code) 0)
        (Class|ACAshFigur|FigurAnwenden :self {ACV} :Code code))))
  (return))"""

VIS2 = lambda v: f'(Utilities|Enum|LiteralenumESlateVisibility "{v}")'  # noqa: E731
ED_MENUE = f"""(fn HmMenue (An)
  ; Menü-Seite (nicht Lager): Hauptmenü und dunkle Szene des Lobby-Menüs weg, damit die 3D-Karte mit der Editor-Figur zu sehen ist; im Lager sind beide schon weg
  (bind lager (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C"))
  (if (and (== (Utilities|Array|Length lager) 0) {OK2(f"({VD2}GetLobby)")})
    (Widget|SetVisibility (Class|WLobbyMenu|GetAshMain :self ({VD2}GetLobby)) (select An {VIS2("Collapsed")} {VIS2("SelfHitTestInvisible")}))
    (Widget|SetVisibility (Class|WLobbyMenu|GetAshSzene :self ({VD2}GetLobby)) (select An {VIS2("Collapsed")} {VIS2("SelfHitTestInvisible")}))))"""

ED_NEUSTART = f"""(fn HmNeuStart ()
  ; New Character: bis Done ist kein Charakter gewählt, damit das Speichern beim Bearbeiten (AussehenSichern) keine fremde Datei beschreibt
  ({VD2}SetAlterCharakter (Utilities|String|ToString(Text) (Class|SAVOptions|GetAshCurrentCharacter :self {OPT2})))
  (Class|SAVOptions|SetAshCurrentCharacter :self {OPT2} :AshCurrentCharacter (Utilities|Text|ToText(String) ""))
  (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance)))"""

ED_NEUENDE = f"""(fn HmNeuEnde ()
  ; Back bei New Character: gewählten Charakter zurück, sein Aussehen aus seiner Datei zurück in die Arbeitsdatei
  (if (== ({VD2}GetModus) 1)
    (Class|SAVOptions|SetAshCurrentCharacter :self {OPT2} :AshCurrentCharacter (Utilities|Text|ToText(String) ({VD2}GetAlterCharakter)))
    (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
    (bind ac (Actor|GetComponentbyClass :self {PC0} :ComponentClass "{ACC2}"))
    (if {OK2("ac")}
      (Class|ACAshCharakterClient|AussehenHolen :self ac))))"""

ED_NAME_AENDERN = f"""(fn HmNameAendern (Neu)
  ; Done bei Appearance: Name in AshCharacters (Optionen) und in die Charakter-Datei des gewählten Charakters
  (bind cur (Utilities|String|ToString(Text) (Class|SAVOptions|GetAshCurrentCharacter :self {OPT2})))
  (if (not (Utilities|String|IsEmpty cur))
    (Utilities|Map|Add (Class|SAVOptions|GetAshCharacters :self {OPT2}) (Utilities|Text|ToText(String) cur) (Utilities|Text|ToText(String) Neu))
    (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
    (bind platz {SLOT_AUS.format(id="cur")})
    (bind so (SaveGame|LoadGamefromSlot :SlotName platz :UserIndex 0))
    (Utilities|Casting|CastToSAV_AshCharacter :Object so
      (:then
        (Class|SAVAshCharacter|SetCharacterName :self _assav_ash_character :CharacterName (Utilities|Text|ToText(String) Neu))
        (SaveGame|SaveGametoSlot :SaveGameObject _assav_ash_character :SlotName platz :UserIndex 0))
      (:CastFailed))))"""

ED_SICHERN = f"""(fn HmSichern ()
  ; Done: Name aus dem Namensfeld (leer: Survivor); New Character legt die Datei an, wählt sie und schreibt das Aussehen hinein; Appearance ändert den Namen
  (bind nm (Utilities|String|ToString(Text) (Widget|GetText(TextBox) ({VPK2}NameFeld))))
  (bind nm2 (select (Utilities|String|IsEmpty nm) "Survivor" nm))
  (bind ac (Actor|GetComponentbyClass :self {PC0} :ComponentClass "{ACC2}"))
  (if {OK2("ac")}
    (if (== ({VD2}GetModus) 1)
      (bind id (Class|ACAshCharakterClient|CharakterNeu :self ac :Name (Utilities|Text|ToText(String) nm2)))
      (Class|SAVOptions|SetAshCurrentCharacter :self {OPT2} :AshCurrentCharacter (Utilities|Text|ToText(String) id))
      (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
      (Class|ACAshCharakterClient|AussehenSichern :self ac)
      (else
        (CallFunction|HmNameAendern :Neu nm2)
        (Class|ACAshCharakterClient|AussehenSichern :self ac)))
    (else
      (Development|PrintString "Aussehen: kein AC_AshCharakterClient am Controller, Charakter-Datei nicht geschrieben"))))"""

ED_FERTIG = f"""(fn FensterFertig ()
  ; Done: speichern, schließen, beim ersten Start weiter zum gemerkten Ziel (Hauptmenü ruft Bestaetigen noch einmal)
  (CallFunction|HmSichern)
  (CallFunction|FensterSchliessen)
  (if ({VD2}GetErsterStart)
    (Class|WBPAshMainMenu|HmErsterStartWeiter :self (Class|WLobbyMenu|GetAshMain :self ({VD2}GetLobby)))))"""

ED_VERWERFEN = f"""(fn FensterVerwerfen ()
  ; Back (ggf. nach Rückfrage): Stand beim Öffnen zurück auf die Figur, bei New Character den gewählten Charakter zurück, dann schließen
  ({VD2}SetCode ({VD2}GetCodeAlt))
  (CallFunction|FensterAnwenden)
  (CallFunction|HmNeuEnde)
  (CallFunction|FensterSchliessen))"""

ED_GESICHT = f"""(fn FensterGesicht (An)
  ; Fahrt zu Kamera_Editor_Gesicht (An) oder Kamera_Editor_Ganz der Karte (Fahrt 0,6 s); Werte (420 cm FOV 50, 150 cm FOV 30) sind an den Kameras eingestellt
  ({VD2}SetGesichtAn An)
  (Widget|SetText(Text) ({VPK2}KnopfGesichtText) (select An {STK('"fig.full"')} {STK('"fig.face"')}))
  (if (not {OK2(f"({VD2}GetAlteSicht)")})
    ({VD2}SetAlteSicht (Pawn|GetViewTarget :self {PC0})))
  (if An
    (if {OK2(f"({VD2}GetKameraGesicht)")}
      (Game|Player|SetViewTargetwithBlend :self {PC0} :NewViewTarget ({VD2}GetKameraGesicht) :BlendTime 0.6 :BlendFunc "VTBlend_Cubic" :BlendExp 2.0 :bLockOutgoing false))
    (else
      (if {OK2(f"({VD2}GetKameraGanz)")}
        (Game|Player|SetViewTargetwithBlend :self {PC0} :NewViewTarget ({VD2}GetKameraGanz) :BlendTime 0.6 :BlendFunc "VTBlend_Cubic" :BlendExp 2.0 :bLockOutgoing false)))))"""

ED_SCHLIESSEN = f"""(fn FensterSchliessen ()
  ; Sicht zurück auf die Kamera von vorher, Editor-Figur weg (die Kameras der Karte bleiben), Band wieder zeigen, Fenster zu
  (if {OK2(f"({VD2}GetAlteSicht)")}
    (Game|Player|SetViewTargetwithBlend :self {PC0} :NewViewTarget ({VD2}GetAlteSicht) :BlendTime 0.6 :BlendFunc "VTBlend_Cubic" :BlendExp 2.0 :bLockOutgoing false))
  (if {OK2(f"({VD2}GetPod)")}
    (Actor|DestroyActor ({VD2}GetPod)))
  (CallFunction|FensterLager :An true)
  (CallFunction|HmMenue :An false)
  (Widget|RemoveFromParent self))"""

# Namensfeld: ohne Namen des gewählten Charakters (und bei New Character) Steam-Name, einmal beim Öffnen
ED_NAME_SETZEN = f"""(fn HmNameSetzen ()
  ; einmal beim Öffnen: Namensfeld mit dem Namen des gewählten Charakters füllen (New Character und ohne Charakter: Steam-Name), dann Länge auf {NAME_MAX} halten
  (if (not (Variables|Default|GetNameGesetzt))
    (Variables|Default|SetNameGesetzt true)
    (bind q (CallFunction|HmNameQuelle))
    (bind nm (select (== ({VD2}GetModus) 1) "" q))
    (Widget|SetText(TextBox) ({VPK}NameFeld) (Utilities|Text|ToText(String) (select (Utilities|String|IsEmpty nm) (Class|BFLOnlineSystem|GetPlayerName :Controller {PC0}) nm)))
    (Utilities|Time|SetTimerbyFunctionName self "HmNameKappen" 0.1 true)))"""

# Lager ein-/ausblenden: Bänder und Pod-Schilder; Invite-Kästchen nur an freien Plätzen (Sichtbarkeit folgt der Belegung, egal von wo das Lager wieder eingeblendet wird)
ED_LAGER = f"""(fn FensterLager (An)
  ; Lager-Band, „ESC Back“ (W_LobbyMenu.BackWidget) und die Pod-Schilder (Invite Widget, Player Info) während des Creators ausblenden; Invite nur an freien, Player Info nur an belegten Plätzen
  (bind lager (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C"))
  (for l lager
    (Widget|SetVisibility l (select An {VIS2("SelfHitTestInvisible")} {VIS2("Collapsed")})))
  (if {OK2(f"({VD2}GetLobby)")}
    (Widget|SetVisibility (Class|WLobbyMenu|GetBackWidget :self ({VD2}GetLobby)) (select An {VIS2("SelfHitTestInvisible")} {VIS2("Collapsed")})))
  (bind pods (Actor|GetAllActorsOfClass "/Game/Ash/Core/BP_LobbyPod.BP_LobbyPod_C"))
  (for p pods
    (Rendering|SetVisibility (Class|BPLobbyPod|GetInviteWidget :self p) (and An (not (Class|BPLobbyPod|GetIsOccupied :self p))) false)
    (Rendering|SetVisibility (Class|BPLobbyPod|GetPlayerInfo :self p) (and An (Class|BPLobbyPod|GetIsOccupied :self p)) false)))"""

# Anzeige der Zeilen (FensterAnzeigen): Nur wenn die Figur den Ash-Satz wirklich trägt (Gesichts-Bauteil mit Augen-Slot eyeLeft_shader_shader, also MetaHuman),
# steht der Name aus dem Code. Sonst (z. B. Paket-Figur Male, deren Augen FigurAnwenden nicht erreicht) zeigt die Zeile "—" statt eines Index-0-Namens
# (12.11. "Eyes Brown" bei blauen Augen). Nichts wird gespeichert.
_FELDER_AN = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Taetowierung2", "Taetowierung3",
              "Tattoofarbe", "Tattoofarbe2", "Tattoofarbe3", "Sommersprossen", "Alter", "Schmutz"]
_ART_AN = {"Bartfarbe": "Haarfarbe", "Taetowierung2": "Taetowierung", "Taetowierung3": "Taetowierung", "Tattoofarbe2": "Tattoofarbe", "Tattoofarbe3": "Tattoofarbe"}
_FARB_AN = ("Hautton", "Haarfarbe", "Augenfarbe", "Tattoofarbe")
_VP_AN = "Variables|WBP_AshCharacterPick|Get"


def _zeile_an(i):
    f = _FELDER_AN[i]
    art = _ART_AN.get(f, f)
    fn = "FarbZeileVon" if art in _FARB_AN else "TeilZeileVon"
    return f'(Class|ACAshFigur|{fn} :self {ACV} :Art "{art}" :Index (Class|ACAshFigur|CodeFeld :self {ACV} :I {i}))'


_ZEILEN_AN = " ".join(f'(Widget|SetText(Text) ({_VP_AN}FVal{i}) {STK("(Utilities|String|Append " + chr(34) + "figv." + chr(34) + " (Utilities|String|ToLower (Utilities|String|ToString(Name) " + _zeile_an(i) + ")))")})' for i in range(18))
_STRICH_AN = " ".join(f'(Widget|SetText(Text) ({_VP_AN}FVal{i}) (Utilities|Text|ToText(String) "—"))' for i in range(18))
_FACE_AN = f"(Class|ACAshFigur|GetFace :self {ACV})"
ED_ANZEIGE = f"""(fn FensterAnzeigen ()
  ; Namen je Zeile aus ST_AshUI (figv.<zeilenname klein>), nur wenn die Figur den Ash-Satz trägt; sonst "—"
  (if {OK2(ACV)}
    (if {OK2(_FACE_AN)}
      (if (>= (Rendering|Material|GetMaterialIndex {_FACE_AN} "eyeLeft_shader_shader") 0)
        {_ZEILEN_AN}
        (else
          {_STRICH_AN}))
      (else
        {_STRICH_AN}))))"""

if ABSCHNITT_HM == "ed_anzeige":   # nur FensterAnzeigen neu schreiben
    b = unreal.load_asset(P_PK)
    bt_dsl.write_fn(b, "FensterAnzeigen", [], ED_ANZEIGE, muss=("GetMaterialIndex", "GetFace", "ToText"))
    meine.append(P_PK)
    print(TAG, "Pick", kompilieren(P_PK))
    speichern()

if ABSCHNITT_HM == "ed_dump":
    open("H:/ASH/Saved/qa/hm/_pod_dump.txt", "w", encoding="utf-8").write(ED_POD)
    b = unreal.load_asset(P_PK)
    g = bt_dsl.graphs(b).get("ProbeX")
    if g is not None:
        BT.remove_function_graph(b, "ProbeX") if hasattr(BT, "remove_function_graph") else print(TAG, "ProbeX bleibt")

if ABSCHNITT_HM == "ed_figur":   # nur FensterFigur und FensterPod (FensterStandardCode 12.11. entfernt) (Nacht 12.11., Aussehen-Fenster: Spielerdaten des Charakters, Standard-Code)
    b = unreal.load_asset(P_PK)
    bt_dsl.write_fn(b, "FensterFigur", [], ED_FIGUR, muss=("FigurVerbinden", "GetAshFigurCode", "FigurAnwenden"))
    bt_dsl.write_fn(b, "FensterPod", [], ED_POD, muss=("SpawnActor", "ApplyCustomization", "LoadPlayerData", "OccupiePod", "MakeTransform", "GetPlayerData", "GetAshCharakterDateiAn"))
    if "FensterStandardCode" in bt_dsl.graphs(b):
        BT.remove_function_graph(b, "FensterStandardCode")
    meine.append(P_PK)
    print(TAG, "Pick", kompilieren(P_PK))
    speichern()

if ABSCHNITT_HM == "ed_lager":   # nur FensterLager und FensterPod neu schreiben (Punkt 2 und 3 der Nacht 11.11.)
    b = unreal.load_asset(P_PK)
    bt_dsl.write_fn(b, "FensterLager", [("An", "bool")], ED_LAGER, muss=("GetIsOccupied", "InviteWidget", "BackWidget"))
    bt_dsl.write_fn(b, "FensterPod", [], ED_POD, muss=("GetAllActorsOfClass", "SetPod", "GetDisplayName", "PrintString", "SpawnActor", "ApplyCustomization", "LoadPlayerData", "OccupiePod", "MakeTransform"))
    meine.append(P_PK)
    print(TAG, "Pick", kompilieren(P_PK))
    speichern()

if ABSCHNITT_HM in ("ed_vars", "ed_alles"):
    b = unreal.load_asset(P_PK)
    bt_dsl.ensure_vars(b, [("Modus", "int", {}), ("ErsterStart", "bool", {}), ("AlterCharakter", "string", {}), ("Platz", unreal.Actor.static_class(), {}),
                           ("KameraGanz", unreal.Actor.static_class(), {}), ("KameraGesicht", unreal.Actor.static_class(), {})])
    meine.append(P_PK)
    print(TAG, "Variablen", kompilieren(P_PK))
    bm = unreal.load_asset(P_MAIN)   # Platzhalter, damit sich Pick und Hauptmenü gegenseitig aufrufen können
    bt_dsl.ensure_fn(bm, "HmErsterStartWeiter", [])
    bt_dsl.ensure_fn(bm, "HmCharakterNoetig", [("Noetig", "bool", "out")])
    bt_dsl.ensure_fn(bm, "HmErsterStartAuf", [])
    meine.append(P_MAIN)
    print(TAG, "Main-Platzhalter", kompilieren(P_MAIN))

if ABSCHNITT_HM in ("ed_pick", "ed_alles"):
    b = unreal.load_asset(P_PK)
    bt_dsl.write_fn(b, "HmMenue", [("An", "bool")], ED_MENUE, muss=("GetAshMain", "GetAshSzene"))
    bt_dsl.write_fn(b, "HmOeffnen", [("Modus", "int"), ("Erst", "bool")], ED_OEFFNEN, muss=("SetModus", "SetErsterStart"))
    for name, code, muss in (("HmNeuStart", ED_NEUSTART, ("RequestLocalSave",)), ("HmNeuEnde", ED_NEUENDE, ("AussehenHolen",)),
                             ("HmNameAendern", ED_NAME_AENDERN, ("SetCharacterName",)), ("HmSichern", ED_SICHERN, ("CharakterNeu", "HmNameAendern"))):
        if name == "HmNameAendern":
            bt_dsl.write_fn(b, name, [("Neu", "string")], code, muss=muss)
        else:
            bt_dsl.write_fn(b, name, [], code, muss=muss)
    bt_dsl.write_fn(b, "FensterFigur", [], ED_FIGUR, muss=("FigurVerbinden", "GetAshFigurCode", "FigurAnwenden"))
    bt_dsl.write_fn(b, "FensterPod", [], ED_POD, muss=("SpawnActor", "ApplyCustomization", "LoadPlayerData", "OccupiePod", "MakeTransform", "GetPlayerData"))
    for name, code, muss in (("FensterGesicht", ED_GESICHT, ("SetViewTargetWithBlend", "GetKameraGesicht")), ("FensterSchliessen", ED_SCHLIESSEN, ("DestroyActor", "FensterLager")),
                             ("FensterVerwerfen", ED_VERWERFEN, ("HmNeuEnde",)), ("FensterFertig", ED_FERTIG, ("HmSichern", "HmErsterStartWeiter"))):
        if name == "FensterGesicht":
            bt_dsl.write_fn(b, name, [("An", "bool")], code, muss=muss)
        else:
            bt_dsl.write_fn(b, name, [], code, muss=muss)
    bt_dsl.write_fn(b, "HmNameSetzen", [], ED_NAME_SETZEN, muss=("GetModus", "GetPlayerName"))
    meine.append(P_PK)
    print(TAG, "Pick", kompilieren(P_PK))

if ABSCHNITT_HM in ("ed_chars", "ed_alles"):   # Characters: Appearance und New Character öffnen das Aussehen-Fenster als Unterseite (Seite hält sich zurück, Tick holt sie zurück)
    bp = P_CH
    b = unreal.load_asset(bp)
    def ed_auf(fname, modus, davor=""):
        return f"""(fn {fname} ()
{davor}  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Lobby/WBP_AshCharacterPick.WBP_AshCharacterPick_C" (Widget|GetOwningPlayer)))
  (Class|WBPAshCharacterPick|HmOeffnen :self w :Modus {modus} :Erst false)
  (Variables|Default|SetUnter w)
  (Variables|Default|SetUeberdeckt true)
  (Widget|SetRenderOpacity self 0.0)
  (Widget|Transform|SetRenderTranslation self (Math|Vector2D|MakeVector2D 6000.0 0.0))
  (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""
    neu_davor = ""
    # Appearance: der gewählte Eintrag wird der aktuelle Charakter, sein Aussehen kommt in die Arbeitsdatei (wie bei Choose), dann öffnet das Fenster
    aus_davor = f"""  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (Class|SAVOptions|SetAshCurrentCharacter :self {_OPT_LOK} :AshCurrentCharacter {AUS(FELD("rec", 0))})
    (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
    (bind ac (Actor|GetComponentbyClass :self (Game|GetPlayerController 0) :ComponentClass "{ACC_CH}"))
    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ac) "None")
      (Class|ACAshCharakterClient|AussehenHolen :self ac)))
"""
    bt_dsl.write_fn(b, "HmNeu", [], ed_auf("HmNeu", 1, neu_davor), muss=("HmOeffnen", "SetUnter", "RenderTranslation"))
    bt_dsl.write_fn(b, "HmAussehen", [], ed_auf("HmAussehen", 0, aus_davor), muss=("HmOeffnen", "AussehenHolen"))
    detail = CH_DETAIL
    frei = lambda btn: f'(Widget|SetVisibility ({VCH}{btn}) "Visible")' + chr(10) + f'      (Widget|SetIsEnabled ({VCH}{btn}) true)' + chr(10) + f'      (Widget|SetRenderOpacity ({VCH}{btn}) 1.0)'  # noqa: E731
    for btn in ("KnopfNeu", "KnopfAussehen"):
        assert _DIMM(btn) in detail
        detail = detail.replace(_DIMM(btn), frei(btn))
    bt_dsl.write_fn(b, "HmDetail", [], detail, muss=("KnopfAussehen", "KnopfNeu"))
    bt_dsl.write_fn(b, "HmNeuLaden", [], """(fn HmNeuLaden ()
  ; nach einer Unterseite (auch dem Aussehen-Fenster): wieder sichtbar, Daten neu holen, Liste neu bauen
  (Widget|Transform|SetRenderTranslation self (Math|Vector2D|MakeVector2D 0.0 0.0))
  (Widget|SetRenderOpacity self 1.0)
  (CallFunction|HmDaten)
  (CallFunction|HmFuellen)
  (Variables|Default|SetAuswahl 0)
  (CallFunction|HmZeigen))""", muss=("HmZeigen", "RenderTranslation"))
    meine.append(bp)
    print(TAG, "Characters", kompilieren(bp))

M_ED_NOETIG = f"""(fn HmCharakterNoetig ()
  ; erster Start: Schalter AshCharakterDateiAn an und noch kein Charakter gewählt
  (bind lok {OPT2})
  (bind cur (Utilities|String|ToString(Text) (Class|SAVOptions|GetAshCurrentCharacter :self lok)))
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance)))
  (return (and (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi) (Utilities|String|IsEmpty cur))))"""
M_ED_ERSTAUF = f"""(fn HmErsterStartAuf ()
  ; erster Start: zuerst das Aussehen-Fenster (New Character), danach ruft es HmErsterStartWeiter
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/Lobby/WBP_AshCharacterPick.WBP_AshCharacterPick_C" (Widget|GetOwningPlayer)))
  (Class|WBPAshCharacterPick|HmOeffnen :self w :Modus 1 :Erst true)
  (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""
M_ED_WEITER = """(fn HmErsterStartWeiter ()
  ; nach Done im ersten Start: dasselbe Ziel noch einmal (jetzt gibt es einen Charakter)
  (CallFunction|Bestaetigen))"""
M_ED_BEST = """(fn Bestaetigen ()
  (CallFunction|AshTonBestK)
  (bind noetig (CallFunction|HmCharakterNoetig))
  (if (and noetig (< (Variables|Default|GetAuswahl) 3))
    (CallFunction|HmErsterStartAuf)
    (return)
    (else
      (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Default|GetAuswahl)
        (:0
          (if (Variables|Default|GetOffline)
            (CallFunction|WorldsAuf)
            (else
              (CallFunction|Weiterspielen))))
        (:1
          (CallFunction|WorldsAuf))
        (:2
          (CallFunction|KoopAuf))
        (:3
          (CallFunction|CharactersAuf))
        (:4
          (CallFunction|EinstellungenAuf))
        (:5
          (CallFunction|RueckAuf))))))"""

if ABSCHNITT_HM in ("ed_main", "ed_alles"):   # Hauptmenü: erster Start führt zuerst ins Aussehen-Fenster
    b = unreal.load_asset(P_MAIN)
    bt_dsl.write_fn(b, "HmCharakterNoetig", [("Noetig", "bool", "out")], M_ED_NOETIG, muss=("GetAshCharakterDateiAn",))
    bt_dsl.write_fn(b, "HmErsterStartAuf", [], M_ED_ERSTAUF, muss=("HmOeffnen",))
    bt_dsl.write_fn(b, "HmErsterStartWeiter", [], M_ED_WEITER, muss=("Bestaetigen",))
    bt_dsl.write_fn(b, "Bestaetigen", [], M_ED_BEST, muss=("HmCharakterNoetig", "HmErsterStartAuf", "CharactersAuf"))
    meine.append(P_MAIN)
    print(TAG, "Main", kompilieren(P_MAIN))

if ABSCHNITT_HM in ("ed_vars", "ed_pick", "ed_chars", "ed_main", "ed_alles"):
    speichern()
