# Übergabe: Charakter-Erstellung vor Spielbeginn (Vorbereitung 25.10.2026)

## Worum es geht
S7even (25.10. nachmittags): „Ziel ist es, dass der Spieler sich seinen Char individuell vor Spielbeginn anpassen kann.“ Bau am Abend des 25.10. Diese Notiz sammelt, was schon da ist, was die Technik hergibt und welche Fragen vor dem Entwurf offen sind. Der Entwurf selbst kommt nach der Fragerunde nach `docs/superpowers/specs/`.

## Stand (was es schon gibt)
- **Spielfigur** = MetaHuman `MH_Ash_M` mit vollem Körper (seit 25.10., Kleidung-Chat). Gesicht `SKM_MH_Ash_M_FaceMesh`, Körper `SKM_MH_Ash_M_BodyMesh`, Haut über eigenes gebackenes Material `M_AshSkinBaked` / `MI_Body_Baked` (Hauttextur `T_AshBody_BC`, Kleidungs-Masken). Grooms im Ordner `MetaHumans/MH_Ash_M/Grooms` (Haar BrushCut, Bart Curly, Brauen, Wimpern).
- **Frau**: `BP_AshPlayerCharacter_F` und `MH_Ash_F.uasset` existieren, tragen aber laut Anleitung §30 („Figurwahl“) bis zur MetaHuman-Montage dieselbe Gestalt wie der Mann. Ein echter weiblicher Körper fehlt. `MetaHumans/Common/Female` liegt im Projekt.
- **Figurwahl im Hauptmenü** (Paket 13, Task 6): `WBP_AshCharacterPick` (Skript `Tools/add_menus.mjs` ab Zeile 318 und 581): Kasten 883 px, zwei Kacheln Mann/Frau aus `BP_AshGameInstance → PlayerCharacterClasses`, Silhouetten statt 3D-Vorschau (3D-Vorschau war als P1 vorgemerkt), Knöpfe Zurück · Ins Tal. Gleiche Wahl beim Welt-Eröffnen und beim Beitreten (Gast-Klasse über `TransferPlayerData`, Übernahme beim Host noch nicht gemessen). Prüfung `Tools/check_menus.py`.
- **ESRPG bringt ein Anpassungssystem mit** (Doku `docs/reference/esrpg-v4-doku.md`, Abschnitte „Anpassungs-Einstellungen“, „Anpassungszustand“, „Anpassung“): Listen `CustomizedHeadMeshes/PantsMeshes`, `CustomizedHairColors/SkinColors/PantsColors`, Indizes `HairTypeIndex/HairColorIndex/SkinColorIndex/PantsColorIndex`, Funktionen `CustomizeHead/SkinColor/HairColor/CustomizeCharacter`, OnRep-Replikation an alle Clients, Speichern/Laden über `LoadCharacterData`. Alles setzt den modularen ESRPG-Körper voraus; die Indizes und das Speichern/Replizieren sind aber wiederverwendbar, nur das „Anwenden“ muss für den MetaHuman neu geschrieben werden.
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

## Was der nächste Chat zuerst tut
1. Fragerunde mit S7even (eine Frage je Runde, siehe unten), dann Entwurf in `docs/superpowers/specs/2026-10-25-charakter-erstellung-design.md`.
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
