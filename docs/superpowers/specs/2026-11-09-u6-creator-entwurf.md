# Entwurf: Charakter-Erstellung in der Lobby (U5 Aufgabe u6)

Unterlage für den Bau-Chat, geschrieben ohne Editor (09.11. abends, Auftrag des Überwachers U5). Grundlage: [U5-Plan](../plans/2026-11-05-u5-figur.md) Aufgabe u6 und [Schrittliste](../plans/2026-11-05-u5-schritte.md) u6.1–u6.10, alter Creator (`Tools/add_figur_menu.mjs`, `Tools/archiv-altes-ash/setup_figur.py`, Listen `Tools/ash_tables/ash_figur_*.csv`), [A3-Bericht](../../analysis/2026-11-09-u4a-a3-bericht.md), [U4b-Bericht](../../analysis/2026-11-08-u4b-bericht.md), [Gemeinsames U4-Konzept](../../analysis/2026-11-09-u4-konzept-gemeinsam.md), [UMPS-Anbindung §8](../../reference/umps-fenster-anbindung.md).

## Ziel
Jeder Spieler stellt sich vor dem Aufbruch in der Lobby „Lager vor dem Aufbruch“ seinen MetaHuman zusammen (Mann, Köpfe K1–K4). Das Aussehen reist über den UMPS-Lobby-Weg zu allen Mitspielern, liegt örtlich beim Spieler und erscheint so in der Welt wie in der Lobby. Fenster im Ash-Stil A3, Texte Englisch mit deutscher Übersetzung.

## Vorgaben von S7even
- Umfang (25.10.): Gesicht aus fertigen Köpfen, Hautton, Haar und Farbe, Bart und Farbe, Brauen, Augenfarbe, Narben, Tätowierungen (drei, je Farbe), Sommersprossen, Alter, Schmutz. Kein Körperbau, keine Stimme, Regler später. Nur der Mann; die Frau als eigener Abend.
- Jeder Spieler wählt, auch Gäste. Aussehen gehört zum Spieler, der Fortschritt bleibt in der Welt. Einmalig vor dem Aufbruch; Barbier im Spiel vorgemerkt.
- Vorschau: ganze Figur, drehbar, mit Gesichts-Zoom (27.10.: Hautton ganze Figur, Arme/Körper-Zeilen lassen die Kamera stehen, sonst Gesicht). Natürliches Licht, nicht überlichtet (EV100 0,9).
- Name = Steam-Name (26.10.; Handtest 09.11. Punkt 24 „später bei Figur“).
- Menüs (08.11.): nur Klicken, keine Tasten-Kästchen, kein Paket-Logo, Band passt bei jeder Größe (1280–1920 geprüft), wenig UI. Esc = Zurück überall.
- Sprache (09.11., für immer): Englisch als Quelle, Deutsch über Settings → Language.
- Qualität: Haare müssen auf jedem Kopf sitzen; „fertig“ nur mit Nahbild von vorn je Kopf.
- Köpfe (S7even 09.11. abends, über den Überwacher): Die vier Vorlagen K1–K4 aus dem alten Ash bleiben. Die Kopf-Liste kommt aus `ash_figur_teile.csv`, nicht fest auf vier; neue Köpfe hängen hinten an (Kopf backen, Grooms binden, Zeile ergänzen), alte Spielstände bleiben gültig.

## Lösung

