# Charakter-Erstellung Teil 2 – Plan (26.10.2026)

Entwurf: [2026-10-26-charakter-erstellung-teil2-design.md](../specs/2026-10-26-charakter-erstellung-teil2-design.md). Entscheidung S7even 26.10.: Übergabe über ein Server-Ereignis (von Hand angelegt), nicht über die ESRPG-Zahlen.

## Ziel
Narben, Tätowierungen, Sommersprossen, Alter und Schmutz als Stufen im Figur-Fenster; wirken im Spiel auf jeden Kopf, kommen über ein eigenes Server-Ereignis zum Server, bleiben in der Figur-Datei.

## Voraussetzungen
- Teil 1 fertig und committet (Stand 26.10. abends: 8e04d8cce).
- Ordner `/Game/Ash/Characters/Player/Figur/Material/` und `…/Figur/Masken/` (Freigabe S7even, Entwurf Frage 2).
- Editor Englisch, kein Play; Blueprint-DSL über `Tools/add_figur.mjs` (Bauteil) und `Tools/add_figur_menu.mjs` (Fenster).
- Gemessen: Werkzeuge können kein Custom Event mit typisierten Pins oder Server-Flag anlegen (26.10., `rpc_probe`). Die DSL füllt ein **vorhandenes** Ereignis mit Parametern (`(event Name (P1 P2) …)`).

## Aufgaben

### Aufgabe 0 – Server-Ereignis (Handarbeit S7even, 2 Minuten) + Anbindung
1. S7even legt in `AC_AshFigur` (Player/Figur) ein Custom Event `ServerSetzeFigur` an: Inputs `NeueWahl` (Name, Array) und `NeuerName` (String); Details: Replicates = **Run on Server**, **Reliable** an. Compile, Save. (Schritte in Anleitung §55, Abschnitt „Server-Ereignis“.)
2. Skript: `add_figur.mjs` Schritt `rpc`: DSL `(event ServerSetzeFigur (NeueWahl NeuerName) (CallFunction|SetzeFigurLokal :NeueWahl NeueWahl :NeuerName NeuerName))`; Prüfung mit `list_events`/`get_node_infos`, dass Pins `NeueWahl` (Name[]) und `NeuerName` (String) da sind.
3. Client-Seite: `AC_AshFigur.BeginPlay` ruft bei `IsLocallyControlled` und nicht Server nach `LadeFigurDatei` das Ereignis `ServerSetzeFigur(Wahl, Name)`; der Server setzt über `SetzeFigurLokal` → repliziert → `OnRep_Wahl`. Der ESRPG-Weg (vier Zahlen) bleibt als Vorlauf für Kopf/Haar/Bart/Brauen/Farben, bis das Ereignis greift; danach kann er in Teil 3 entfallen.
- Prüfung: `check_figur.py rpc` – Zwei-Spieler-Play (Listen Server + Client), Client ändert Wahl, Server-Figur folgt (Abgleich über `Wahl` am Server-Actor). Commit.

### Aufgabe 1 – Material `M_AshFaceBaked` mit Ash-Schicht
1. `Tools/archiv-altes-ash/figur_material.py` (Muster `kleidung_setup.py` Aufgabe 2): Kopie von Epics `M_skin_unified_baked` nach `Figur/Material/M_AshFaceBaked`; Break/Make-Material-Attributes-Kette; Parameter: Texturen `AshFreckles`, `AshTattoo`, `AshScar`, `AshDirt` (TC_Masks, Standard schwarz = aus), Skalare `AshFrecklesStrength`, `AshTattooStrength`, `AshScarStrength`, `AshDirtStrength`, `AshAgeWrinkles` (0–1), Vektor `AshTattooColor`. Wirkungen wie im Entwurf (Lerp auf BaseColor, Rauheit, Normal-Zumischung der Falten-Deltas).
2. Je Kopf eine Instanz `MI_AshFace_K<n>` (Kind von `M_AshFaceBaked`, Texturen vom Kopf-Bake `T_Head_LOD1_*` + Falten `T_Face_Normal_Animated_WM1–3`); `Anwenden` setzt sie auf `head_LOD1/3/57` statt Epics `MI_Face_Skin_Baked_LOD1` (Hautton-Multiplikator bleibt).
3. Körper: `M_AshSkinBaked` bekommt `AshDirt` + `AshDirtStrength` (gleiche Knoten, Körper-UV 1002).
- Prüfung: `figur_material.py --check` (Parameter vorhanden, Instanzen kompilieren), Bildprobe im Play mit `AshDirtStrength 1` auf Gesicht und Körper. Commit.

