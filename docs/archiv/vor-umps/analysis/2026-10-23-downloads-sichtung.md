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
GASP-Sandbox mit Nahkampf: Lock-on-Komponente, Eingabepuffer, Trefferreaktion, Hinrichtungs-Manager, Kollisions-Manager, Doppelwaffen, Leiter-Klettern, Gruppen-KI mit Blockfreigabe, Blut-Decals, Kamerastoß. Repliziert. Genau die Liste aus dem [Kampf-Wumms-Plan](../../../superpowers/plans/2026-10-13-kampf-wumms.md). Thema neutral. Nur 5.5, Übertrag auf 5.8 ungeprüft.

### BCD All Animations Bundle 5.2
Acht Pakete (Katana V2/V3, Katana Combat, Speer, Schwert, Schwert V2/V3, Zwillingsschwert), jeder Clip als IP und RM. Schwert V3: Kombos A–F mit Teilschritten, Sprungangriff, Stehen, Gehen und Laufen in 8 Richtungen; Schwert V2 zusätzlich Treffer in vier Richtungen und groß/klein. Kein Block, kein Ausweichen. UE4-Skelett, Umrechner `RTG_AshAuto_Fight_To_MH` vorhanden. Am 13.10. schon vorgemerkt („BCD-Bundle: später fürs Kampf-Kapitel“). Sichtung wie bei Kubold mit `Tools/archiv-altes-ash/lager_pose_bilder.py` (Filmstreifen) möglich.

### Survival RPG Anim Set 5.1 (MotionCapify)
UE5-Skelett. Bogen 21, Schwert 8 Angriffe + 2 Stehen + Gehen/Seitwärts, Pferd 14, Angeln 5 (Start, Werfen 2, Warten, Aufnehmen), Lagerfeuer 6 (Sitzen), Leiter 6, Kante 5, Hängen 5, Abseilen 17, Seilrutsche 8, Schwimmen 4, Rolle 4, Boot und Floß. War Kandidat 3 der [Fab-Prüfung vom 11.10.](../../../reference/fab-animationspakete-2026-10-11.md).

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

---

## Nachtrag 27.10.2026: Gesamtkatalog und Neuzugänge vom 24.–26.10.

> Chat „Import Lager“. Wieder nur lesend: Zip-Inhaltsverzeichnisse und Ordner ausgezählt, nichts entpackt, nichts ins Lager oder nach Ash kopiert. Bei Paaren aus Zip und entpacktem Ordner wurde nur eine Seite gelesen. Der Ordner wuchs von rund 80 auf **174 GB**, davon 142 GB in `Neuer Ordner`.

### 7. Katalog nach Kategorien (alles im Download-Ordner)

**Legende Stand:** **Lager** = schon in `G:/AshLager` (meist mit Zeile in `reference/lager-lizenzen.md`), **Ash** = schon im Projekt, **neu** = noch nirgends verzeichnet.

