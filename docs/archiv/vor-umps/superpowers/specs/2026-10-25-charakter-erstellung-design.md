# Entwurf: Charakter-Erstellung vor Spielbeginn

Chat „Charakter-Erstellung“, 25.10.2026. Vorbereitung und Probe: [analysis/2026-10-25-charakter-erstellung-vorbereitung.md](../../analysis/2026-10-25-charakter-erstellung-vorbereitung.md).

## Ziel
Jeder Spieler passt seine Figur vor „Ins Tal“ an: beim Welt-Eröffnen und beim Beitreten. Die Figur gehört zum Spieler, der Fortschritt zur Welt. Die Figur ist im Koop bei allen gleich zu sehen und überlebt Tod und Neuladen.

## Vorgaben von S7even (25.10.)
- Umfang: Geschlecht, Gesicht, Hautton, Haare mit Farbe, Bart mit Farbe, Augenbrauen, Augenfarbe, Narben, Tätowierungen, Sommersprossen und Muttermale, Alter als Stufe, Schmutz und Wettergerbung, Name. Kein Körperbau, keine Stimme.
- Gesicht aus fertigen Köpfen. Regler später als eigenes Kapitel.
- Jeder Spieler wählt, auch Gäste beim Beitreten. Aussehen und Name gehören zum Spieler (lokale Figur-Datei), der Fortschritt bleibt im Weltspielstand beim Host (S7even: „gute Idee“ auf meinen Rat; Begründung: kleiner Speicher-Umbau, ausgeglichene Welten, kein Doppeln über Welten).
- Einmalig vor Spielbeginn. Barbier im Spiel als Vormerkung.
- Heute nur der Mann. Die Frau folgt als eigener Abend.
- Vorschau: ganze Figur, drehbar, mit Gesichts-Zoom.
- Weg 1 (eigene Teileliste und Komponente), entschieden nach der Palette-Probe: gleicher Umfang für den Spieler, alles per Skript baubar, unsere Figur bleibt. Die Palette bleibt Rückfall, falls später Fab-Outfits oder Körperbauten gewünscht sind.
- Figurtausch (andere Grundfigur) und Starterkleidung: später, wie die Starterkleidung.
- Lehre vom 29./30.09. (Frisur in der Hauttextur gebacken): Köpfe ohne Haar und Brauen backen; `UseUnbakedScalpSkin`, Groom-Stufen 1,1,1,1 und MI_WI-Materialien bleiben als Sicherheitsnetz; `check_player_hair.py` je Kopf und Frisur.

## Lösung

### 1. Datensatz `S_AshFigur`
Eine Blueprint-Struktur, alle Wahlfelder als Zeilennamen (`Name`) der Teile-Tabellen, nicht als Zahlen, damit neue Teile Gespeichertes nicht verschieben:
`Geschlecht` (Mann/Frau, Enum), `Kopf`, `Hautton`, `Haar`, `Haarfarbe`, `Bart`, `Bartfarbe`, `Brauen`, `Augenfarbe`, `Narbe`, `Taetowierung`, `Sommersprossen` (0–3), `Alter` (0–3), `Schmutz` (0–3), `Name` (Text, 2–16 Zeichen).
Leerer Zeilenname = Standard (erster passender Eintrag). Unbekannter Zeilenname (Teil später entfernt) = Standard, kein Fehler.

### 2. Teile-Tabellen
- `DT_AshFigurTeile` (Struktur `S_AshFigurTeil`): `Art` (Enum: Kopf, Haar, Bart, Brauen, Narbe, Taetowierung), `Anzeigename` (Text, übersetzbar), `Geschlecht` (Mann/Frau/Beide), `GesichtsMesh` (Soft, nur Kopf), `Groom` (Soft, nur Haar/Bart/Brauen), `Maske` (Soft Textur, nur Narbe/Taetowierung), `Vorschaubild` (Soft Textur, optional), `Reihenfolge`.
- `DT_AshFigurFarben` (Struktur `S_AshFigurFarbe`): `Art` (Enum: Hautton, Haarfarbe, Augenfarbe), `Anzeigename`, `Farbe` (LinearColor für die Kachel), `Melanin`, `Roetung` (Haut und Haar: Werte für die MetaHuman-Materialien), `Reihenfolge`.
- `DT_AshFigurBindungen` (Struktur `S_AshFigurBindung`): `Kopf` (Zeilenname), `Groom` (Zeilenname), `Bindung` (Soft GroomBindingAsset). Eine Zeile je Kopf und Groom, per Skript erzeugt (`GroomBlueprintLibrary.CreateNewGroomBindingAsset`, Editor-Lauf). Fehlt eine Bindung, wird der Groom ohne Bindung gesetzt und die Prüfung meldet es.
Ablage der Tabellen: `/Game/Ash/Data/Figur/` (Content-Regel: vorher von S7even bestätigt).

