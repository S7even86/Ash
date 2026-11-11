# Übergabe: Charakter-Erstellung vor Spielbeginn (Vorbereitung 25.10.2026)

## Worum es geht
S7even (25.10. nachmittags): „Ziel ist es, dass der Spieler sich seinen Char individuell vor Spielbeginn anpassen kann.“ Bau am Abend des 25.10. Diese Notiz sammelt, was schon da ist, was die Technik hergibt und welche Fragen vor dem Entwurf offen sind. Der Entwurf selbst kommt nach der Fragerunde nach `docs/superpowers/specs/`.

## Stand (was es schon gibt)
- **Spielfigur** = MetaHuman `MH_Ash_M` mit vollem Körper (seit 25.10., Kleidung-Chat). Gesicht `SKM_MH_Ash_M_FaceMesh`, Körper `SKM_MH_Ash_M_BodyMesh`, Haut über eigenes gebackenes Material `M_AshSkinBaked` / `MI_Body_Baked` (Hauttextur `T_AshBody_BC`, Kleidungs-Masken). Grooms im Ordner `MetaHumans/MH_Ash_M/Grooms` (Haar BrushCut, Bart Curly, Brauen, Wimpern).
- **Frau**: `BP_AshPlayerCharacter_F` und `MH_Ash_F.uasset` existieren, tragen aber laut Anleitung §30 („Figurwahl“) bis zur MetaHuman-Montage dieselbe Gestalt wie der Mann. Ein echter weiblicher Körper fehlt. `MetaHumans/Common/Female` liegt im Projekt.
- **Figurwahl im Hauptmenü** (Paket 13, Task 6): `WBP_AshCharacterPick` (Skript `Tools/add_menus.mjs` ab Zeile 318 und 581): Kasten 883 px, zwei Kacheln Mann/Frau aus `BP_AshGameInstance → PlayerCharacterClasses`, Silhouetten statt 3D-Vorschau (3D-Vorschau war als P1 vorgemerkt), Knöpfe Zurück · Ins Tal. Gleiche Wahl beim Welt-Eröffnen und beim Beitreten (Gast-Klasse über `TransferPlayerData`, Übernahme beim Host noch nicht gemessen). Prüfung `Tools/check_menus.py`.
- **ESRPG bringt ein Anpassungssystem mit** (Doku `docs/archiv/esrpg/esrpg-v4-doku.md`, Abschnitte „Anpassungs-Einstellungen“, „Anpassungszustand“, „Anpassung“): Listen `CustomizedHeadMeshes/PantsMeshes`, `CustomizedHairColors/SkinColors/PantsColors`, Indizes `HairTypeIndex/HairColorIndex/SkinColorIndex/PantsColorIndex`, Funktionen `CustomizeHead/SkinColor/HairColor/CustomizeCharacter`, OnRep-Replikation an alle Clients, Speichern/Laden über `LoadCharacterData`. Alles setzt den modularen ESRPG-Körper voraus; die Indizes und das Speichern/Replizieren sind aber wiederverwendbar, nur das „Anwenden“ muss für den MetaHuman neu geschrieben werden.
- **Kleidung** läuft über `AC_AshKleidung` (Weg A, Masken im Körpermaterial). Jede Hautton-Änderung muss im selben Material landen (Tint-Parameter), sonst bricht die Masken-Logik.

## Was die Technik hergibt (UE 5.8, geprüft an den Engine-Plugins)
- Die Regler des MetaHuman Creators (Gesichtsform `SetFaceModelCoefficients`, Körper `CommitBodyState`, Haut `CommitSkinSettings`) liegen alle im **Editor-Modul** `MetaHumanCharacterEditor`. Im Spiel gibt es sie nicht. Echte Schieberegler zur Laufzeit wären Eigenbau (Morph-Ziele oder mehrere gebackene DNA-Varianten) und sind für einen Abend zu groß.
- Zur Laufzeit gibt es das Modul `MetaHumanCharacterPalette` (`MetaHumanCharacterInstance`, `MetaHumanCollection`): fertige Teile (Gesichter, Grooms, Kleidung) aus einer vorbereiteten Sammlung tauschen. Das ist der von Epic vorgesehene Weg für Charakter-Erstellung im Spiel.
- Plugins `MetaHumanCharacter`, `MetaHumanSDK`, `MetaHumanGenerator` sind in `Ash.uproject` an. `MetaHumanRuntime` ist in 5.8 nur noch eine Weiterleitung auf das SDK.

## Was realistisch an einem Abend geht (Vorschlag, noch nicht entschieden)
Auswahl aus vorbereiteten Stücken statt Regler:
1. Geschlecht (Mann/Frau) – vorhanden, Frau braucht echten Körper.
2. Gesicht: 3–5 vorbereitete Köpfe je Geschlecht (im Editor mit dem MetaHuman Creator gebaut, als eigene MetaHuman-Assets gebacken).
3. Hautton: 3–4 Stufen als Tint-Parameter im Körper- und Gesichtsmaterial.
4. Haare und Bart: Liste von Grooms (aus `Common` und dem Lager), Haarfarbe als Material-Parameter.
5. Name.
Speichern: Indizes im ESRPG-Spielstand (vorhandene Felder), Replikation über die vorhandenen OnRep-Funktionen. Anzeige: 3D-Vorschau in der Figurwahl (ESRPG `CreatePreviewCharacter` ist schon angebunden).

