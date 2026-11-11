# Fragerunde zum Konzept V1 – Protokoll

Stand: 2026-09-28. Grundlage: `docs/archiv/vor-umps/analysis/2026-09-28-konzept-v1-ist-soll-analyse.md`.
Eine Frage pro Nachricht; Antworten werden hier festgehalten. Abkürzung „C.x“ = Konflikt aus Abschnitt C der Analyse.

## Block 1 – Konflikte (Abschnitt C)

| Nr. | Thema | Antwort |
|---|---|---|
| 1.1 | Fortschrittsmodell (C.1) | **Fertigkeitsstufen durch Nutzung.** Eigene Erfahrung je Fertigkeit, feste Vorteile pro Stufe, Bücher/Lehrer geben Fertigkeits-Erfahrung, keine freien Punkte. ESRPG-Level bleibt versteckt auf 1. Spike vorab. |
| 1.2 | Welt-Mana (C.3) | **Umdeutung der Manaleiste.** Leiste = aufgenommenes Welt-Mana; Regeneration = f(Regions-Mana); Zauber ziehen vom Regionswert ab und erhöhen die Aufmerksamkeit. Regionswert nur über Mana-Wahrnehmung sichtbar. |
| 1.3 | Koop-Zahl (C.7) | **4 im Slice, Systeme für 8.** Listen-Server über Steam; Dedicated Server P2. |
| 1.4 | Statik/Terraforming (C.9) | **Jetzt streichen, P2 prüfen.** Bau-Grenzen aus ESRPG; Statik und begrenztes Terraforming bleiben als offener Punkt für nach V1. |
| 1.5 | Zeitplan (C.13) | **20–26 Wochen bei 10 h/Woche**, Zwischenstand „Spielschleife“ nach ~8 Wochen, weiterhin wöchentlich spielbar. |
| 1.6 | Abstimmung (C.11) | **Einstimmig, sonst bleibt die Entscheidung offen** (Dialog wiederholbar). Kein Host-Stichentscheid. |
| 1.7 | Völker (C.10) | **Nur Menschen spielbar in V1.** Andere Völker nur als NPCs. Volkswahl nach V1; `DA_AshRace` trotzdem als Datenstruktur vorsehen, damit es später nur Daten ist. |
| 1.8 | Jahreszeiten (C.6) | **Nur als Variable im Slice** (Wettermanager kennt Tageszähler/Jahreszeit ab Tag 1; Slice spielt im Herbst). Optik und Wechsel in P1. |
| 1.9 | Kampfhärte (C.2) | **Weicher: 5–6 Treffer** bis zum Tod auf „Normal“ (Spieler und normale Gegner). Soulslike-Elemente (Ausdauer, Dodge, Parry) bleiben, aber mehr Fehlertoleranz. Härtere Stufen später über Schwierigkeitsgrad. |
| 1.10 | Lore/Respawn (C.4/C.5) | Meine Lore-Vorschläge vom 28.09. sind verworfen (nur Regions-Zustands-Mechanik bleibt). **Respawn ohne Lore-Erklärung**, reine Spielmechanik (Bett/Siedlung, Teil der Ausrüstung im Grab). |
| 1.11 | Regionen erschließen (C.8) | **Gefahr + Vorbereitung, keine Tore.** Alle Regionen offen; nur Story-Orte innerhalb können versiegelt sein. |
| 1.12 | Bereinigungen (C.14) | Einzeln besprochen, siehe 1.12a–g. |
| 1.12a | Skills Firearms/Blunderbuss | **Aus DT_Skills entfernen** (Zeilen raus, Export bleibt als Referenz). |
| 1.12b | Magie-Items | **Teleportation raus; Essen/Wasser erschaffen behalten** als seltene, teure Naturmagie (hoher Mana-Entzug). |
| 1.12c | Flächenzauber Meteor/Armageddon | **Als „starke Magie“ behalten**: nur über Artefakte/Ruinen erlernbar, hoher Regions-Entzug, Erschöpfung, Aufmerksamkeit. Im Slice nicht erlernbar. |
| 1.12d | First Person | **Ruhige Kamera zuerst** (Kameratabelle, SpringArm 0, Plan Task 8). Nach dem Spielen ggf. Kopf-Kamera (Kingdom-Come-Gefühl) nachrüsten; Umschaltlogik bleibt gleich. |
| 1.12e | Spike-Ordner | **Nur `Demo_WP.ini` löschen** (Überbleibsel des WP-Kommandlets; kein Verstoß gegen README:48, nur gegen die weite Fassung im Content-Vorschlag). Demo_WP bleibt lokale Testkarte. |
| 1.12f | ServerDefaultMap | **Auf `L_AshValley` setzen.** |
| 1.12g | Virtual Shadow Maps | **In Task 6 einschalten und FPS messen** (Ziel 60 FPS 1440p); bleibt an, wenn die Zahl hält. |