### 1. Fenster-Aufbau in der Lobby (A3)
- **Ort:** `L_AshLobby`, erreichbar aus dem Band „Lager vor dem Aufbruch“ über einen neuen Eintrag **Appearance** (neben Aufbrechen, Bereit, Freunde einladen, Welt-Einstellungen, Zurück). Kein eigenes Vollbild-Fenster: das Band wechselt seinen Inhalt, die Lagerfeuer-Szene bleibt.
- **Figur:** der eigene `BP_LobbyPod`-Platz des Spielers bleibt stehen; die Kamera fährt in 0,6 s (Fensterkasten-Takt) auf seine Figur: ganze Figur links der Bildmitte, Band rechts. Gesichts-Zoom auf den Kopf, zurück mit **Full**. Drehen per Ziehen mit der Maus auf der Figur (wie alt) und zwei Pfeil-Knöpfen ‹ ›. Die drei Mitspieler-Plätze bleiben sichtbar, aber unscharf (Tiefenschärfe, kein Ausblenden).
- **Band rechts** (`WBP_AshCharacterPick` neu unter `/Game/Ash/UI/Lobby/`, Hülle und Knopf-Baustein `WBP_AshButtonHover`, Fensterkasten `WBP_AshWindowFrame` nur für Rückfragen): Titel „Appearance“ in Cinzel, darunter Steam-Bild und Steam-Name wie im Lager (nicht änderbar), dann drei Reiter wie im alten Creator (27.10. „nicht alles so voll“): **Body** (Head, Skin, Eyes, Age, Grime), **Hair** (Hair, Hair color, Beard, Beard color, Brows), **Marks** (Scar, Tattoo 1 + Color, Tattoo 2 + Color, Tattoo 3 + Color, Freckles). Je Zeile: Beschriftung im festen 150-px-Kasten, dann „‹ Wert ›“ (Wert gold, zentriert). Unten die Knopfzeile **Random · Face/Full · Done · Back**. Gesperrt dunkel, frei gold; Hover nur unter der Maus; Menü-Klänge `SFX_AshUI_*` an allen Knöpfen.
- **Done** schließt das Band zurück auf „Lager vor dem Aufbruch“ und löst Speichern und Senden aus (Abschnitt 3). **Back** verwirft die Änderungen seit dem Öffnen und setzt die Figur auf den gespeicherten Code zurück; bei Änderungen Rückfrage im Fensterkasten („Discard changes?“). Esc = Back.
- **Keine Tasten-Kästchen**, keine Paket-Zeile „LMB Select · TAB Close“, kein Namensfeld (alter `NameFeld`-Teil entfällt), Geschlechts-Zeile entfällt (nur Mann; Zeile kommt mit der Frau zurück).
- **Kamera-Werte** aus dem alten Creator als Start: ganze Figur Abstand 420 cm, FOV 50; Gesicht 150 cm, FOV 30, Kopfknochen z ≈ 72 über dem Figur-Ursprung; relativ zum Pod-Platz rechnen, nicht zum Weltursprung.

### 2. Texte
- Alle Beschriftungen und Werte über die String-Tabelle `ST_AshUI` (`/Game/Ash/UI/Localization/ST_AshUI`), Quelle Englisch, Spalte `de` als Übersetzung, Pflege in `Tools/ash_tables/ash_st_texte.csv`. Die alten Schlüssel aus `Tools/archiv-altes-ash/figur_texte.py` (`fig_*`, `figv_<row>`) werden in Punktschreibweise wie in `ash_st_texte.csv` übernommen (`fig.head`, `figv.haar_messy`; fertige Liste: `Tools/ash_tables/u6_creator_texte_vorschlag.csv`, 114 Zeilen), mit Englisch als Quelle gedreht: `fig_kopf` = „Head“/„Kopf“, `figv_Haar_Messy` = „Messy“/„Zerzaust“ (Spalten `name_en`/`name_de` der CSV).
- Neu: `fig_appearance` („Appearance“/„Aussehen“), `fig_done` („Done“/„Fertig“), `fig_back` („Back“/„Zurück“), `fig_discard` („Discard changes?“/„Änderungen verwerfen?“), `fig_reiter_koerper/haar/zeichen` („Body/Hair/Marks“).
- Designer-Texte per `TextLibrary.text_from_string_table`, Graph-Texte per `MakeTextfromStringTable(Advanced)`. Sprachbeweis nur im eigenständigen Spiel (`-game -culture=en|de`), nicht im Editor-Play (Regel A3).