| Kategorie | Paket | Engine | Größe | Stand |
|---|---|---|---|---|
| Kleidung/Rüstung | Armor Pack 2 – Fantasy RPG | 4.27 | 1,6 GB | Lager 25.10., ✅ Fab |
| Kleidung/Rüstung | Asian Armour | 5.3 | 2,3 GB | Lager 25.10., ✅ Fab |
| Kleidung/Rüstung | Cultist | 5.4 | 1,6 GB | Lager 25.10. |
| Kleidung/Rüstung | Modular Rogue – MetaHuman | 5.5 | 1,8 GB | Lager 25.10. |
| Kleidung/Rüstung | ROG Accessories and Robes / ROG Armor and Cloth | 5.3 / 5.0 | 6,5 + 8,6 GB | Lager (Armor_Cloth voll seit 25.10.), Ash: Spielerkleidung |
| Kleidung/Rüstung | `assets/` (Sketchfab: Gambeson, Kettenhaube, Mäntel, Helm, Hauben) | – | 0,85 GB | Sichtung 07.10., Auswahl offen |
| Kleidung/Rüstung | `assets/4-piece-leather-armor-metahuman-rigged` (vierteilige Lederrüstung, schon auf MetaHuman geriggt, 1 FBX, 17 MB) | – | klein | bekannt (Sketchfab-Auswahl 07.10. Nr. 9, Korrektur 28.10.) |
| Kleidung/Rüstung | **`assets/womens-1-costume-from-a-traditional-engraving`** (Bluse, Rock, Schürze, 41 MB) | – | klein | **neu**, Kandidat für den Frau-Entwurf |
| Figuren/Gegner | **Cursed Legion Pack** (IronSpear: Dark Paladin, Dark Angel, Cursed Knight, Berserker, Old Knight, 39 Animationen, UE5-Mannequin) | 5.5 | 2,5 GB | **neu** |
| Figuren/Gegner | Charakter-Hilfe `arm-for-tattoo.zip` (Arm-Modell + Tattoo-Textur) | – | 16 MB | **neu** |
| Tiere | **Farm Animals Pack** (Kuh, Schaf, Ziege, Schwein, Huhn, je 12–43 Animationen) | 4.27 | 1,2 GB | **neu** |
| Tiere | **Critters Vol. 2 – Crows & Seagulls** (Krähen 9, Möwen 3, Vertex-Animation, sehr billig) | 5.3 | 0,18 GB | **neu** |
| Waffen | Medieval Armory (22 Schwerter, Stangenwaffen, Schilde) | 4.27 | 1,1 GB | Lager 25.10., ✅ Fab |
| Waffen | **Generic Medieval Melee Pack** (29 Waffenarten, dazu `Tools`, `Farming`, `Throwing`, 20 Schilde) | 4.27 | 0,7 GB | **neu** |
| Waffen | **FPS Medieval Weapons – Ultimate Pack** (30 Modelle: Äxte, Schwerter, Sax, Messer, Hellebarden, Schilde) | 4.27 | 2,2 GB | **neu** |
| Waffen | `sword_08.zip`, `wooden-sword.zip` | – | klein | bekannt |
| Requisiten | Blacksmith Props – Forge | 5.0 | 2,1 GB | Lager 25.10. |
| Requisiten | **Medieval Vol. 6 – Food and Feast** (Käselaibe, Brot, Schüsseln, Krüge, Kochstelle, Topf-Gestell, Fässer, Kisten) | 4.27 | 0,56 GB | **neu** |
| Requisiten | Medieval Storage Props, ROG Medieval Beds | 4.17 / 4.27 | 0,6 + 0,4 GB | Sichtung 23.10., Betten in Ash |
| Bauen | House Forge – Modular House Building Kit (4 Materialstufen, 13 Häuser, 242 Wikinger-Requisiten) | 5.8 | 5,2 GB | Lager 26.10. |
| Animationen | Combat Master, BCD, Survival RPG Anim Set, Bossy Enemy, Enemy Warrior, Free100, Motifect (2), `animations.zip` (1.879 FBX), `run_like_hell_v1.fbx` | div. | ~8 GB | alle im Lager |
| Systeme | Fishing System | 5.2 | 0,37 GB | Lager |
| Systeme/Vorlagen | ACF Ultimate 4.5, Moore's RPG, UMSE, Combat Game Sample, Massive RPG, RPG AIO, MPSurvival, Ultimate Open World | div. | ~70 GB | Sichtung 23.10.: Referenz |
| Welt/Wasser | **Oceanology Legacy 5.9.0** (Galidar, Meer mit Wellen, für 5.8 vorkompiliert) | 5.7 + 5.8 | 32,9 GB (dreifach) | **neu** |
| Welt/Wasser | **Riverology 2.3.0** (Galidar, Flüsse, für 5.8 vorkompiliert) | 5.7 + 5.8 | 22,3 GB (dreifach) | **neu** |
| Welt/Gelände | **Voxel Plugin Pro Legacy** (4 Fassungen 5.6–5.8, grabbares Gelände) | 5.6–5.8 | 2,6 GB | **neu** |
| Welt/Gelände | Sensei Terrain EA | 5.8 | 0,1 GB | Sichtung 23.10. |
| Himmel | Ultra Dynamic Sky 9.7 | 5.5 | 0,4 GB | **in Benutzung** (Kapitel 12 liest das Zip direkt aus `Neuer Ordner/Ok`) |
| Unterlagen | ESRPG v4/v5, EBS v10 (3×), ASH_Konzept_V1 (3×), Handoff-Notizen, `fab_library.json` (3×) | – | ~50 MB | bekannt |
| Nicht Ash | TheLastShift (Spiel, Zip + entpackt), JARVIS-Dateien, Installer (Claude, Git, Python, AnyDesk, Ubisoft, Melty, CPU-Z), Sprachmodell `de_DE-thorsten`, Serien (3 Folgen, 1,6 GB), private PDFs (Rechnungen, Anträge) | – | ~12 GB | nicht angefasst |