### 3. Komponente `AC_AshFigur` an `BP_AshPlayerCharacter`
- Variable `Figur` (`S_AshFigur`, repliziert, `OnRep_Figur` → `Anwenden`).
- `ServerSetzeFigur(S_AshFigur)` (Run on Server, Reliable): prüft den Datensatz (Zeilennamen vorhanden, Geschlecht passt zur Klasse, Name gefiltert), setzt `Figur`, schreibt sie in `BP_AshPlayerState.AshFigur` (repliziert), ruft `Anwenden` auf dem Server.
- `Anwenden`:
  1. Kopf: `MH_Face.SkeletalMeshAsset` = `GesichtsMesh` des Kopfes; Post-Process-ABP des Gesichts bleibt das des Meshes; `MH_LODSync` behält die Zuordnung; danach `UseUnbakedScalpSkin` erneut (Haut der Stufe 1 auf Stufen 3 und 5–7).
  2. Grooms: `MH_Hair`, `MH_Beard`, `MH_Eyebrows` bekommen `GroomAsset` und `BindingAsset` aus `DT_AshFigurBindungen`; „kein Haar“/„kein Bart“ = Groom leer. `MH_Eyelashes`, `MH_Mustache`, Peachfuzz bleiben wie heute (Mustache leer, sobald Bärte Schnurrbärte enthalten).
  3. Farben: dynamische Material-Instanzen; Kopf-Haut und Körper (`MI_Body_Baked`) bekommen dieselben Werte Melanin/Rötung aus `DT_AshFigurFarben`; Haar- und Bart-Material (MI_WI) Melanin/Rötung; Augen (Iris-Farbe) auf beiden Augen-Slots.
  4. Auflagen (Teil 2): Narbe, Tätowierung, Sommersprossen, Schmutz, Alter als Texturen und Stärken in Kopf- und Körpermaterial (Parameter `AshNarbe`, `AshTattoo`, `AshSommersprossen`, `AshSchmutz`, `AshAlter`; Haar-Ergrauen über Melanin-Abschwächung).
- `Anwenden` ist wiederholbar (gleiche Eingabe → gleiches Ergebnis) und läuft auf Server und allen Clients.
- Ich-Sicht: Kopf und Grooms sind in der Ich-Sicht ausgeblendet wie heute; `Anwenden` ändert daran nichts (Prüfung `fp`).

### 4. Speichern, Übergabe, Koop
- `SG_AshFigur` (SaveGame): `Figur`, `Version`. Slot `AshFigur` lokal je Spieler (`SaveGameToSlot`, Nutzer-Index 0). Keine Verbindung zum Weltspielstand.
- Ablauf Host: Figur-Erstellung → Speichern → „Welt eröffnen“ wie heute → beim ersten Erscheinen der Figur ruft der besitzende Client in `AC_AshFigur.BeginPlay` (nur lokal gesteuert) `LadeFigurDatei` → `ServerSetzeFigur`.
- Ablauf Gast: Figur-Erstellung vor dem Beitreten (Fenster aus dem Koop-Fenster heraus, dann Join) → gleicher Weg beim Erscheinen.
- Wiedererscheinen nach dem Tod: Server liest `BP_AshPlayerState.AshFigur` (bleibt über den Tod, wie `AshKeptEquipment`) und ruft `Anwenden` in `AshAfterRespawn`; der Client muss nichts erneut senden.
- Spät beitretende Spieler sehen alle Figuren über die Replikation von `Figur` (OnRep beim ersten Empfang).
- Welt laden: Figur kommt wieder aus der Figur-Datei des Spielers, nicht aus dem Weltspielstand. Hat ein Spieler seine Figur-Datei geändert, erscheint er mit der neuen Figur (gewollt).