## Block 2 – Konzept verstehen (umsetzungsrelevant)

| Nr. | Thema | Antwort |
|---|---|---|
| 2.1 | Weltgröße / Regionen | **Jede Region = eigener Arbeitsblock, ein General (Boss) pro Region.** Nutzer will „ein paar mehr“ Regionen als 3, Anzahl unsicher – **zu prüfen**: Weltbau-Tempo nach der ersten Region messen, dann Anzahl festlegen. Größe pro Region ~2×2 km als Arbeitsannahme. |
| 2.2 | Release-Strategie | **Erst Slice-Test mit Freunden, dann entscheiden** (Early Access vs. Vollrelease). Region-Anzahl bleibt bis dahin offen. |
| 2.3 | Anzahl Siegel | **Ein Siegel pro Region.** Bauvorlage pro Region-Block: Siegel + General + Artefakt. |
| 2.4 | Fertigkeiten-Liste | **7:** Nahkampf, Fernkampf, Überleben, Handwerk, Schmieden, Heilkunde, Schleichen. Slice: die ersten vier. |
| 2.5 | Zauber-Umfang | **6–9 Zauber, 2–3 pro Schule** (Elementar / Heil-Schutz / Natur), dazu Mana-Sicht. Meteor/Armageddon als starke Magie. Slice: Mana-Sicht + 1 Zauber. |
| 2.6 | Survival-Härte | **Schwächen, dann langsam Schaden.** Unter Schwellen Abzüge (Ausdauer-Regeneration, Tempo, Fertigkeiten); bei null langsamer Lebensverlust (Minuten). |
| 2.7 | Verletzungen | **3 Status-Effekte ohne echte Zonen:** Blutung (Verband), Wunde (−Max-Leben, Salbe + Zeit), Bruch (langsamer, Schiene + Ruhe). Heilkunde verkürzt. Slice: nur Blutung. |
| 2.8 | Kleidung/Rüstung | **Zwei Schichten: Kleidung (Isolation, Gewicht) + Rüstung (Schutz, Zustand, Beweglichkeit).** Slice: eine Schicht mit Isolation; zweite Schicht in P1. |
| 2.9 | Inventar-Grenzen | **Gewicht + Slots, kein Volumen.** Rucksack = mehr Slots, Köcher = Pfeil-Slots. |
| 2.10 | Camping | **Lagerfeuer + Schlafrolle als tragbare Items.** Schlafrolle: Schlafen/Speichern in der Wildnis, schlechte Schlafqualität, keine Respawn-Bindung. |
| 2.11 | Bewohner-Permadeath | **Normale Bewohner können dauerhaft sterben; Story-Bewohner werden nur bewusstlos.** |
| 2.12 | Hauptbasis / Ordenssitz | **Zwei Orte:** eigene Siedlung frei wählbar (ESRPG-Bauen); Ordenssitz = feste Ruine mit Ausbau-Stufen (Upgrade-Objekte, Data Layers) und eigenen Funktionen. |
| 2.13 | Ruf im Koop | **Ruf gilt für die Gruppe** (pro Fraktion + Sympathie pro wichtigem NPC), gespeichert im Weltzustand. |
| 2.14 | Schwierigkeitsgrade | **Slice nur Normal; P1 Leicht/Normal/Schwer als Multiplikatoren (Host wählt beim Welt-Erstellen); Hardcore P2.** |
| 2.15 | Titel „Ash“ | **Nur Arbeitstitel, ohne Bedeutung.** Steam-Titel später; Verderbnis-Optik frei wählbar. |
| 2.16 | Kapitel = Region? | **Später entscheiden** (nach dem Slice, wenn die Region-Anzahl klar ist). |