### 3. Datenweg
- **Code:** eine Zahlenliste `AshFigurCode` (Integer-Array) in der Reihenfolge der Zeilen: Head, Skin, Hair, Hair color, Beard, Beard color, Brows, Eyes, Scar, Tattoo 1, Tattoo 2, Tattoo 3, Tattoo color 1–3, Freckles, Age, Grime (18 Einträge). Jeder Wert ist der Index in der jeweiligen Liste aus `ash_figur_teile.csv`/`ash_figur_farben.csv` (Zeilenposition je Art in der CSV, 0 = erste Zeile = Standard; die Spalte `reihenfolge` zählt über alle Arten und taugt nicht als Index). Die alte Packung in ESRPGs vier Zahlen (`Kodieren`/`Dekodieren`, Index·100+Index) entfällt; die Liste wird direkt übertragen. Leere oder zu kurze Liste = Standardfigur.
- **Struktur:** `S_PlayerCustomization` bekommt von Hand das Feld `AshFigurCode` (u6.1). Die UMPS-Felder (GenderType, Haut-, Haar-, Augenfarbe, Haar-, Bart-, Brauen-, Gesichts-Modell) bleiben stehen; `GenderType` steht beim MetaHuman auf `Metahuman` (3).
- **Was UMPS liefert:** `BPC_LobbyComponent` „SERVER Set Customization Data“ (Struktur komplett zum Server), „CLIENT Update Customization“ (an alle Lobby-Controller), „Save Customization“ → `SAV_Customization` (örtliche Datei des Spielers); `BPC_PlayerComponent` „Load Player Customization“ und „Update Customization or All Remotes“ beim Spawn in der Welt; `BP_LobbyPod` zeigt die Struktur in der Lobby. Vermutung aus dem Plan (u1.4 noch offen, in u6.1 prüfen): Die Struktur reist und speichert **als Ganzes**, dann braucht das neue Feld **kein neues Netzereignis**.
- **Was neu gebaut wird:** `AC_AshFigur` (ActorComponent, „Component Replicates“) unter `/Game/Ash/Characters/Player/Figur/` mit den Listen (Köpfe, Grooms je Kopf aus `ash_figur_grooms.csv`, Bindungen aus `ash_figur_bindungen.csv`, Farben) und den Funktionen `ListeVon(Zeile)`, `Anwenden(AshFigurCode)`, `Zufall()`. `Anwenden` setzt Gesichts-Mesh und Gesichts-Material je Kopf, Grooms mit Bindung je Kopf (Haar, Bart, Brauen, Wimpern je Kopf; Schnurrbart aus), Hautton über „Basecolor Global Multiply Post-Bake“, Augen-MI, Haar-Melanin, Auflagen (Narbe, Tattoos, Sommersprossen, Alter, Schmutz) über das eigene Gesichts-/Körpermaterial. Logik 1:1 aus `add_figur.mjs logik` und Teil 2, nur ohne ESRPG-Aufrufe.
- **Anbindung:** `AC_AshFigur` hängt an `ThirdPersonCharacter` **und** an `BP_LobbyPod`. Beide rufen in „Update Customization“ nach dem UMPS-Zweig `Metahuman` zusätzlich `Anwenden(AshFigurCode)`. In der Lobby schreibt das Fenster bei jedem ‹ › nur örtlich in den Pod (Vorschau); **Done** ruft „SERVER Set Customization Data“ mit der ganzen Struktur und „Save Customization“. Beim Spawn in der Welt läuft der vorhandene UMPS-Weg (Laden → Update an alle); nach Tod und Laden kommt der Code aus `SAV_Customization` wieder.
- **Koop:** Gast wählt → Server → alle Pods und später alle Figuren; spät Beitretende bekommen die Struktur mit „Update Customization or All Remotes“. Prüfung mit zwei Fenstern (Listen Server), Server-Aufrufe nur über Blueprint-Logik, nicht per Python (Lehre 26.10.).
- **Grenzen des Codes:** Wird eine Liste länger, bleiben alte Indizes gültig, weil nur angehängt wird (Regel in der CSV: Zeilen einer Art nie umsortieren, nur anhängen). Unbekannter Index = Standard und Logzeile `ASH-FIGUR unbekannt`.