### 8. Neuzugänge: was sie uns bringen

| Rang | Paket | Nutzen für Ash | Kapitel | Aufwand |
|---|---|---|---|---|
| 1 | **Critters – Krähen** | Krähen über Leichen, Grab, Schlachtfeld und Ruine: billige Stimmung im Stil Crimson Desert. Vertex-Animation, also kaum Rechenlast. | Slice 11 Ruine, Tod/Grab | klein |
| 2 | **Food and Feast** | Essen als Welt-Requisite und Vorbild für Koch-Rezepte: Käse, Brot, Krüge für Wirt und Dorf, Kochstelle und Topf-Gestell fürs Lager. | Slice 12 Dorf/Wirt, Crafting | klein |
| 3 | **Generic Medieval Melee** | Breite Waffenleiter aus einer Hand (einheitlicher Stil), dazu Werkzeuge und Feldgeräte. Prüfen, ob `Tools`/`Farming` zu Werkzeuge Teil 2 passen (Schaufel, Feldhacke). | 4 Werkzeuge Teil 2, Waffen später | mittel, erst Bildsichtung |
| 4 | **Farm Animals** | Nutztiere fürs Dorf (Leben in der Welt) und als Jagd- oder Fleischquelle. Tierhaltung selbst steht erst in Phase 3. | Slice 12 Dorf, Phase 3 | mittel (4.27, eigene Skelette) |
| 5 | **Cursed Legion – Old Knight** | Nur der „Old Knight“ passt zum glaubwürdigen Stil: Kandidat für den General in der Ruine. Dark Angel/Paladin sind zu fantastisch. | Slice 11 Boss | mittel |
| 6 | **Riverology** | Flüsse fürs neue Tal. Erst beim Talbau am Schluss, gegen das vorhandene Wasser-System auf Epics Water-Plugin abwägen. | Tal am Schluss | groß |
| 7 | **FPS Medieval Weapons** | Hochauflösende Einzelwaffen, aber Überschneidung mit Medieval Armory. Nur, wenn Armory optisch nicht reicht. | später | – |
| – | **Oceanology** | Ash hat kein Meer im Slice. Nur nötig, falls Küste oder Boote (Phase 3) kommen. | Phase 3 | – |
| – | **Voxel Plugin Pro** | Grabbares Gelände passt nicht zu Ash (ESRPG-Abbau, feste Welt), kostet Leistung. Weglassen. | – | – |
| – | `arm-for-tattoo` | Vorlage, falls die Charakter-Erstellung Tattoos bekommt. | 11 Charakter | klein |

**Herkunft:** Keines der neuen Pakete steht im Fab-Export vom 02.10. (Käufe danach fehlen dort zwangsläufig). Im Cursed Legion Pack liegen fünf Verknüpfungen „Asset Freaks.url“, ein Hinweis auf eine Weitergabe-Seite. Nach der Regel (Platzhalter erlaubt, Herkunft eintragen, vor Release ersetzen) bei der Lager-Aufnahme als ❓ führen.

