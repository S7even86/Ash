# Sichtung: Download-Ordner (23.10.2026) – direkte Verwendung oder Neustart

> Stand 23.10.2026, Chat „UMSE-Sichtung“. Lesende Sichtung von `C:\Users\s7eve\Downloads` (18.251 Dateien, rund 80 GB). Nichts wurde entpackt, geöffnet oder nach Ash kopiert. Ergänzt die [UMSE-Sichtung](2026-10-23-umse-sichtung.md) vom selben Tag. Blueprint-Inhalte wurden nicht im Editor geöffnet, sondern über Dateinamen, Konfiguration und Namens-Spuren in den Binärdateien beurteilt (RPC- und RepNotify-Namen als Zeichen für Koop-Replikation).

**Kurz erklärt:**
- **Replikation:** Der Server schickt den Spielzustand an alle Mitspieler. Ohne sie kein Koop.
- **GASP:** Epics Bewegungsbeispiel mit Motion Matching, das Ash schon nutzt.
- **GAS:** Epics Fähigkeiten-System in C++. Ash nutzt es nicht.
- **IP / RM:** Animation auf der Stelle (In Place) oder mit Wurzelbewegung (Root Motion).

## 1. Kurzfazit

- **Kein Neustart.** Von allen Vorlagen hat nur eine Koop und mehr Substanz als Ash heute: **ACF Ultimate 4.5**. Sie ist ein C++-Gerüst auf GAS, also ein anderes Fundament, und würde die vier Wochen Eigenarbeit seit 27.09. nicht übernehmen. Moore's RPG Template ist Einzelspieler und fällt damit für Ash ganz weg.
- **ACF Ultimate ist die eine ernsthafte Rückfall-Option für den Kampf**, nicht für das ganze Spiel: Koop, 5.8-Binärdateien passen zur installierten Engine (kein Visual Studio nötig), GASP-Anbindung, Kombo-Graph, Zielerfassung, Hinrichtungen, Klettern, Reittiere, dazu 46 mitgelieferte Claude-Skills und ein eigener MCP-Assistent („Yarin“). Entscheidung erst nach dem Schwert-Handtest, nicht vorher.
- **Direkt verwendbar** (nach Lizenzeintrag): ROG Modular Medieval Beds (das offene „alte Bett“), Survival RPG Anim Set (Angeln, Lagerfeuer, Klettern), Bossy Enemy und Enemy Warrior (Banditen- und Boss-Angriffe, UE4-Skelett mit vorhandenem Umrechner), BCD-Schwertpaket (Alternative zum tänzelnden 9CG, erst sichten), Fishing System (Kapitel Werkzeuge Teil 2, Angel).
- **Referenz, kein Einbau:** Moore (Fertigkeiten durch Nutzung, Krankheiten, Dialog-Tabellen), Combat Game Sample (Lock-on, Eingabepuffer, Trefferreaktion auf GASP mit Koop), MPSurvival, RPG System All-In-One 5.5, Ultimate Open World (Schwimmen, Klettern).
- **Später entscheiden:** Ultra Dynamic Sky 9.7 (Wetter-Kapitel am Schluss, gegen das vorhandene Dynamic Volumetric Sky), Sensei Terrain (Tal am Schluss), Medieval Storage Props (Äste und Feuerholz, Qualität ungeprüft).

## 2. Übersicht