### 5. Fenster `WBP_AshFigur` (ersetzt die Kacheln der Figurwahl)
- Rahmen wie die Figurwahl heute (Kasten über dem Siegelbild, Deckung ≥ 88 %, Hexer-Grundriss, Fassung 2).
- Links: Liste der Kategorien, je Zeile „‹ Name ›“ (Pfeile links/rechts, Tastatur ←/→, ↑/↓ wechselt die Zeile): Geschlecht (Frau gedimmt bis zum Frauen-Abend), Kopf, Hautton, Haar, Haarfarbe, Bart, Bartfarbe, Brauen, Augen, Narbe, Tätowierung, Sommersprossen, Alter, Schmutz. Darunter Name-Feld. Farben als kleine Kacheln in der Zeile.
- Rechts: die echte Figur. In `L_AshMainMenu` steht `BP_AshFigurVorschau` (Child von `BP_AshPlayerCharacter` ohne Steuerung, Haltung = Stehen) auf einem Sockel mit eigener Beleuchtung, eine `SceneCapture2D` zeichnet in ein Render-Ziel, das Bild liegt im Fenster. Jede Änderung ruft `AC_AshFigur.Anwenden` an der Vorschau-Figur. Maus ziehen dreht die Figur (Yaw), Mausrad oder Knopf „Gesicht“ fährt die Kamera zum Kopf; Zeilen Kopf/Haar/Bart/Brauen/Augen/Narbe zoomen beim Anwählen selbst aufs Gesicht, Körper-Zeilen zurück.
- Knöpfe: Zurück · Zufall (würfelt alle Zeilen, Geschlecht bleibt) · Ins Tal (Host) bzw. Beitreten (Gast). „Ins Tal“ speichert die Figur-Datei und startet wie heute.
- Erster Start ohne Figur-Datei: Fenster öffnet mit Standardfigur (heutige Figur). Mit Figur-Datei: Fenster zeigt die gespeicherte Figur, „Ins Tal“ sofort möglich.
- ESRPG `CreateDefaultPreviewCharacter`/`CustomizeCharacterBorder` bleiben ausgeblendet wie heute (Weg A).

### 6. Inhalte (Editor, per Skript `Tools/figur_setup.py`)
- Köpfe Mann: vier Köpfe aus den Creator-Vorlagen (`/MetaHumanCharacter/Optional/Presets/…`, Auswahl durch S7even auf einer Sichtungsseite) auf den Körper von `MH_Ash_M` gesetzt (Creator-Subsystem: Kopie von `MH_Ash_M`, Gesichtszustand aus der Vorlage, `commit_face_state`), **ohne Haar und Brauen** gebacken (`build_meta_human`), Ablage `/Game/Ash/Characters/MetaHumans/Koepfe/MH_Ash_M_K1…K4` (Content-Regel). Der heutige Kopf ist K1.
- Grooms: sechs Frisuren, vier Bärte (darunter „kein Bart“), drei Brauen aus `/MetaHumanCharacter/Optional/Grooms` nach `/Game/Ash/Characters/MetaHumans/Grooms/`; Bindungen je Kopf per Skript.
- Farben: sechs Hauttöne, acht Haarfarben, sechs Augenfarben als Tabellenzeilen.
- Auflagen (Teil 2): Narben (4), Tätowierungen (4), Sommersprossen (1), Schmutz (1), Alter (Falten-Normalstärke + Ergrauen). Quelle: zuerst Lager und Fab-Käufe durchsuchen, sonst eigene Masken (Blender-Skript wie `legend_textur.py`).
- Vorschaubilder: aus dem Editor gerendert (`CaptureAssetImage` / Bildserie), optional.

### 7. Prüfungen
- `check_figur.py` (Play): Figur-Datei schreiben → Welt starten → Kopf, Grooms, Farben an der Figur wie gespeichert; Tod → Wiedererscheinen → gleich; Koop zwei Fenster → Gast-Figur beim Host und Host-Figur beim Gast wie gespeichert; Ich-Sicht ohne Kopf; `check_player_hair.py` je Kopf und Frisur (keine gebackene Frisur sichtbar auf Entfernung).
- `check_menus.py` erweitert: Fenster öffnet, Zeilen wechseln, Vorschau reagiert, „Ins Tal“ speichert die Datei.
- Handtest-Seite (interaktiv) mit Urteilen: Optik je Kopf, Frisuren auf Entfernung, Koop, Name, Zufall.

### 8. Reihenfolge (zwei Teile)
- Teil 1 (heute): Datensatz, Tabellen, Komponente, Speichern, Koop, Köpfe, Grooms, Farben, Fenster mit Vorschau, Prüfungen.
- Teil 2: Auflagen (Narben, Tätowierungen, Sommersprossen, Schmutz, Alter) als Materialarbeit mit eigenen Texturen.

## Was nicht dazugehört
Frau (eigener Abend), Körperbau, Regler für Gesichtsform, Barbier im Spiel, Figurtausch der Grundfigur, Starterkleidung, Stimme, Völker, MetaHuman-Palette.

## Offene Fragen
1. Ablageorte `/Game/Ash/Data/Figur/`, `/Game/Ash/Characters/MetaHumans/Koepfe/` und `…/Grooms/` (Content-Regel, S7even).
2. Welche vier Vorlagen-Köpfe (Sichtungsseite im Plan, Teil 1).
3. Gast-Ablauf: Fenster vor dem Beitreten aus dem Koop-Fenster, oder erst nach dem Verbinden vor dem Erscheinen? Entwurf: vorher, weil ESRPG beim Join sofort erscheint.
4. Teil 2: Masken-Quellen (Lager/Fab) noch nicht gesichtet.