### 9. Platz: doppelt oder überflüssig (rund 100 GB)

| Was | GB | Hinweis |
|---|---|---|
| Oceanology und Riverology: äußeres Zip enthält genau die beiden inneren Zips, die daneben liegen | 27,5 | reine Dublette |
| Oceanology und Riverology: Fassung 5.7 (Ash läuft auf 5.8) | 14,7 | nicht nötig |
| Zip neben entpacktem Ordner: Moore, UMSE, Combat Game Sample, Massive RPG, BCD, Combat Master, Food and Feast, beide Waffen-Pakete, TheLastShift, `files` | ~45 | eine Seite reicht |
| Gleiche Kopien: Konzept 3×, EBS-PDF 3×, `fab_library.json` 3× (zwei gleich), Kindergeld-PDF 2×, `download.pdf` 2× | <0,1 | Ordnung |
| Voxel Plugin: drei ältere Fassungen im Zip | ~0,8 | nur wenn Voxel bleibt |

**Nicht löschen:** das UDS-Zip (Kapitel 12 liest es) und die Zips der Pakete ohne Fab-Nachweis, die schon im Lager liegen. Das Lager hat keine Sicherung, und am 04.10. mussten kaputte Pakete neu geholt werden. Bei Fab-Käufen geht das über den Launcher, bei Platten-Paketen ist das Zip die einzige Quelle. Besser auf eine Archiv-Platte verschieben als löschen.

### 10. Offen (S7even)
- ~~Krähen und Food and Feast ins Lager~~ erledigt 27.10. (S7even: „Ja“), siehe `reference/vendor-migrationen.md`. Generic Melee und Farm Animals erst nach Bildsichtung.
- Herkunft der Neuzugänge für die Lizenzliste nennen (Fab-Kauf oder anderswo).
- Aufräumen: S7even hat am 24.10. entschieden, dass der Ordner bleibt, wie er ist. Abschnitt 9 ist nur ein Angebot für den Fall, dass der Platz knapp wird. Nichts ohne Ja.

---

## Nachtrag 28.10.2026: Neuzugänge vom 27./28.10.

> Chat „Import Lager“. Lesend wie zuvor (Zip-/RAR-Verzeichnisse, nichts entpackt). 19 neue Einträge seit 27.10. nachmittags.

### 11. Schon erledigt (andere Chats)
Fantasy Warriors (`Warriors_Pack`), Fantasy Enemies, Medieval Weapons – Magic (`MMW_V1`), Medieval Warzone, Medieval Alchemist: alle im Lager, Zeilen in `reference/lager-lizenzen.md`. AGLS v2: bewusst nicht importiert (STAND). `Modular Rogue - Metahuman 5.5 (1).zip` ist byte-gleich mit dem Zip vom 25.10., also eine Dublette.

### 12. Neu, nach Nutzen für Ash