## Fragerunde 25.10. (Antworten von S7even)
Umfang: Geschlecht, Gesicht, Hautton, Haare mit Farbe, Bart mit Farbe, Augenbrauen, Augenfarbe, Narben, Tätowierungen, Sommersprossen/Muttermale, Alter als Stufe, Schmutz/Wettergerbung, Name. Kein Körperbau, keine Stimme. Gesicht = fertige Köpfe (Regler später als eigenes Kapitel). Jeder Spieler wählt seine Figur, auch Gäste beim Beitreten. Fortschritt bleibt in der Welt, Aussehen und Name gehören zum Spieler (Figur-Datei lokal). Einmalig vor „Ins Tal“, Barbier im Spiel als Vormerkung. Heute nur der Mann, Frau als eigener Abend. Vorschau = ganze Figur, drehbar, mit Gesichts-Zoom.

## Probe Palette (25.10. abends, Kopie `/Game/Ash/Dev/Spike/MH_SpikePalette`, Skripte im Chat-Scratchpad `probe_palette*.py`)
- `MH_Ash_M` ist ein `MetaHumanCharacter`-Asset mit eingebauter Sammlung (`internal_collection`, Slots Hair/Eyebrows/Beard/Mustache/Eyelashes/Peachfuzz/Outfits/Top/Bottom/SkeletalMesh/Character; schon zwei Frisuren, drei Brauen, zwei Bärte drin). Diese Sammlung ist **nicht gebaut**: `assemble` scheitert sofort („Collection has not been built“).
- Bauen einer Sammlung (`UMetaHumanCollection::Build`) ist in Python nicht erreichbar, nur im Sammlungs-Editor per Hand. Das Creator-Subsystem `MetaHumanCharacterEditorSubsystem` ist per Python erreichbar: `try_add_object_to_edit` (lädt ~30 s Textur-Synthese), `assemble_for_preview` baut eine flüchtige Vorschau-Sammlung und setzt die Instanz zusammen (35 s): Ausgabe `MetaHumanDefaultAssemblyOutput` mit FaceMesh, BodyMesh, Hair-Bindung und veränderbaren Material-Instanzen für Kopf, Zähne, Augen, Haar. Außerdem skriptbar: `build_meta_human` (= Knopf „Assemble“, backt Köpfe als Assets), `set_face_model_coefficients`, `commit_face_state`, `commit_skin_settings`, `commit_eyes_settings`, `spawn_meta_human_actor`.
- Laufzeit-Klassen in Python/Blueprint: `MetaHumanCharacterInstance` (`set_meta_human_collection`, `set_single_slot_selection`, `assemble`, `get_assembly_output`), Aktor-Schnittstelle `MetaHumanCharacterActorInterface` (`SetMetaHumanInstance`, Blueprint-Ereignis), Standard-Pipeline mit einstellbarer Aktor-Klasse.
- Plugin-Inhalt: 29 fertige Köpfe (`/MetaHumanCharacter/Optional/Presets/…`), 95 Groom-Bindungen als Garderoben-Stücke (`/MetaHumanCharacter/Optional/Grooms/Bindings/…`).
- Groom-Bindungen sind auch ohne Palette per Blueprint erzeugbar: `GroomBlueprintLibrary.CreateNewGroomBindingAsset` (HairStrandsCore).
- Spielfigur heute: `Mesh` = `SKM_MH_Ash_M_BodyMesh` (86 Sockel, Masken-Material), `MH_Face`, Grooms `MH_Hair/Beard/Eyebrows/Eyelashes/Mustache`, `MH_LODSync`, `MH_Outfit` (Bruche), `AshCloth_*`, alte ESRPG-Teile `HeadMesh/BodyMesh/PantsMesh/HandsMesh/FeetMesh` (Jess).
- Folgerung: Die Palette liefert Gesicht und Grooms, der Körper muss unserer bleiben (Sockel, Masken). Narben, Tätowierungen, Hautton am Körper bleiben in jedem Fall eigene Materialarbeit. Fertige Angebote: UMSE-Lobby (`W_Customization`) für Ablauf und Speicherdatei; Fab „Meta Customization System“ (Blueprint, Knochen-Skalierung, UE 5.4–5.6, Replikation unklar) https://www.fab.com/listings/055a6486-ad17-4590-aa1e-261d47f7f041

## Was der nächste Chat zuerst tut
1. Fragerunde mit S7even (eine Frage je Runde, siehe unten), dann Entwurf in `docs/archiv/vor-umps/superpowers/specs/2026-10-25-charakter-erstellung-design.md`.
2. Vor dem Editor-Bau: Regel 0010 prüfen (Kleidung-Handtest offen; ein Bau-Kapitel im Editor).
3. Editor-Sprache Englisch, Play-Prüfung vorher.

## Regeln
- Nichts in `Ash/Content` ablegen ohne Ja von S7even (neue MetaHuman-Köpfe, Grooms).
- Chirurgisch: `WBP_AshCharacterPick` erweitern, nicht neu bauen; `AC_AshKleidung` und Körpermaterial nur um den Tint-Parameter ergänzen.
- Sockel- und Asset-Namen englisch.

## Offene Fragen an S7even (Reihenfolge der Fragerunde)
1. Umfang: Welche Dinge soll der Spieler ändern können? (Geschlecht, Gesicht, Hautton, Haar, Bart, Körperbau, Alter/Narben, Name)
2. Gesicht: fertige Köpfe zur Auswahl (machbar heute) oder Regler (Eigenbau, mehrere Abende)?
3. Ort: in der bestehenden Figurwahl vor „Ins Tal“, auch für Gäste beim Beitreten?
4. Nachträglich änderbar (Spiegel/Barbier im Spiel) oder nur einmal vor Spielbeginn?
5. Frau: echten weiblichen MetaHuman-Körper heute mit bauen oder zuerst nur der Mann?
6. Vorschau: ganze Figur drehbar oder nur Kopf/Oberkörper?