| Paket (Datei) | Datum | Umfang | Engine | Koop | Urteil |
|---|---|---|---|---|---|
| Moore's RPG Template v2.15 (`Neuer Ordner`) | 23.10. | 19,6 GB, 7.582 Dateien | 5.8 | **nein** (0 RepNotify, 0 Server-RPC in 365 Blueprints) | Referenz |
| Ultimate Multiplayer Survival Engine (`Neuer Ordner`) | 23.10. | 13 GB | 5.8 | ja | Referenz, siehe [UMSE-Sichtung](2026-10-23-umse-sichtung.md) |
| ACF Ultimate V4.5 (Plugin-Zip + FullSample-main.zip) | 23.10. | 5,7 GB, 1.518 C++-Dateien, 63 DLLs, 62 Module | 5.8.0, BuildId 55116800 = CompatibleChangelist unserer 5.8.3 | ja (C++) | Rückfall-Gerüst für den Kampf, Probe nach Schwert-Handtest |
| Combat Game Sample – Melee System 5.5 | 23.10. | 2,35 GB, 2.643 Dateien | 5.5 | ja (26 von 281 Blueprints mit RPC) | Referenz Kampf auf GASP |
| Ultimate Open World v1.3 | 23.10. | 3,5 GB, 3.516 Dateien | 5.7, Steam-Netztreiber | ja | Referenz Schwimmen/Klettern, Thema modern |
| Survival Multiplayer Template – MPSurvival | 23.10. | 0,33 GB, 519 Dateien | 5.6 | ja (24 von 200) | Referenz, deckt sich mit ESRPG |
| RPG System – All-In-One 5.5 | 23.10. | 0,24 GB, 838 Dateien | 5.5 | ja (25 von 300) | Referenz Magie/Begleiter, schon im Inventar (5.0-Fassung) |
| Massive RPG Systems 5.4 | 22.10. | 1,1 GB, 857 Dateien | 5.4, braucht RLPlugin | **nein** | weglassen |
| BCD All Animations Bundle 5.2 | 23.10. | 0,43 GB, 562 Clips | UE4-Mannequin | – | Schwert-Alternative sichten |
| Survival RPG Anim Set 5.1 | 22.10. | 0,94 GB, 276 Clips | UE5 Manny/Quinn | – | direkt: Angeln, Lagerfeuer, Leiter, Kante |
| Bossy Enemy Animation Pack 4.27 | 22.10. | 34 MB, 37 Clips | UE4-Mannequin mit Waffe | – | direkt: Boss |
| Enemy Warrior – Anim Pack 4.27 | 22.10. | 22 MB, 36 Clips | UE4-Mannequin mit Waffe | – | direkt: Bandit |
| Fishing System 5.2 | 22.10. | 0,37 GB, 520 Dateien + PDF | 5.2 | teils (RepNotify in Fisch, Rute, See) | Kapitel Werkzeuge Teil 2 (Angel) |
| Ultra Dynamic Sky v9.7 | 23.10. | 0,57 GB, 848 Dateien | 5.5 | – | Wetter-Kapitel am Schluss |
| ROG Modular Medieval Beds 4.27 | 22.10. | 0,41 GB, 25 Modelle | 4.27 | – | direkt: altes Bett |
| Medieval Storage Props v.01 4.17 | 22.10. | 0,58 GB, 52 Modelle | 4.17 | – | prüfen: Äste, Feuerholz, Fässer |
| Sensei Terrain EA | 15.10. | 0,11 GB | nur 5.8+ | – | Tal am Schluss |

Schon bekannt und in `reference/lager-lizenzen.md` oder im Gedächtnis: Free100Animations, Motifect (2 Pakete, nur Stickman-FBX), `sword_08.zip`, `wooden-sword.zip`, `blacksmith_free.glb`, `animations.zip` (1.879 FBX = Lager-Import), Ordner `assets` (Sketchfab-Sichtung 07.10., 17 Modelle, Auswahl offen), die drei Demo-Builds DCS, Essential Bow, Archer (19.10.), die PDFs ESRPG v4/v5 und EBS v10, `fab_library.json`, `ASH_Konzept_V1` (drei gleiche Kopien).

Nicht Ash: JARVIS-Unterlagen (`E:\JARVIS`), Codex-Aufträge, `StarRupture Base Layout.xlsx`, `TheLastShift_0_1_16` (gepacktes Spiel, 4,9 GB, April), Serien und Filme (S06–S08, rund 12 GB), Rechnungen, Installer, Sprachmodelle `de_DE-*.onnx`.

## 3. Einzelheiten

### Moore's RPG Template v2.15
Skyrim-artiges Einzelspieler-Gerüst: 44 Datentabellen (Gegenstände, Zauber, Krankheiten, Fertigkeiten mit Stufen, Quests, Dialoge, Wegpunkte), 60 Fenster, 1.025 Animationsclips und 205 Montagen (Angriff 52, Zauber 24, Ziehen/Wegstecken je 20, Ausweichen 12, Parade 8), Pferd, Wolf, Schlossknacken, dynamische Bücher, Mittelalter-Häuser (556 Modelle), MetaHuman-Varianten aller Figuren, Motion Matching (PoseSearch). Alles in einer Spielerfigur ohne Netzcode. Für Ash lohnt der Blick auf: Fertigkeiten durch Nutzung mit Perk-Stufen (`WorldPerksDataTable`, `WorldPerkTiersDataTable`), Krankheiten als Zustände, Temperatur-Volumen, Zelt und Schlafrolle als Übernachtungs-Objekte.