## Block 3 – Slice konkret

| Nr. | Thema | Antwort |
|---|---|---|
| 3.1 | Questkette | **Acht Schritte wie in Analyse F, so bauen.** |
| 3.2 | Abstimmung im Slice | Inhalt frei, Bedingung: **einfach zu programmieren**. Arbeitswahl: **Banditenführer töten oder laufen lassen** (Dialog → Quest-Flag → bedingter Spawn als Informant am Kreaturenlager). Auftraggeber-Begleitung wäre am aufwändigsten (Begleiter-KI im Kampf). |
| 3.3 | General (Boss) | **Skeleton Knight Modular, groß** (Fab ✅). Humanoides Rig, ESRPG-/Close-Combat-Animationen, Phase 2 = Rüstung bricht/Waffe wechselt. |
| 3.4 | Alte Kreaturen | **Skelett-Wache (kleine Skeleton-Knight-Variante) + Quadruped-Fantasy-Kreatur** als Jagdtier. |
| 3.5 | Erster Zauber | **Heilung** (ESRPG-Healing), zieht sichtbar Region-Mana. |
| 3.6 | Waffen im Slice | **Vier: Schwert (+Schild), Axt, Speer, Bogen.** Dolch erst mit Schleichen (P1). |
| 3.7 | Schild | **Kombiniertes Item „Schwert & Schild“** im Slice; echter Offhand-Slot in P1. |
| 3.8 | Dorf-NPCs | **Vier: Händler, Wirt, Heiler, Auftraggeber.** ESRPG-Dialoge, MetaHuman-Optik, feste Plätze (kein Tagesablauf im Slice). |
| 3.9 | Region-Aufbau | **Wie vorgeschlagen:** MGE-Dorf = Dorf; Wald per PCG (Megascans/ProceduralBiomes); Banditenlager + verlassene Siedlung aus MGE/Medieval Village; Ruine = Medieval Dungeon als Level Instance; Siegel in der Ruine. ~1,5×1,5 km. |
| 3.10 | Vision | **Level Sequence 30–45 s** mit Post-Process-Effekten, 2–3 Standbildern des alten Kampfs, Text-Fragmenten; im Koop für alle gleich. |

## Block 4 – Wiederverwendung (Laufwerke, GitHub, Fab)