### 4. Testkarte und Handtest
- **Testkarte `L_AshTests`:** Hof „Figur“ (Ordner `AshTests/S<n>_Figur`, blaues Schild „Figur · Appearance“), Spiegel-Ecke, Prüfpunkt `AshT_Figur_Aussehen_P` vor dem Spiegel; Schildtext: „Choose your look in the lobby, check it here from the front.“ Der Creator selbst liegt in der Lobby, auf der Karte wird nur geprüft (`u5_testkarte.py aussehen`, Skript neu nach Muster `u4a_testkarte.py`).
- **Handtest-Punkte** (Seite mit Urteils-Knöpfen in u7, Text Deutsch, Spielnamen englisch):
  1. Lobby → Appearance öffnet, Kamera fährt auf die eigene Figur, drei Mitspieler-Plätze bleiben sichtbar.
  2. Jede Zeile ‹ › wechselt sofort an der Lobby-Figur; Head K1–K4 mit Haar, Bart, Brauen ohne Absatz am Hals, keine Strähnen über der Wange (Nahbild von vorn je Kopf).
  3. Face/Full, Drehen per Ziehen und Pfeilen, Random.
  4. Back nach Änderung fragt, verwirft richtig; Esc = Back.
  5. Done, Aufbrechen: Figur in der Welt gleich wie in der Lobby (Prüfpunkt vor dem Spiegel), auch in der Ich-Sicht keine Reste.
  6. Spiel beenden, neu starten: Lobby zeigt die gespeicherte Figur.
  7. Koop: Gast wählt, Gastgeber sieht es in der Lobby und in der Welt, umgekehrt ebenso; spät beitretender Gast sieht beide richtig.
  8. Tod, Wiederbeleben, Laden: Aussehen bleibt.
  9. Sprache: Band und Werte Englisch im englischen, Deutsch im deutschen Spiel (`-game -culture`).
  10. Kein Tasten-Kästchen, kein Paket-Text, Band bei 1280×720 und 1920×1080 ganz im Bild.
- Prüfskripte: `check_figur.py teile/unbekannt/ich_sicht`, `check_figur_menu.py`, `check_figur_koop.py` auf UMPS-Namen umstellen (Karte `L_AshTests`, Figur `ThirdPersonCharacter`).

## Was nicht dazugehört
Frau (`MH_Ash_F`), Barbier im Spiel, Regler statt fertiger Köpfe, Körperbau, Stimme, Starterkleidung, Händler-Aussehen (`W_Customization*` des Pakets bleibt ausgeblendet, nicht gelöscht; Löschfrage am Schluss von U5).

## Offene Fragen für S7even (je mit vorläufiger Antwort)
1. **Frau in U5?** Vorläufig nein: nur der Mann, Geschlechts-Zeile entfällt bis zum Frauen-Abend; der Code lässt Platz (Index 0 der Liste „Geschlecht“ wäre Mann).
2. **Reihenfolge der Gruppen** – drei Reiter Body · Hair · Marks wie am 27.10., oder eine lange Liste? Vorläufig Reiter, weil 17 Zeilen das Band bei 720 p sprengen.
3. **Bühne:** Kamera schwenkt auf den eigenen Pod-Platz (vorläufig), oder eigener Spiegel-Platz vor dem Lagerfeuer für den, der gerade wählt? Vorläufig Schwenk: kein zweiter Pod, Mitspieler bleiben im Bild.
4. **Back nach Änderungen:** Rückfrage (vorläufig) oder stilles Verwerfen?
5. **Random:** auch Tattoos zufällig oder wie am 27.10. nur jedes vierte Mal? Vorläufig wie 27.10. (meist ohne Tattoo).
6. **Zeitpunkt:** Appearance nur in der Lobby (vorläufig) oder auch aus der Pause vor dem ersten Aufbruch? Vorläufig nur Lobby; Barbier später.