### ACF Ultimate V4.5 (Pask / Dark Tower)
Plugin mit 62 Modulen (Kampf, Aktionen, Kombo-Graph, Zielerfassung, Hinrichtungen, Klettern, Reittiere, Fahrzeuge, Inventar, Crafting, Bauen, Quests, Dialoge, Fertigkeitsbaum, Speichern, Karten, Teams, Statuseffekte, Musik, Ich-Sicht, Ladebildschirm) plus `FullSample-main` (Beispielprojekt mit GASP, MetaHuman Hadley, 9CG- und Spacebar-Clips, Paragon, Wyvern). Vorkompiliert für 5.8 (BuildId stimmt mit der installierten 5.8.3 überein). Neu gegenüber der Sichtung vom 19.10.: `Resources/Skills` mit 46 Claude-Skills und ein Editor-Assistent „Yarin“ mit eigenem MCP-Server auf Port 56571, der zusätzlich zu Epics MCP arbeitet. Das passt zur Ash-Arbeitsweise, kollidiert aber mit allem, was Ash an Inventar, Fenstern und Crafting hat. Vorsicht: Ein eigener Node-Dienst wird beim Editorstart mitgestartet.

### Combat Game Sample – Melee System 5.5
GASP-Sandbox mit Nahkampf: Lock-on-Komponente, Eingabepuffer, Trefferreaktion, Hinrichtungs-Manager, Kollisions-Manager, Doppelwaffen, Leiter-Klettern, Gruppen-KI mit Blockfreigabe, Blut-Decals, Kamerastoß. Repliziert. Genau die Liste aus dem [Kampf-Wumms-Plan](../superpowers/plans/2026-10-13-kampf-wumms.md). Thema neutral. Nur 5.5, Übertrag auf 5.8 ungeprüft.

### BCD All Animations Bundle 5.2
Acht Pakete (Katana V2/V3, Katana Combat, Speer, Schwert, Schwert V2/V3, Zwillingsschwert), jeder Clip als IP und RM. Schwert V3: Kombos A–F mit Teilschritten, Sprungangriff, Stehen, Gehen und Laufen in 8 Richtungen; Schwert V2 zusätzlich Treffer in vier Richtungen und groß/klein. Kein Block, kein Ausweichen. UE4-Skelett, Umrechner `RTG_AshAuto_Fight_To_MH` vorhanden. Am 13.10. schon vorgemerkt („BCD-Bundle: später fürs Kampf-Kapitel“). Sichtung wie bei Kubold mit `Tools/lager_pose_bilder.py` (Filmstreifen) möglich.

### Survival RPG Anim Set 5.1 (MotionCapify)
UE5-Skelett. Bogen 21, Schwert 8 Angriffe + 2 Stehen + Gehen/Seitwärts, Pferd 14, Angeln 5 (Start, Werfen 2, Warten, Aufnehmen), Lagerfeuer 6 (Sitzen), Leiter 6, Kante 5, Hängen 5, Abseilen 17, Seilrutsche 8, Schwimmen 4, Rolle 4, Boot und Floß. War Kandidat 3 der [Fab-Prüfung vom 11.10.](../reference/fab-animationspakete-2026-10-11.md).

### Bossy Enemy und Enemy Warrior (4.27)
Beide auf UE4-Mannequin mit Waffe, je IP und RM. Boss: Auftritt, 7 Angriffe (Kombo, Sprint mit Flächenschlag, Aufwärtshaken), pariert, taumelt, Treffer 4 Richtungen. Krieger: leicht/doppelt/schwer/Lauf-Angriff, Treffer 4 Richtungen, taumelt, 3 Stehen. Für den Banditen im Trainingsraum und den Boss-Entwurf.

### Fishing System 5.2
Zwei Ruten, zwei Fische, Wurm, See-Blueprint, Mannequin-Demo, Doku-PDF. Teilweise repliziert. Für Kapitel 4 „Angel“ als Grundlage oder Vorlage, muss auf 5.8 und auf die Werkzeug-Sockel (`AshGrip_*`) angepasst werden.

### Ultra Dynamic Sky v9.7
219 Blueprint-Bausteine (Wetter-Bereiche, Kalender, Wolkenschichten). Ash hat Dynamic Volumetric Sky und Brushify-Wind. Entscheidung gehört ins Wetter-Kapitel am Schluss (Fragerunde 10.10.: eigener Manager, Himmel und Wolken aus einem Paket).

### ROG Modular Medieval Beds, Medieval Storage Props, Sensei Terrain
ROG Beds: 25 Bauteile (Beine, Kopfteile, Seiten, Decken 4, Kissen 2, Liege) – am 04.10. als Bett-Kandidat (10,55 €) genannt, jetzt da. Storage Props (2017): Fässer, Körbe, Kisten, Truhen, Äste 1–4, Feuerholz 1–6, Zelt, Lampen – Qualität ungeprüft, vermutlich alt. Sensei Terrain: Landschafts-Werkzeug nur für 5.8+, drei Materialien (Standard, Bach, Nanite), 28 Beispiele – für den Talbau am Schluss.