| Nr. | Thema | Antwort |
|---|---|---|
| 4.1 | Grundregel | **Fab zuerst, Laufwerke nur als Ausnahme.** Alles aus der Fab-Bibliothek frisch für 5.8 laden. Von Laufwerken/Repos nur eigene Arbeit und Pakete, die es in Fab nicht gibt UND deren Lizenz belegt ist. Ohne Beleg = Platzhalter. |
| 4.2 | Lizenzklärung | **`fab_library.json` per Browser-Konsole** (Anleitung: `docs/unreal-direct-access-research.md` §4.2), Datei nach `docs/fab-library/`. Claude gleicht dann Lizenztypen mit den Laufwerks-Paketen ab. |
| 4.3 | Himmel/Wetter | **MGE `BP_TimeOfDay` als Optik-Basis + eigener `BP_AshWeatherManager`** (server-autoritativ, Wetterzustände aus MGE/M5-Niagara, Jahreszeit-Variable). Dynamic Volumetric Sky erst in P1 prüfen. |
| 4.4 | Wald/Landschaft | **MGE-Fichten (PN_interactiveSpruceForest) + Megascans Trees / MAE Oak per PCG.** ProceduralBiomes nur bei sauberer 5.8-Migration; kein Brushify. |
| 4.5 | Bauteile | **ESRPG-Holz/Stein-Set mit realistischen Materialien (Megascans) im Slice; P1 Erweiterung (Palisade, Tor, Turm, Vorlagen) aus Modular Building Set / Medieval Houses als neue Tabellenzeilen.** AAlpha nur bei belegter Lizenz. |
| 4.6 | Tiere | **Animal Variety Pack + ESRPG-Tiere**; Inhalt des Fab-Pakets beim Import prüfen (Wolf/Hirsch/Wildschwein), sonst Quadruped Fantasy Creatures als Ersatz. Animal_pack_ultra nur bei ✅. **Ggf. später ein realistisches Tierpaket kaufen.** |
| 4.7 | Animationen | **Fab-✅-Pakete** (Close Combat Animset, Combat Magic, Third Person Archery, MCO Mocap Basics, GASP) frisch laden, per IK-Retargeter auf MetaHuman. **WeTransfer-Sets (Sword & Shield, Traversal …) nur, wenn die Lizenzprüfung (4.2) sie als gekauft ausweist.** |
| 4.8 | Requisiten | **MGE-Requisiten + Fab (Medieval Village/Castle/Dungeon).** `0_Import/Ship` (Repo Fantasy, 901 Meshes) nur bei belegter Herkunft; Paketname vom Nutzer offen. |
| 4.9 | VFX | **Fab-✅ (Mega Magic, M5, Realistic Starter, Footstep VFX) + eigene Niagara-Systeme aus Scar001, soweit selbst gebaut** (Nutzer benennt, was eigene Arbeit ist). |
| 4.10 | Audio | **MGE-Musikmanager + Sound Phenomenon Fantasy Orchestra + ESRPG-Sounds (tropische tauschen) + Surface Footstep System; MetaSounds, kein FMOD.** AAlpha-Sounds nur nach Lizenzprüfung. |
| 4.11 | MetaHumans | **Neu im 5.8-Creator erstellen** (2 Spieler-Presets + 4 NPCs, per MCP). „Ash“/„Kevin“ nur Referenz. |
| 4.12 | Farming | **ESRPG-Farming erweitern** (Pflanzen als Tabellenzeilen, Jahreszeit-Faktor, Meshes aus Fab/MGE). Kein Ultimate Farming, kein PlayerFarmingSystem. |
| 4.13 | Reittiere (P1) | **Horse Starter Kit (Fab) + ESRPG-Container am Tier** für Futter/Satteltaschen; P1-Spike zu MetaHuman-Reiter und Replikation. |
| 4.14 | Eigene alte Arbeit | **Scan erledigt (28.09.).** Echte eigene Arbeit: Karten `NewWorld` (RPG_Survival, braucht Brushify-LayerInfos ❌), `TheIsland`/`NewMap` (AS_Studios, WP, an UMSP/AAlpha gebunden); ~43 selbst gerenderte Item-Icons (AS_Studios `AAlpha/Meshes/Icons`, ASS_Survival `Alpha/Meshes/Icons`); AS-Studios-Branding (Logo, Splash, Intro); MetaSounds `MS_Bow_Shoot`, `MS_SwordHit` (ASS_Survival); Kleinkram (`BP_AS_WaterPlane`, `BP_DrinkingVolume`, RenderTarget-UI). An Vorlagen gebundene Blueprints nur als Referenz. **Korrekturen zum Inventar:** `0_Alpha/NS_Rain`/`NS_Snow` = Kopien aus ProceduralBiomes; ESRPG-„umgezielte Animationen“ = Hersteller-Patches; **Scar001 enthält keine eigenen Niagara-Systeme** (Aufgabe entfällt). Unklar bleiben: `0_Import/Ship` (Fantasy), `Content/Armor` (ASS_Survival), Bogen-Mesh/-Animationen und Baumrinden in `0_Alpha`, Sketchfab/gltf-Downloads (Quiver, Arrow, Zombie). |
| 4.16 | Lizenz-Regel (Zusatz) | **Unsichere Lizenzen dürfen in der Entwicklung als Platzhalter dienen, müssen aber vor dem Release ersetzt sein.** Jeder Platzhalter wird im Asset-Inventar mit ❓/⚠️ geführt; Release-Checkliste prüft die Liste. |
| 4.17 | Zusatzaufgabe (28.09.) | Fab-Bibliothek erneut auf Neuerungen und Konzept-Relevanz durchsuchen; Laufwerke und Repos auf Neuerungen/Lücken; Herkunft `0_Import/Ship` per Importpfad-Stichprobe. Ergebnisse: siehe 4.17a–c. |
| 4.17a | Repos (erledigt) | **Keine Neuerungen** außer `S7even86/Ash` (main = `d9a538f`, Branch `phase0-fundament` = `359ff6cc`). Nicht im Inventar: `S7even86/ATLAS` (Python-KI-Assistent, nicht spielbezogen) und `fischkopf1290/ue5` (leer, **öffentlich** → privat stellen/löschen). **`0_Import/Ship`:** kein einzelnes Pack, sondern ~15 kleine Prop-Packs eines nicht namentlich belegbaren Anbieters (Importpfade `Baskic`, `milos`, `Filip`, `pc`, `Agnieszka`, 2022–2023); keiner der Pack-Namen in der Fab-Bibliothek → **ohne Kaufnachweis nicht verwenden** (evtl. anderes Epic-Konto). **`Content/Armor`:** aus „UE5 RPG Tutorial Series – Resources“ (`armor.fbx`, 2023-09) → Tutorial-Ressource, Lizenz ungeklärt, nicht verwenden. |
| 4.17b | Fab (erledigt) | Neue CSVs `docs/fab-library/*_2026-09-28.csv` (532 Titel statt „575“ – Legacy+Fab-Doppelzeilen zusammengeführt). **Keine neuen Käufe seit 27.09.**, aber 134 Titel zeigen jetzt UE 5.8 (Format-Items im Cache): u. a. ESRPG V5, EBS V10, Easy Quests, Ultimate Farming, Dynamic Volumetric Sky, Horse Starter Kit, World Director NPC PRO, Mega Magic VFX, Medieval Houses Vol 2, Procedural Biomes, Third Person Archery. **Nicht 5.8:** `Weather System` (nur 4.27 → streichen), Dialogue Tree 5.4, MoveIt 5.3, Close Combat Animset 5.6, MAE Oak 5.7, MGE 5.3 (läuft trotzdem). **GASP (`Game Animation Sample`) ist NICHT in der Bibliothek** → auf Fab kostenlos beziehen. **Übersehene, sofort 5.8-taugliche Pakete:** Modular Lost Ruins Kit, Modular Medieval Town with Interior, Modular Old Town, Ithris Cemetery, Gothic Cathedral, Watermills, Countryside Windmills & Barns, Soul: Cave, Slay Animation Sample (Schwertkampf), Crowd Simulation System Pro, Defender Dialogue System, Did it hit (Trace), Dodge It Component (?), Line Of Sight (Schleichen), Luos's Eight elements, Blink and Dash VFX, Free Fantasy Weapon Sample Pack, ROG Medieval Robes, Clouds & Skies, Good SKY, Stats & Achievements Integration. **≤ 5.4, migrierbar:** Project-Nature-Serie (20 Pakete nordische Vegetation), Harrington-Lab-Sumpf (11), Quixel-Waldpakete, Craft Resources Icons. **Lücken:** kein Fantasy-HUD/Icon-Kit, keine Mittelalter-SFX, keine MetaHuman-Kleidung/Grooms, kein Sessions-Plugin, kein Schwert-&-Schild-/Parier-Animset, kein Bootsfahr-System. Lizenztyp nicht im Cache → Weg 4.2 bleibt nötig. |
| 4.17c | Laufwerke (erledigt) | **Keine neuen Asset-Pakete seit 27.09.** (nur Fab-Downloads UMSP V6/ESRPG V5 und die Engine). **Im Inventar fehlten:** SoulCave, AnimalVarietyPack (Krähe, Hirsch, Fuchs, Schwein, Wolf; in `The_Island`), PN_interactiveSpruceForest (in MGE), Infinity-Blade-Teile (IceLands, GrassLands, Weapons, Effects), GoodSky, Hyper Mineable Rocks v2 / Equipment Manager v2 (F:), ESRPG-Undead-Paket (E:), Mobility Basic MoCap, Fight Animations Pack, 105 Zombie Animations, Character Interaction, MovementAnimsetPro, WP-Heightmap-Kacheln, Moore's RPG Template (7z), ~30 Archive. **Saubere Lizenz belegt:** `base_bow` und `stone_cutting_tool` (CC-BY 4.0), `UE5Landscape_v2` (Unreal Sensei, kommerziell ok), Fab-Downloads. Pfadfehler: `I:\RPG_Tutorial_Series` → `I:\Templates\RPG_Tutorial_Series_Git\…`. Launcher-Format (`data/manifest`) ist kein Besitznachweis (liegt neben game-asset.info-`.url`). |
| 4.15 | Fab-Alternativen zu ESRPG-Teilsystemen | **ESRPG zuerst; Fab-Alternative (Easy Quests, Dialogue Tree, World Director, EBS V10 …) nur nach Spike ≤ 1 Tag mit Entscheidungsdokument.** |