### Aufgabe 2 – Masken-Bilder
1. `Tools/archiv-altes-ash/figur_masken.py` (PIL, ohne Editor): aus Epics `T_region_face_*`/`T_region_noises` (vorher per `export_geometry`? nein: Texturen per `unreal.TextureExporterTGA` exportieren, Teil `export`) Schmutz-Masken `T_AshDirt_Face`, `T_AshDirt_Body`; Narben `T_AshScar_Braue`, `_Wange`, `_Lippe` (R = Farbe, G = Normalstörung); Tätowierungen `T_AshTattoo_Stirn`, `_Wange`, `_Hals` (RGBA). 2048², Graustufen/RGBA, Import als TC_Masks, kein sRGB (Teil `import`).
2. Sommersprossen: Epics `T_Freckles_001` (Leicht) und `T_Freckles_003` (Stark) direkt referenzieren (Plugin-Pfad in der Tabelle).
- Prüfung: Bildbogen Gesicht mit jeder Maske einzeln bei Stärke 1. Commit (Masken im Figur-Ordner).

### Aufgabe 3 – Tabellen, Listen, Bauteil
1. `ash_figur_teile.csv`: Arten `Narbe` (Keine, Braue, Wange, Lippe), `Taetowierung` (Keine, Stirn, Wange, Hals), `Sommersprossen` (Keine, Leicht, Stark), `Alter` (Jung, Mittel, Reif, Alt), `Schmutz` (Sauber, Leicht, Stark); neue Spalte `staerke`. `apply_figur.py`: Spalte `TeileStaerke`, Listen `NarbeZeilen … SchmutzZeilen`, `--check`.
2. `add_figur.mjs`: Variablen (`TeileStaerke`, fünf `…Zeilen`), `ListeVon` für Zeilen 8–12, `Anwenden`: je Auflage Maske + Stärke setzen (`SetTextureParameterValueOnMaterials`/`SetScalarParameterValueOnMaterials` auf Gesicht, Schmutz auch Körper), Alter: `AshAgeWrinkles` und Haar-Melanin-Abzug in `GROOM`. Standard (keine Wahl) bleibt unverändert.
3. `check_figur.py teile` um die fünf Arten erweitern (Parameterwerte am Gesicht lesen). Commit.

### Aufgabe 4 – Fenster
1. `add_figur_menu.mjs`: Zeilen 9–13 (NARBE, TÄTOWIERUNG, SOMMERSPROSSEN, ALTER, SCHMUTZ) wie die bisherigen (Beschriftung im Kasten, ‹ Wert ›), `FigurWechsel`/`FigurZufall`/`FigurAnzeigen` auf 13 Felder, Gesichts-Zoom bei allen fünf; Figur-Datei 13 Felder (Kodieren bleibt bei den acht ESRPG-Feldern).
2. Kasten-Höhe prüfen (13 Zeilen + Knöpfe bei 1080p), sonst Zeilenabstand 4 → 2.
- Prüfung: `check_figur_menu.py` (Zeile Schmutz ‹› ändert Parameter), Bildbogen aller Stufen. Commit.

### Aufgabe 5 – Abschluss
Handtest-Liste um Punkte 17–22 (je Auflage, Alter graues Haar, Koop über das Ereignis) erweitern, Seite neu bauen; Anleitung §55 (Material, Masken, Ereignis); STAND; Gedächtnis (Lehren Material/DSL).

## Abschluss
Alle Prüfungen grün, Bildbögen gezeigt, Commit je Aufgabe, STAND mit offenen Punkten (Fab-Motive, Frau, Barbier).