### Ultimate Open World v1.3, MPSurvival, RPG System All-In-One 5.5
Open World: GTA-artig (Autos, Fußgänger, Schusswaffen, Missionen), aber auf GASP mit Schwimm-System, Traversal-Boxen und Steam-Netz. MPSurvival: kleines, sauberes Koop-Gerüst (Bauen, Vitalwerte, Sammeln, Inventar) unter eigener Lizenz von „Frero“ (alle Rechte vorbehalten). RPG AIO 5.5: Fertigkeiten mit Partikeln (Meteor, Tornado), Begleiter, Händler, Quests, Sitzungsbeitritt – Urteil vom Inventar bleibt: Referenz für Magie.

## 4. Urteil zur Frage Neustart

Nein. Begründung in drei Sätzen:
1. Moore (die größte Vorlage) ist Einzelspieler, UMSE bringt nichts, was ESRPG nicht hat, MPSurvival und RPG AIO sind kleiner als Ash.
2. ACF Ultimate wäre der einzige echte Schritt nach vorn, aber als C++/GAS-Gerüst ein kompletter Wechsel des Fundaments mit den bekannten Kosten (vier Wochen Eigenarbeit, Paket 13, Crafting-Leiter, Halterungen, Ich-Sicht neu). S7even hat am 22.10. „ACF zu teuer“ entschieden, bevor das Paket im Download lag.
3. Die Unzufriedenheit liegt bei Animationen, nicht beim Gerüst. Dafür liegen jetzt drei Clip-Pakete bereit (BCD, Survival RPG, Bossy/Warrior).

Wann ACF doch zu prüfen wäre: Wenn der Schwert-Handtest (Teil 2) wieder „weit weg von gut“ ergibt und der Grund im Kampf-Ablauf liegt (Treffer, Kombo, Lock-on), nicht in den Clips. Dann eine zweiwöchige Probe in einem Prüfprojekt (nicht in Ash), mit der Frage, ob ACF neben ESRPG laufen kann oder nur statt dessen.

## 5. Direkte Verwendung, nach Kapiteln

| Kapitel (Roadmap) | Paket | Was |
|---|---|---|
| 2 Schwert | BCD Schwert V2/V3 | Kombos und Treffer als Alternative zu 9CG, erst Filmstreifen-Sichtung |
| 2 Schwert | Survival RPG Anim Set | 8 Schwert-Angriffe, 2 Stehen (UE5-Skelett, kein Umrechner nötig) |
| 4 Werkzeuge Teil 2 | Fishing System + Survival RPG (Angeln 5) | Angel als Werkzeug, Clips Werfen/Warten/Aufnehmen |
| 7 Ausdauer/müde | Survival RPG (Lagerfeuer 6) | Sitzen am Feuer |
| 9 Klettern | Survival RPG (Leiter, Kante, Hängen), Combat Game Sample (Leiter), Open World (Schwimmen) | Vorlagen neben GASP-Traversal |
| 10 Gegner-KI | Bossy Enemy, Enemy Warrior | Bandit und Boss, über `RTG_AshAuto_Fight_To_MH` |
| offen „altes Bett“ | ROG Modular Medieval Beds | Bett zusammensetzen, `BP_AshBed` |
| offen „Äste“ | Medieval Storage Props (Branch01–04, FireWood01–06) | nur wenn die Qualität reicht |
| Wetter am Schluss | Ultra Dynamic Sky 9.7 | gegen Dynamic Volumetric Sky abwägen |
| Tal am Schluss | Sensei Terrain | Landschafts-Werkzeug |

Vor jedem Einbau: Herkunft und Lizenz in `reference/lager-lizenzen.md` eintragen (Regel: Platzhalter erlaubt, vor Release ersetzen, falls kein Nachweis). Nichts aus dem Download-Ordner direkt nach `Ash/Content`, sondern über das Lager `G:/AshLager`.

## 6. Offen (S7even)
- Neustart: bei Ash bleiben (Empfehlung) oder ACF-Probe nach dem Schwert-Handtest einplanen?
- Welche der direkten Verwendungen zuerst: Bett (klein, fertig in einer Sitzung), BCD-Sichtung (Schwert-Kapitel) oder Bandit/Boss-Clips?
- Herkunft der Pakete vom 22./23.10. für die Lizenzliste nennen (Fab-Bibliothek oder anderswo).
- Download-Ordner aufräumen: Zips neben entpackten Ordnern (ACF, Open World, MPSurvival, RPG AIO, UMSE, Moore: rund 38 GB doppelt), drei gleiche Konzept-Kopien, drei gleiche EBS-PDFs. Löschen nur auf Ja.