## Block 5 – Content-Struktur (Nachtrag, war seit 28.09. offen)

| Nr. | Thema | Antwort |
|---|---|---|
| 5.1 | Eigene Inhalte unter `Content/Ash/` | **Variante C (Mischform):** Core/, Systems/<System>/ (Survival, Combat, Magic, Quests, Camera, neu: WorldState, Seals, Skills, Settlement, Weather), Characters/ (Player, MetaHumans, Enemies, NPCs, Animations), Items/, World/ (Maps, Regions), UI/, Shared/, Dev/. |
| 5.2 | Gekaufte Pakete | **Option 2: `Content/Vendor/` für alles Fremde** (MGE-Ordner einmalig per Editor-Move nach `Vendor/MedievalGameEnvironment/`, künftige Fab-Pakete ebenfalls). ESRPG bleibt unter `Content/EasySurvivalRPG/` (feste Pfade), `MetaHumans/` bleibt im Wurzel. |
| 5.3 | `Ash/Dev/Spike` | Lokal behalten (siehe 1.12e), nicht im Repo. |
| 5.4 | Weitere Wünsche | **Keine.** Sounds/Musik unter `Shared/Audio`, String Tables unter `Core/Localization`. Regeln 1–5 des Vorschlags gelten. |

## Aufgaben für den Nutzer (aus den Antworten)

- [x] **Fab-Bibliothek exportieren** (4.2) – erledigt 28.09., Abgleich in `docs/reference/asset-inventory.md` §9 „Lizenzabgleich“. ~~Anleitung:~~: auf https://www.fab.com/library anmelden → F12 → Konsole → Schnipsel aus `docs/unreal-direct-access-research.md` §4.2 einfügen → Enter → heruntergeladene `fab_library.json` nach `G:\Game\docs\fab-library\` legen → Bescheid sagen.
- [ ] **Herkunft von `0_Import/Ship`** (Repo S7even86/Fantasy, 4.8): Paketname nennen, falls bekannt – sonst bleibt der Ordner unbenutzt.
- ~~Scar001-Effekte benennen~~ – entfällt: der Scan fand dort keine eigenen Niagara-Systeme (alle aus sA_Megapack, M5, Realistic Starter, Surface Footstep).