| Rang | Paket | Engine | Größe | Inhalt | Nutzen | Fab |
|---|---|---|---|---|---|---|
| 1 | **Medieval Wooden Fort – War Camp – Palisade – Bandit camp** (`WOODEN_FORT`) | 4.26 | 4,9 GB | Palisaden a–c mit Treppe, Spitzpfähle, Tor mit Flügeln, Wachturm, Turmwände, Leiter; Feuerstelle, Feuerkorb, Schlafrolle, Gefangenenkäfig, Flechtzaun, Holzstapel, Karren, Barrikade, Belagerungsschild, Bank, Tisch, Truhe, Schießscheibe, Fahne | Schließt die alte Lücke „keine hölzerne Palisade, keine Zelte“ (`lager-lizenzen.md` §Lücken) und den gewünschten Kauf „Medieval War Camp Kit“: Banditenlager, Palisade als Bauteil für Kapitel 6 | ❓ nicht in der Bibliothek |
| 2 | **Medieval Props Vol. 3 – Weapon Rack** und **Vol. 4 – Wooden Chests** (beide `YI_BanditCamp`) | 5.4 | je 0,65 GB | Waffenständer, **Trainingspuppe**; Truhen mit Blueprints | Trainingsraum (Puppe statt Bandit für Treffer-Tests), Truhen für Lager und Beute. Beide gemeinsam in einen Ordner aufnehmen. | ❓ |
| 3 | **Medieval Village Pack** (`MV_MedievalVillage`) | 4.27 | 4,5 GB | Zelte 01/02 (je zwei Fassungen), Sonnensegel, Trockengestell, Kochstelle, Tontöpfe und -schalen, Säcke, Körbe, Fässer, Amboss, Fahnen, Ulme, Felsen, Bodenpflanzen, Häuser-Bauteile | Zelte und Dorf-Kleinzeug in einheitlichem Stil; Dorf im Slice | ❓ |
| 4 | **ROG Creatures Wolf** (Atlant Games) | 4.27 | 0,25 GB | Wolf mit 38 Animationen: leichte und schwere Angriffe (mit Wurzelbewegung), Sprung, Treffer aus vier Richtungen (Kopf/Körper, ruhig/Kampf), Tod, Ruhen, Kratzen | Deutlich mehr Kampf-Clips als der Wolf aus Animal Variety Pack: Kapitel 10 Gegner-KI | ❓ (nur „ROG Creatures: Stickman“ in der Bibliothek) |
| 5 | **UE5 Rigged NPC Creator** (`ClothingMegaPack`) | 5.5 | 13,6 GB | 98 Kleidungsmodelle, 146 Menschen-Modelle, Mann/Frau mit eigenem Skelett `SK_Human_Skeleton` (kein MetaHuman), Fertig-Posen, Tabellen | Dorf-NPCs (Slice 12) und Kleidung. Muss per `kleidung_umbinden.py` auf MetaHuman. Erst Bildsichtung, Qualitätsregel Kleidung beachten. | ❓ |
| 6 | **Medieval Castle** (Dexsoft) | 5.0 | 5,5 GB | Burg-Karte, 134 Modelle, 55 Töne, Niagara | Tal am Schluss | ✅ seit 29.01. in der Bibliothek, **aber:** Das Zip ist ein schon geöffnetes Projekt (Absturzberichte, Autosaves, Ordner `FromOtherPacks`, `Developers/paul`) und benutzt `/Game/Medieval_Environment` wie das vorhandene Lager-Paket gleichen Namens. Besser frisch über den Launcher holen. |
| 7 | **Modular Viking Village** | 5.1 | 1,8 GB | Wikinger-Dorf, Gebäude- und Requisiten-Blueprints, Hauptkarte (Fab-Download-Format `data/Content`) | Tal am Schluss, Abgleich mit House Forge (dort schon 242 Wikinger-Requisiten) | vielleicht: „Viking Village“ von Dmitriy2604 steht in der Bibliothek, ob gleiches Paket, offen |
| 8 | **Medieval Street Pack** (RAR) | – | 5,3 GB | Straße: 121 Modelle, 13 Prefabs, Landschaft, 10 Karten | Stadt, eher nach dem Slice | ❓ |
| 9 | **Walls and Towers** (`WallsTowers`) | 4.27 | 0,64 GB | Mauern und Türme, Landschaft, Gras | Stadtmauer, nach dem Slice | ❓ |

**Empfehlung:** zuerst Wooden Fort und die beiden YI-Pakete ins Lager (klarer Nutzen, schließen Lücken), danach Village Pack und Wolf. NPC Creator erst nach einer Bildsichtung der Kleidung. Burg, Wikinger-Dorf, Straße und Mauern warten auf den Talbau am Schluss. Medieval Castle dann aus der Fab-Bibliothek holen, nicht aus dem Zip.

### 13. Offen (S7even)
- ~~Neuzugänge ins Lager~~ erledigt 28.10. (S7even: „Ja, alle zehn“, dazu Medieval Storage Props): alle außer NPC Creator im Lager, siehe `reference/vendor-migrationen.md`.
- Herkunft der ❓-Pakete für die Lizenzliste.
