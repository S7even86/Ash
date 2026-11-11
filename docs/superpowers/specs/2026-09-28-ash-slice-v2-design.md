# Ash – Vertical Slice v2 „Der verschwundene Auftraggeber“: Design-Spezifikation

> Stand: 2026-09-28 · Status: zur Abnahme · Autor: Claude mit S7even
> Grundlage: Konzept V1 (`docs/konzept/2026-09-28-ash-konzept-v1.md`), Ist/Soll-Analyse (`docs/archiv/vor-umps/analysis/2026-09-28-konzept-v1-ist-soll-analyse.md`), Fragerunde mit 47 Antworten (`docs/archiv/vor-umps/analysis/2026-09-28-fragerunde-konzept-v1.md`), Asset-Inventar §9 (`docs/reference/asset-inventory.md`), Entscheidung World Partition (`docs/decisions/0001-world-partition.md`).
> Löst ab: `2026-09-27-ash-vertical-slice-design.md`. Deren Tasks 1–5 sind erledigt, Task 6–8 des zugehörigen Plans bleiben gültig (mit den Änderungen in §10).

## 1. Ziel

**Ash** (Arbeitstitel) ist ein düsteres mittelalterliches Fantasy-Spiel mit Survival, Open World, klassischem RPG, Erkundung, Basebuilding und Sandbox; Kampf mit Soulslike-Elementen; Magie selten, aus dem Mana der Welt gewebt, mit ökologischen Folgen. Solo vollständig spielbar, Koop von Anfang an mitgedacht. PC zuerst (Steam), Konsolen später denkbar.

**Der Vertical Slice** zeigt die Identität in einer Region: Überleben + fordernder Kampf + Siegel/Mana + Koop.

**Erfolgskriterium:** 1 bis 4 Spieler spielen die Questkette (§4.9) in 2–3 Stunden über Steam durch, ohne Absturz, mit Speichern und Laden im Koop. Der Kampf fühlt sich fordernd, aber fair an. Siegel und Mana sind ohne Erklärung außerhalb des Spiels verständlich. 60 FPS in 1440p auf dem Referenzrechner.

**Zeitrahmen:** 20–26 Wochen bei mindestens 10 Stunden pro Woche. Nach etwa 8 Wochen ein Zwischenstand „Spielschleife“ (Überleben + Kampf + Bauen + Koop, 20 Minuten). Jede Woche ein spielbarer Stand.

**Release-Strategie** (Early Access vs. Vollrelease) wird nach dem Freundes-Test entschieden.

## 2. Rahmenbedingungen

| Punkt | Festlegung |
|---|---|
| Team | S7even (Editor, Assets, Landschaft, MetaHumans, Tests, Lizenzen) + Claude (Logik, Daten, Skripte, Doku, Git) |
| Engine | Unreal Engine 5.8.3, `G:\Unreal Engine\UE_5.8` |
| Basis | Easy Survival RPG V5 (Fab ✅, UE 5.8 freigegeben), Projekt `G:\Game\Ash`. Bekannte 5.8-Brüche: AI-Controller referenzieren `PawnActionsComponent`, `/Engine/EngineMeshes/Humanoid` fehlt → vor Paket 7 (Kampf/KI) prüfen, ob eine neuere ESRPG-Fassung in Fab liegt |
| Zugriff für Claude | Epics Unreal MCP + All Toolsets (Blueprint-DSL), Python Remote Execution; Editor-Sprache **Englisch** |
| Programmiersprache | Blueprints. C++ nur mit Nachweis und Entscheidungsdokument. Kein GAS (ESRPG hat ein eigenes Ability-System), keine Modular Game Features |
| ESRPG-Kern | Bleibt unter `Content/EasySurvivalRPG/` möglichst unberührt: Erweiterung über Kind-Blueprints, neue Komponenten, Tabellenzeilen. Jede Änderung an ESRPG-Assets wird in `docs/reference/esrpg-lehren.md` protokolliert (Upgrade-Sicherheit) |
| Versionierung | GitHub `S7even86/Ash` (privat), Branch `phase0-fundament`, Git LFS. Fremdinhalte, die aus Fab wiederherstellbar sind (Quixel-Dorf, 17 GB), sind nicht versioniert. Tags `week-NN`, Abschluss `slice-01`. Ein Commit pro Arbeitspaket |
| Assets | **Fab zuerst:** alles aus der Bibliothek (532 Titel, `docs/fab-library/*_2026-09-28.csv`) wird frisch für 5.8 geladen. Von Laufwerken/Repos nur eigene Arbeit und Pakete mit belegter Lizenz. **Unsichere Lizenzen (❓/⚠️) dürfen als Platzhalter dienen, müssen aber vor dem Release ersetzt sein** – das Inventar führt sie, die Release-Checkliste prüft sie. Pakete unterhalb 5.8 (z. B. Close Combat Animset 5.6, Skeleton Knight 5.7, Animal Variety Pack 5.5, Medieval Dungeon 5.4) werden über ein Zwischenprojekt der freigegebenen Version migriert |
| Sprache im Spiel | Deutsch zuerst; Localization Target `Ash` mit Kulturen `de` (führend) und `en`; StringTables `ST_Ash_*`, Tabellen-Texte als `NSLOCTEXT` |
| Konventionen | Englische Bezeichner, Epic-Präfixe, zusätzlich `Ash` im Namen (`AC_AshTemperature`, `BP_AshSeal`, `DT_AshWeather`, `ST_Ash_Dialogue`), Log-Kategorie `LogAsh`, Präfix `Ash:` |
| Koop | 4 Spieler im Slice (Steam-Listen-Server, `SteamDevAppId` 480 bis zum eigenen Steamworks-Konto); alle Systeme für bis zu 8 ausgelegt; Dedicated Server P2 |
| Hardware Referenz | RTX 5080, Ryzen 7 9800X3D, 32 GB; Ziel 60 FPS in 1440p; Virtual Shadow Maps an (Messung in Paket 1) |

## 3. Fundament und Arbeitsweise

### 3.1 Content-Struktur (entschieden 28.09.)

```
Content/
├─ Ash/                          unsere Inhalte (Variante C)
│  ├─ Core/                      GameMode-/GameState-Kinder, BFL_, BPI_, Spielstand, Localization/ (ST_Ash_*)
│  ├─ Systems/
│  │  ├─ WorldState/             BP_AshWorldState, DA_AshRegion, Gameplay-Tags
│  │  ├─ Seals/                  BP_AshSeal, Artefakt-Items, Vision-Sequenz
│  │  ├─ Weather/                BP_AshWeatherManager, DT_AshWeather, MPC_AshSeason
│  │  ├─ Survival/               AC_AshTemperature, Müdigkeit, Status-Effekte, Schlafrolle, Lagerfeuer-Logik
│  │  ├─ Combat/                 AC_AshDodge, Parry-Notify, DT_AshCombatTuning, Gegner-Logik
│  │  ├─ Skills/                 AC_AshSkills, DT_AshSkills, Fertigkeits-UI
│  │  ├─ Magic/                  Mana-Sicht (Post-Process, Niagara), Welt-Mana-Hook, Zauber-Kinder
│  │  ├─ Quests/                 Quest-Kinder, Quest-Task-Komponenten, AC_AshVote, Dialog-Tabellen
│  │  ├─ Settlement/             (P1) Bewohner, Siedlungs-Logik
│  │  ├─ Building/               (Paket 8, entschieden 02.10.) Flagge statt Claim-Totem, Bau-Regeln
│  │  └─ Camera/                 AC_AshCameraMode
│  ├─ Characters/                Player/, MetaHumans/, Enemies/, NPCs/, Animations/ (IK Rigs, Retargeter, retargetete Animationen)
│  ├─ Items/                     Item-Blueprints, Icons, Erweiterungstabelle DT_AshItemExt
│  ├─ World/                     Maps/ (L_AshValley, L_AshTests), Regions/ (Data Layers, Level Instances: Ruine, Lager)
│  ├─ UI/                        HUD, Menüs, Widgets ohne festen System-Bezug
│  ├─ Shared/                    Materialien, VFX, Audio/, die mehrere Systeme nutzen
│  └─ Dev/                       Tests (Functional Tests), Spike/ (lokal, nicht im Repo, nicht im Build)
├─ Vendor/                       alles Fremde außer ESRPG: MedievalGameEnvironment/ (13 Quixel-Ordner), künftige Fab-Pakete
├─ EasySurvivalRPG/              bleibt (feste Pfade in Blueprints und Tabellen)
├─ MetaHumans/                   bleibt im Wurzel (Epic-Vorgabe)
└─ __ExternalActors__/ …         nie anfassen
```

Regeln: keine Nicht-Asset-Dateien unter `Content/` (CSV/JSON/Notizen → `Tools/` oder `docs/`); englische Ordnernamen; neue Ordner nur nach dieser Struktur, Grenzfälle fragt Claude vorher; `Dev/` wird beim Packen ausgeschlossen. **Neue Fab-Pakete kommen nur über das Lagerprojekt `G:\AshLager\AshLager` nach Ash**, einsortiert nach `Vendor/<Pack>/` und nur mit den gebrauchten Assets (Ablauf: `2026-09-30-ash-lager-design.md`, Liste: `docs/reference/vendor-migrationen.md`, seit 01.10.).

Umzug (Paket 1): `Ash/Maps/L_AshValley` → `Ash/World/Maps/` per Editor-Move; die 13 Quixel-Ordner → `Vendor/MedievalGameEnvironment/` per Editor-Move (Redirectors anschließend fixen), `.gitignore` und `README.md` anpassen. Vorher Commit. Falls der Quixel-Umzug Fehler produziert: Quixel bleibt im Wurzel, nur neue Pakete gehen nach `Vendor/`, Entscheidung in `docs/decisions/0003-vendor-ordner.md`.

### 3.2 Aufgabenteilung
- **Claude:** Blueprint-Logik lesen, schreiben, kompilieren; DataTables/StringTables pflegen (`Tools/ash_tables/` → Import per Python/MCP); Python für Massenarbeit; MetaHuman-Varianten per MCP; Level-Skripte; Automation-Tests; Doku; Git.
- **S7even:** Fab-Pakete laden/migrieren; Landschaft, Lager, Ruine und Dorf im Editor gestalten; Meshes/Materialien zuweisen; Lizenzen klären (`fab_library.json`); wöchentlich spielen und Feedback geben.
- **Ablauf pro Sitzung:** Claude nennt vorab die Assets, die er anfasst. S7even speichert und committet vorher. Danach: Kompilieren ohne Warnungen, Commit.

### 3.3 Bereinigungen (Paket 1)
- `DT_Skills`: Zeilen Firearms/Blunderbuss entfernen (wie die 18 Items, Export bleibt Referenz).
- Magie-Items: `Teleportation` aus Crafting-/Loot-/Händlerlisten nehmen; `CreateFood`/`CreateWater` bleiben als seltene Naturmagie (hoher Entzug), `Meteor`/`Armageddon` als „starke Magie“ (im Slice nicht erlernbar).
- `Content/Ash/Spike/Demo_WP.ini` löschen; `ServerDefaultMap` → `L_AshValley`; `r.Shadow.Virtual.Enable=1` und FPS messen.

## 4. Systemarchitektur

Grundsatz: alles server-autoritativ, Zustand repliziert, Speichern über `BPI_SaveData` (Actors mit `BPI_SaveData` werden **nicht räumlich geladen**, DEC1).

### 4.1 Übernommen aus ESRPG (Inhalte tauschen, Logik behalten)
Inventar/Hotbar/Ausrüstung (Gewicht + Slots, kein Volumen) · Crafting mit Stationen, Warteschlange, Haltbarkeit, Reparatur · Hunger/Durst/Energie (`BP_AttributesComponent`), Verderben von Essen · Bauen mit Snapping, Upgrade, Chaos-Zerstörung, Bau-Sperrzonen (`BP_BuildingComponent`) · Nahkampf-Kombos, Blocken, Bogen/Armbrust, Schadensarten (`BP_DamageSystemComponent`) · KI (`BT_Base`-Familie, Fraktionen `DT_Relationships`, Spawner) · Tod mit Loot-Bag · Zauber-Pipeline und Manaleiste · Quests (11 Task-Komponenten), Dialoge, Journal, Händler · Speichern/Laden, Steam-Sessions, Chat, Karte/Minimap · Angeln, Farming, Zucht (im Slice nur ESRPG-Standard) · HUD/Menüs (Optik neu).

### 4.2 Neue Systeme (`Content/Ash/Systems/`)

**Weltzustand (`BP_AshWorldState`, Actor, vom GameMode gespawnt, repliziert, `BPI_SaveData`)**
- Einziger Ort für Weltwahrheit. `FAshRegionState` pro Region: `RegionTag`, `Mana` 0–100, `Corruption` 0–100, `SealState` (intakt/beschädigt/repariert/gebrochen), `Threat` 0–5. Dazu Story-Flags (Quest-Tags), Zähler (Magie-Nutzung gesamt, Aufmerksamkeit, Generäle getötet/verschont), Gruppen-Ruf pro Fraktion (P1).
- Tick pro Spielstunde (vom Wettermanager ausgelöst): `Mana += Regeneration × Lebendigkeit − Siegel-Entzug − Magie-Nutzung`. Schwellen: < 40 Pflanzen-Parameter, < 20 mehr Kreaturen, < 10 „tot“. Im Slice: eine Region (`Ash.Region.Valley`).
- `DA_AshRegion` (Primary Data Asset): Name, Tag, Basis-Regeneration, Data-Layer-Zuordnung, Spawn-Tabellen pro Zustand.

**Siegel (`BP_AshSeal`, Kind der ESRPG-Interaktionsbasis, nicht räumlich geladen)**
- Zustände wie oben. Interaktion: ohne Nachfahren-Flag nur „reagiert“ (Erwachen, setzt Flag, schaltet Mana-Sicht + Heilung frei); mit Artefakt-Item (`Quest_AshArtifact_Valley`) Reparatur → Level Sequence „Vision“ (30–45 s, Post-Process, 2–3 Standbilder, Text-Fragmente; im Koop bei allen gleichzeitig) → `SealState` = repariert, Region `Threat` −2.

**Wetter, Tag/Nacht, Jahreszeit (`BP_AshWeatherManager`, GameState-Actor, server-autoritativ)**
- Steuert MGE `BP_TimeOfDay` (Optik-Basis). Zustände aus `DT_AshWeather` (klar, Regen, Nebel; Sturm/Schnee P1) mit Gewichten pro Jahreszeit; Übergänge 60–120 s; Niagara Regen aus MGE/M5, Nebel über Exponential Height Fog.
- Tageszähler → Jahreszeit (Tage pro Jahreszeit einstellbar). Liefert `TemperatureBase`, `GrowthFactor`, `DayLengthFactor`. **Slice spielt im Herbst ohne Wechsel; Optik der Jahreszeiten P1.**
- Zeit überspringen: wenn alle Spieler im Bett/Schlafrolle liegen → Zeitsprung bis Morgen, Hunger/Durst laufen mit.
- Wärmequellen (`BPI_AshHeatSource`) werden bei Regen/Sturm im Freien gelöscht.
- **Fragerunde Wetter 03.10.** (`docs/archiv/vor-umps/analysis/2026-10-02-fragenkatalog-wetter.md`, ersetzt Abweichendes oben): Himmel heute DVS, Wetterarten **klar, bewölkt, Nebel, Regen (Stärke 0–1), Sturm**; Gewitter P1 nur Optik + Ton. Häufigkeit **je Jahreszeit**, Dauer 10–60 Min., **Abfolgen** statt freiem Würfeln (Regen nach Bewölkung, Sturm nur aus Regen), **Tageszeit** verschiebt Wahrscheinlichkeiten, nach dem Durchschlafen neu bestimmt. **Spieltag = 60 Min.** echte Zeit. Wind wechselt Richtung/Stärke, sichtbar (Gras, Bäume, Rauch, Fahnen, Regen); Sturm nur Optik + Feuer gehen schneller aus. Wetter überall gleich (Gebiete später mit Temperatur-Zonen). Nasse Kleidung (Nässe-Wert, kälter, schlechtere Isolation), Regenfass, ausführliche Wetter-Geräusche, indirekte Vorhersage, Anzeige später Symbol + gefühlte Temperatur (bis Slice-Ende volle Anzeige), Grafik „Wetter-Effekte niedrig/hoch“ + Schalter Bildschirmtropfen, Host-Optionen (Häufigkeit, Sturm an/aus, Tageslänge). Sicht/Hören der KI mit Paket 7 bzw. Schleichen; Tiere, Felder, Schneespuren P1. **Umsetzung:** Schritt 1 (Steuerung) jetzt, Rest nach Paket 7; Regen-Spritzer gemeinsam im Niagara-Editor.

**Überleben (Erweiterung von `BP_AttributesComponent` + Status-Effekten)**
- `AC_AshTemperature` (am Charakter, repliziert, Server-Tick 1 s): Körpertemperatur 0–100 = `clamp(50 + (Basis + Wetter − 15) × 1,5 + Wärme + Isolation × 0,5 + (Unterstand ? 10 : 0), 0, 100)`. Eingaben: Tageszeit/Jahreszeit (Wettermanager), Wärmequellen (Radius + Stärke), Isolation aus Kleidung (`DT_AshItemExt`), Unterstand (Dach-Trace). Unter 30 „Kalt“ (Ausdauer-Regeneration halbiert, langsamer), unter 15 „Erfrierend“ (1 HP/s). Werte in `DT_AshTemperature`.
- Müdigkeit: neue Zeile in `DT_Attributes`; steigt pro Stunde, sinkt beim Schlafen; Bett-Qualität (`BedQuality` am Bett/Schlafrolle) bestimmt Regeneration; > 80 „Erschöpft“ (Ausdauer-Maximum −30 %).
- Härte: Hunger/Durst/Kälte auf null → erst Schwächen (Abzüge), dann langsamer Lebensverlust (Minuten).
- Verletzungen als Status-Effekte: Blutung (vorhanden, Verband), Wunde und Bruch in P1. Heilkunde (P1) verkürzt Dauer.
- Camping: `Item_AshBedroll` (schwer, craftbar; Schlafen + Speichern in der Wildnis, schlechte Qualität, keine Respawn-Bindung) und Lagerfeuer als Wärmequelle.
- Verderben: ESRPG-Standard.

**Kampf (Erweiterung des ESRPG-Kampfs)**
- `AC_AshDodge`: Taste, 20 Ausdauer, 4 Richtungen, 0,3 s unverwundbar, 0,8 s Abklingzeit; Server-RPC + repliziertes `bInvulnerable`; Schaden im `BP_DamageSystemComponent` ignoriert. Montagen aus Close Combat Animset.
- Parry: AnimNotifyState `ANS_AshParryWindow` in der Block-Montage (erste 0,2 s). Treffer im Fenster → Angreifer taumelt 1,5 s (Status-Effekt), kein Schaden.
- Ausdauerkosten pro Angriff/Block/Dodge über die ESRPG-Ability-Cost-Pipeline; Regeneration pausiert 1 s nach Aktion.
- Tuning (`DT_AshCombatTuning`): Spieler 100 HP; Bandit 25–35 Schaden → **5–6 Treffer** bis zum Tod, beidseitig. **Kein Schild im Slice** (Entscheidung 01.10.: ESRPG hat weder Schild noch Schild-Animationen, die Sets auf den Platten sind ohne Lizenz). Schild + Offhand-Slot P1, darauf auch Beidhändigkeit (zwei Waffen, ESRPG kann das nicht); Animationen für beides dann aus Mixamo „Sword And Shield Pack“ (kostenlos, kommerziell erlaubt), eigener Remocapp-Aufnahme oder Kauf (GameDevHero ~18 $).
- Waffen im Slice: Schwert, Axt, Speer, Bogen (Meshes: Free Fantasy Weapon Sample Pack 5.8 ✅, MGE; Bogen: Third Person Archery). Kein Dolch (P1 mit Schleichen).
- **Fragerunde Kampf 03./04.10.** (`docs/archiv/vor-umps/analysis/2026-10-03-fragenkatalog-kampf.md`, ersetzt Abweichendes oben und in §4.4): Gefühl **fordernd, aber fair** (wie oben). **Lock-on** per Taste (z. B. mittlere Maustaste, Umschalten auf nächsten Gegner, Ausweichrollen kreisen um das Ziel). **Treffer-Reaktion nach Richtung** (seitlich zucken, nach hinten taumeln; Animationen Close Combat Animset). **Block nur nach vorn** (ca. 120° Kegel; von Seite/hinten trifft immer). **Ich-Sicht im Kampf erlaubt**; wirken Schläge dort schlecht, schaltet die Kamera im Kampf automatisch auf Schulter-Sicht (Entscheidung nach Test). Haltbarkeit der Waffen (ESRPG) + **Reparatur an der Werkbank** (kostet Material). Fertigkeiten durch Nutzung erst Teil 2. **Schadenszahlen aus**, in den Einstellungen einschaltbar. **Lebensbalken nur beim anvisierten oder gerade getroffenen Gegner.** Bau-Reihenfolge Paket 7: **Bewegung zuerst** (Ausweichen, Parieren, Ausdauer, Block, Lock-on) → Banditen → Waffen → Wolf → Tod/Grab/Wiederbeleben.

**Fertigkeiten (`AC_AshSkills`, am Charakter, repliziert, gespeichert)**
- Map `Ash.Skill.*` → {XP, Stufe 1–10}. Slice: Nahkampf, Fernkampf, Überleben, Handwerk (V1 dazu Schmieden, Heilkunde, Schleichen). Kein Charakterlevel: ESRPG-`Level` bleibt intern 1 und unsichtbar; Charakterwerte (Strength …) ausgeblendet.
- Erfahrung durch Nutzung: Treffer mit Waffentyp (Hook in `BP_DamageSystemComponent`), gefertigtes Rezept (`DT_Blueprints.Experience` → Handwerk), Sammeln/Jagen (Überleben). Bücher/Lehrer geben Fertigkeits-XP (`BP_Ability_AddExperience_Book` mit Fertigkeits-Tag).
- Vorteile: je Fertigkeit 2–3 feste Vorteile an Stufen (z. B. Nahkampf 3: −10 % Ausdauerkosten; Überleben 3: Kräuter aus der Ferne sichtbar); ESRPG-`DT_Skills` mit `RequiredSkillLevel` statt `RequiredCharacterLevel`, `UI_SkillTree` mit Reiter pro Fertigkeit.
- **Spike zuerst (Paket 4):** Lässt sich die Level-Sperre in `BP_AbilitySystemComponent`/`UI_SkillTree` sauber umleiten? Sonst eigenes Fertigkeits-UI und eigene Vorteils-Logik; Entscheidung `docs/decisions/0002-fertigkeiten.md`.

**Magie (Umdeutung der ESRPG-Manaleiste)**
- Manaleiste = „aufgenommenes Welt-Mana“. Regeneration = ESRPG-Regen × f(Regions-Mana) (bei Mana < 10 fast null). Jeder Zauber zieht zusätzlich vom Regionswert ab (Heilung 0,3; starke Magie 5–10) und erhöht `Aufmerksamkeit` (+1; bei 5: einmalig ein Jagdtrupp aus 2 Kreaturen spawnt in der Nähe, Zähler zurück auf 0).
- Mana-Sicht: Toggle-Taste nach dem Erwachen; Post-Process-Material (Entsättigung + Kanten) und Niagara-Adern an `BP_AshManaSource`-Actors (Quellen, Siegel, Artefakt); Ausdauerverbrauch bei aktiver Sicht.
- Zauber im Slice: **Heilung** (ESRPG-Healing, Mega Magic VFX). Zauberbuch bleibt UI, gefüllt nur durch Artefakte/Ruinen. V1: 6–9 Zauber, 2–3 pro Schule (Elementar, Heil/Schutz, Natur).
- Regel: kein wichtiger Ort setzt Magie voraus.

**Quests, Dialoge, Abstimmung**
- ESRPG `BP_Quest_Base` + Task-Komponenten. Neu: `BP_QuestTaskComponent_AshWorldState` (wartet auf Siegel-/Regionszustand), `BP_QuestTaskComponent_AshVote`.
- `AC_AshVote` (am GameState): einer schlägt vor, alle bestätigen (**Einstimmigkeit**); Ablehnung oder Zeitablauf (60 s) = offen, Dialog wiederholbar; Ergebnis setzt Quest-Flag serverseitig. `WBP_AshVote`.
- Dialoge: ESRPG-Tabellen; Bedingungen an Antworten (Fertigkeit/Ruf/Tag) nach Spike (Paket 4): ESRPG erweitern oder – nur mit Entscheidungsdokument – Defender Dialogue System (Fab, 5.8 ✅). Texte in `ST_Ash_Dialogue_*`.

**Kamera (`AC_AshCameraMode`, lokal)**
- First Person über neue Zeile `Player_FirstPerson` in `DT_StanceCameraSettings` (SpringArm 0, Offset (15,0,70), Pitch ±80), Umschalten über `SetAimingCamera`, Taste V (`AshToggleCamera`), Kopf-Mesh `OwnerNoSee`, Modus in `BP_GameSave_Settings`. Traces folgen automatisch (`PlayerCameraManager`). Kopf-Kamera (Kingdom-Come-Gefühl) nur nach Spieltest als Nachrüstung.

**Tod, Speichern**
- Respawn am **zuletzt benutzten eigenen Bett/Schlafrolle**, sonst im Dorf (`BPI_RespawnPoint`), keine Lore-Erklärung. Grab: Inventar und Schnellleiste bleiben im Loot-Bag am Todesort, angelegte Ausrüstung bleibt am Spieler (Fragerunde Kampf C1 bestätigt).
- **Koop:** Wer auf 0 Leben fällt, liegt erst **ca. 30 s am Boden**; ein Mitspieler belebt ihn durch Halten einer Taste (steht mit wenig Leben auf), sonst Tod mit Grab. **Kein Eigenbeschuss** unter Mitspielern.
- Autosave (ESRPG `E_AutosaveMode`), manuelles Speichern nur im Bett, in der Schlafrolle oder im Dorf. Koop-Laden aus dem Pausemenü (offener Befund) wird in Paket 8 behoben.

### 4.3 Charakter
- **MetaHuman** aus dem 5.8-Creator (per MCP): 2 Spieler-Presets (Mann/Frau) + 4 Dorf-NPCs. `BP_AshPlayerCharacter` als Kind von `BP_Character_Player_Survivor`; Spielerklasse in `BP_GameInstance.PlayerCharacterClass(es)`.
- Animationen: ESRPG-Jess (UE4-Skelett) per IK-Retargeter auf MetaHuman (Batch, Suffix `_MH`), Sockets gleichnamig anlegen; dazu Close Combat Animset (Dodge, Block), Third Person Archery (Bogen), Combat Magic Animations (Zauber), Slay Animation Sample (Schwertkampf-Referenz, 5.8 ✅). GASP auf Fab beziehen (nicht in der Bibliothek). WeTransfer-Sets nur nach Lizenznachweis.
- Nur Menschen spielbar. `DA_AshRace` als Datenstruktur vorsehen (Mesh-Set, Attribute-Preset, Tags), damit weitere Völker später nur Daten sind.
- Rückfall: Manny/Quinn + GASP, MetaHuman später (Entscheidungsdokument `0004-charakter.md`).

### 4.4 Welt
- `L_AshValley` (World Partition, MGE-Dorf), ca. 1,5 × 1,5 km: **Dorf** (MGE) in der Mitte; **Wald** aus MGE-Fichten (`PN_interactiveSpruceForest`) + Megascans Trees/MAE Oak per PCG-Graph; **Fluss** (Water-Plugin); **Banditenlager** und **verlassene Siedlung** aus MGE-/Modular-Medieval-Town-Teilen; **Kreaturenlager** im Wald; **Ruine** mit Innenraum als Level Instance (Modular Lost Ruins Kit 5.8 ✅ oder Medieval Dungeon 5.4) mit dem **Siegel**.
- Data Layers pro Region: `DL_Valley_Healthy`, `DL_Valley_Corrupted` (im Slice nur um die Ruine/Nester: verdorrte Foliage, Nester, Post-Process). Sichtbare Erholung nach der Siegel-Reparatur = Umschalten der Layer (Spike Paket 4: Runtime-Data-Layer + Speichern).
- Ressourcen: Holz (2 Baumarten), Stein, 2 Erze, 3 Kräuter, Beeren über ESRPG-Spawner/Collectables; Zerlegen von Tieren = Loot-Container mit Werkzeugpflicht (Messer/Axt).
- Tiere: Wolf, Hirsch/Wildschwein (Animal Variety Pack, 5.5 → migrieren); Hühner aus ESRPG für das Dorf.
- Gegner: Bandit Nahkampf, Bandit Bogen, Banditenführer (ESRPG `BT_Human`, Meshes aus Fantasy Characters Pack/MetaHuman); Skelett-Wache (Skeleton Knight Modular, klein), Jagdtier (Quadruped Fantasy Creatures); **General** = großer Skeleton Knight, 2 Phasen (50 % HP: Rüstung bricht, Waffe wechselt), spricht einen Satz vor dem Kampf. Spawn-Bedingungen nach Tageszeit. **Fragerunde Kampf 03.10.:** Banditen aus dem **Fantasy Characters Pack** (vorhanden), kämpfen **als Gruppe** (Nahkämpfer umzingeln, Bogenschützen halten Abstand, Verletzte fliehen bei wenig Leben); **Anführer** mit mehr Leben/Schaden und **einem Spezialangriff** (z. B. Ansturm, dem man ausweichen muss); **Wölfe** nachts im Rudel zu **2–3**, kreisen ein, fliehen verletzt; **Banditenlager** nach einigen Spieltagen (z. B. 5) **neu besetzt**.
- NPCs: Händler, Wirt (Gerüchte), Heiler (Verbände), Auftraggeber (verschwindet nach Schritt 1). Feste Plätze, kein Tagesablauf.
- Bauen: ESRPG-Holzset (Fundament, Wand, Tür, Dach, Treppe, Zaun) mit realistischen Materialien, Kiste, Bett, Lagerfeuer; Bauen nur im Bereich einer **Flagge** (umgebautes ESRPG-Totem `BP_Building_Totem`/`BPI_Ownership`, Entscheidung 30.09.), die in der Wildnis frei gesetzt werden darf; Schlafrolle und Lagerfeuer gehen überall ohne Flagge; Sperrzone im Dorf (dort keine Flagge). Keine Statik, kein Terraforming (P2 prüfen).

### 4.5 Datenfluss
- ESRPG-Tabellen (`DT_Items`, `DT_Blueprints`, `DT_CraftingLists`, `DT_Skills`, `DT_Abilities`, `DT_Dialogues`, `DT_DialogueReplies`, `DT_Quests`, `DT_SpawnSettings`, `DT_StanceCameraSettings`, `DT_Attributes`) + neue `DT_Ash*` (`Temperature`, `Weather`, `CombatTuning`, `Skills`, `ItemExt`, `GameplayTags`). Primary Data Assets für wenige, reiche Objekte: `DA_AshRegion`, `DA_AshSeal`, `DA_AshRace`, `DA_AshGeneral`.
- Quelle im Repo: `Tools/ash_tables/*.csv|json` (Export `Tools/archiv-altes-ash/export_tables.py`, Import per Python/MCP `DataTableTools.set_rows`); vor jedem Commit zurück exportieren.
- Gameplay-Tags: `Ash.Region.*`, `Ash.Seal.*`, `Ash.Skill.*`, `Ash.Faction.*`, `Ash.Story.*`, `Ash.Weather.*`, `Ash.Creature.*`.

### 4.6 Fehlerbehandlung und Logging
- `LogAsh`, Präfix `Ash:`. Fehlende Referenzen/ungültige Tabellenwerte brechen nicht ab, sondern melden und nutzen Standardwerte. Claude liest das Log über `EditorToolset.LogsToolset`.

### 4.7 Assets pro System (Slice)

| System | Quelle |
|---|---|
| Himmel, Tag/Nacht, Wetter-Optik | MGE `BP_TimeOfDay`, MGE Regen/Wind-Niagara, M5 VFX; Dynamic Volumetric Sky erst P1 |
| Wald, Landschaft | MGE Fichten + Megascans, Megascans Trees, MAE Oak (5.7); Project-Nature-Serie (≤ 5.4) bei Bedarf; kein Brushify |
| Dorf, Lager, Siedlung | MGE, Modular Medieval Town with Interior (5.8), Medieval Village/Castle (Version prüfen) |
| Ruine | Modular Lost Ruins Kit (5.8) oder Medieval Dungeon (5.4) |
| Bauteile | ESRPG-Set mit Megascans-Materialien; P1: Medieval Houses Vol 2 (Wood Wall/Floor/Beam-Module) oder Kauf „Hivemind Modular Wooden Buildings“ (korrigiert 29.09.: „Modular Building Set“ ist ein modernes Ladenfront-Set) |
| Charaktere | MetaHuman Creator 5.8; Fantasy Characters Pack (Banditen-Rüstungen), ROG Medieval Robes (prüfen) |
| Tiere, Kreaturen, General | Animal Variety Pack (5.5), Quadruped Fantasy Creatures (5.5), Skeleton Knight Modular (5.7) |
| Animationen | Close Combat Animset (5.6), Third Person Archery, Combat Magic Animations, Slay Animation Sample, GASP (beziehen); Did it hit (Trace-Plugin) optional |
| Waffen/Werkzeuge | Free Fantasy Weapon Sample Pack (5.8), MGE-Werkzeuge, Infinity Blade Weapons (5.4) |
| VFX | Mega Magic VFX, Luos's Eight elements, M5 VFX, Realistic Starter VFX, Niagara Footstep VFX |
| Audio | MGE-Musikmanager + Sound Phenomenon Fantasy Orchestra (5.4), ESRPG-Sounds (tropische tauschen), Surface Footstep System; MetaSounds, kein FMOD. Lücke: Mittelalter-SFX (Platzhalter, später kaufen) |
| UI | ESRPG-Widgets, Optik neu; Lücke: Fantasy-HUD/Icon-Kit (Craft Resources Icons 5.4, eigene Icons aus AS_Studios ✅ eigene Arbeit) |
| Nicht verwenden | Weather System (4.27), Brushify, Animal_pack_ultra, WeTransfer-Sets (bis Lizenz), `0_Import/Ship`, `Content/Armor`, alles mit game-asset.info-`.url` |

### 4.8 Fertigkeiten, Rezepte, Stationen (Slice-Inhalt)
- Stationen: Werkbank, Lagerfeuer, Mörser. ~25 Rezepte: Steinaxt, Steinspitzhacke, Messer, Speer, Holzbogen, Pfeile, Schwert (Eisen), Axt (Eisen), Fackel, Verband, Kräutertrank, Schlafrolle, Kleidung (Leinen, Wolle, Leder – mit Isolation), Lagerfeuer, Bauteile.
- Loot glaubwürdig: Banditen tragen Waffen/Münzen/Essen; Kreaturen liefern Knochen/Sehnen/Essenz (Zutaten); General droppt das Artefakt (Quest-Item) und ein Unikat.

### 4.9 Questkette (Slice)
1. Auftrag im Dorf (Auftraggeber): Banditen aus dem Lager vertreiben. **Abstimmung:** Banditenführer töten oder laufen lassen (Dialog → Quest-Flag; verschont → taucht in Schritt 4 als Informant am Kreaturenlager auf).
2. Rückkehr: Auftraggeber verschwunden; Pergament mit Symbol + Hinweis (Journal-Notiz).
3. Verlassene Siedlung finden (nicht auf der Karte; Interest Point mit Radius, Landmarken, Wirt-Gerücht).
4. Spuren → Kreaturenlager → Auftraggeber befreien (verletzt; Verband). Er verrät: Kreaturen wollten sein Blut, es gibt mehrere Siegel, der Spieler ist Nachfahre.
5. Siegel-Ort in der Ruine: erste Mana-Wahrnehmung, Siegel reagiert → Erwachen (Mana-Sicht, Heilung).
6. Ruine: Skelett-Wachen, Jagdtiere, Chronik-Fragmente (Journal), General (Boss) → Artefakt.
7. Siegel reparieren → Vision → Auftraggeber erklärt mehr, kennt selbst nur Teile.
8. Ausblick: Hinweis auf die Ordensruine (Ende des Slice).

Alle Namen sind Platzhalter (V1 §48).

## 5. Roadmap (Pakete, Reihenfolge = Abhängigkeiten; Wochen bei 10 h)

| # | Paket | Baut auf | Wochen | Spielbar am Ende |
|---|---|---|---|---|
| 0 | Spec v2 + Plan v2 abgenommen | – | 0,5 | – |
| 1 | Task 6 abschließen: Content-Umzug (3.1), Bereinigungen (3.3), GameMode-Override, PlayerStarts Dorfplatz, ESRPG-Ressourcen, VSM-Messung, Koop-Test, Tag `week-02` | – | 1 | Lauf durch das Dorf im Koop |
| 2 | Task 7: MetaHuman-Presets, Retargeting, Anim-BP | 1 | 2 | MetaHuman im Tal |
| 3 | Task 8: First Person | 2 | 1 | beide Kameras |
| 4 | Spikes (je ≤ 1 Tag): Fertigkeiten ohne Level; Data Layers + Speichern; Dialog-Bedingungen; ESRPG-5.8-Fassung; Entscheidungsdokumente | 1 | 1 | – |
| 5 | Überleben-Content: Ressourcen, Zerlegen, Rezepte, Stationen, Kleidung mit Isolation, Schlafrolle | 1 | 2 | Sammeln, Herstellen |
| 6 | Wettermanager (Tag/Nacht, klar/Regen/Nebel, Jahreszeit-Variable), Temperatur, Müdigkeit, Schlafen überspringt Zeit, Lagerfeuer | 5 | 2 | Nachts kalt, Regen |
| 7 | Kampf: Dodge, Parry, Ausdauer, Tuning; 4 Waffen; Banditen (3 Typen) + Wolf mit KI; Grab-Regel | 3 | 3 | Kämpfen, sterben, Grab holen |
| 8 | Bauen (ESRPG-Set, Flagge statt Totem, Dorf-Sperrzone), Speicher-Sperre, Koop-Laden-Fix | 1 | 1 | **Zwischenstand „Spielschleife“** (20 min Koop) |
| 9 | Fertigkeiten durch Nutzung (4 Fertigkeiten, Vorteile, UI) | 4, 7 | 2 | Besser werden durch Tun |
| 10 | Weltzustand, Siegel, Mana-Sicht, Heilung mit Welt-Mana, Aufmerksamkeit | 4, 6 | 3 | Siegel erwacht |
| 11 | Ruine (Level Instance, Data Layers), Skelett-Wache, Jagdtier, General mit 2 Phasen | 7, 10 | 3 | Boss besiegbar |
| 12 | Questkette, Dialoge, 4 NPCs, Abstimmung, Vision-Sequenz, Journal, Texte DE/EN | 10, 11 | 3 | Kette durchspielbar |
| 13 | Interface: HUD „Hexer-Grundriss“, Fenster, Menüs, Figurwahl, Einstellungen, Slice-Ende (Vorgaben 06./07.10., eigener Plan) | 7, 8, 9–12 | 7 | sieht aus wie Ash |
| 14 | Politur: Lokalisierung, Performance (VSM, HLOD, LODs), Automation-Tests, Release-Checkliste Lizenzen, Abspann | alle | 2 | stabil |
| 15 | Freundes-Test (1–4 Spieler, 2–3 h), Bugfix, Tag `slice-01` | 14 | 2 | **Slice fertig** |

Summe 33,5 Wochen (07.10.: Interface-Paket 13 mit 7 Wochen eingeschoben); Ziel 26–32 durch Überschneidungen (S7even-Weltbau parallel zu Claude-Logik).

## 6. Qualität und Test
- Wöchentliche Checkliste (5–10 Punkte) von Claude, Feedback von S7even im Chat.
- Vor jeder Übergabe: Kompilieren mit Warnungen als Fehler; Karte lädt; Automation-Tests (Blueprint Functional Tests in `L_AshTests`, Filter `Ash.`): Temperatur-Formel, Dodge-Fenster, Parry-Fenster, Fertigkeits-XP, Welt-Mana-Regeneration, Abstimmung (Einstimmigkeit, Zeitablauf), Siegel-Zustandswechsel.
- Koop-Regel: nichts ist fertig, bevor es mit Host und Client lief.
- Performance: 60 FPS in 1440p; Messung nach Paket 1 (VSM), 2 (MetaHuman ×2) und 14.
- Release-Checkliste (Paket 14): alle ❓/⚠️-Platzhalter aus dem Inventar ersetzt oder belegt.

## 7. Risiken und Alternativen

| Risiko | Paket | Plan B |
|---|---|---|
| ESRPG-5.8-Brüche (AI-Controller, Humanoid-Mesh) stören KI-Arbeit | 4, 7 | Neuere ESRPG-Fassung aus Fab migrieren; sonst betroffene Controller als Kind neu anlegen |
| Level-Sperre in ESRPG nicht sauber umleitbar | 4, 9 | Eigenes `AC_AshSkills` + eigenes Fertigkeits-UI, ESRPG-Skilltree ungenutzt |
| MetaHuman-Retargeting hakt oder Performance mit 4 Spielern | 2 | Manny/Quinn + GASP, MetaHuman später |
| Runtime-Data-Layer + ESRPG-Speichern kollidieren | 4, 10 | Verderbnis nur über Spawn-Tabellen + Post-Process, Foliage-Wechsel P1 |
| Fab-Pakete unter 5.8 (5.4–5.7) lassen sich nicht sauber migrieren | 2, 7, 11 | Zwischenprojekt der freigegebenen Version; sonst Ersatz aus 5.8-Paketen (z. B. Lost Ruins statt Medieval Dungeon) |
| Quixel-Umzug nach `Vendor/` bricht Referenzen | 1 | Quixel bleibt im Wurzel, `Vendor/` nur für Neues (Entscheidung 0003) |
| Koop-Laden bleibt Singleplayer | 8 | Host lädt, Clients treten neu bei (Session-Neustart) für den Slice |
| MCP-Werkzeuge reichen nicht | laufend | Python `execute_python_code`; Build Tools + Community-MCP erst dann |
| Keine Tester | 14 | Zwei Instanzen; Freunde später |
| Lizenz-Platzhalter bleiben im Release | 13 | Release-Checkliste blockiert; Ersatz kaufen (Budget < 500 €) |

## 8. Nicht im Slice (P1/P2 laut Analyse G)
Jahreszeiten-Optik und -Wechsel · Ordensruine als Sitz · Siedlungsverwaltung, Bewohner, Bauhilfe, Wachen · Ruf/Sympathie, Dialog-Bedingungen voll · Schmieden/Heilkunde/Schleichen als Fertigkeiten · Qualitätsstufen, Offhand-Slot mit Schild und Beidhändigkeit (zwei Waffen; Entscheidung 01.10.), zweite Kleidungsschicht, Krankheit, Wunde/Bruch · Reittiere (Horse Starter Kit) · Gebäudevorlagen, Häuser kaufen, Möbel · zweite Region, Weltreaktion (Bedrohungsstufe) · Schnellreise (Kutsche), Karten-Aufdecken · Schwierigkeitsgrade, Hardcore · Koop-Skalierung · Boote, Karren, Klettern (Mantling P1) · Schleichen/Diebstahl/Recht · weitere Völker · Dedicated Server, Enhanced Input, Gamepad-UI, Konsolen · Midpoint/Verräter/Finale/Enden · Statik/Terraforming (P2 prüfen) · Sprachausgabe · Steam-Shopseite.

## 9. Offene Punkte
- Aus V1 §48 unverändert (Namen, Hauptfigur, Erstkontakt, Banditenauftrag-Hintergrund, Vertonung, Endgame, Magiebegabte in der Gesellschaft, Siedlung vs. Fraktion, Berufe-Liste, Lore-Begriffe).
- Region-Anzahl und Release-Strategie: nach dem Freundes-Test. Kapitel = Region?: später.
- Kopf-Kamera nachrüsten?: nach Spieltest von Paket 3.
- Statik/Terraforming: P2 prüfen.
- Lizenzen: `fab_library.json` (S7even), Herkunft `0_Import/Ship` (ohne Nachweis unbenutzt), Epic-Gratispakete (SoulCave, Animal Variety Pack, GoodSky, Infinity Blade) auf Fab beanspruchen.
- `fischkopf1290/ue5` (leer, öffentlich) privat stellen oder löschen.

## 10. Änderungen gegenüber der Spec vom 27.09.
| Datum | Änderung | Grund |
|---|---|---|
| 2026-09-28 | Konzept V1 ersetzt die Vision vom 27.09.; Slice „Der verschwundene Auftraggeber“ statt Prolog mit Boss-Arena | Übergabedokument, Nutzer-Entscheidung „V1 gilt“ |
| 2026-09-28 | Fertigkeitsstufen durch Nutzung statt Level + Mini-Skilltree | Fragerunde 1.1 |
| 2026-09-28 | Welt-Mana durch Umdeutung der Manaleiste | 1.2 |
| 2026-09-28 | Koop 4 (Auslegung 8) statt 2–10 | 1.3 |
| 2026-09-28 | Statik-Solver und Terraforming gestrichen (P2 prüfen) | 1.4 |
| 2026-09-28 | 20–26 Wochen statt 12 | 1.5 |
| 2026-09-28 | Abstimmung einstimmig statt Mehrheit | 1.6 |
| 2026-09-28 | Kampf: 5–6 Treffer statt Action-RPG-Tuning; Dodge + Parry + Ausdauer | 1.9 |
| 2026-09-28 | Wetter: MGE-TimeOfDay + eigener Manager; „Weather System“ gestrichen (nur 4.27) | 4.3, Fab-Scan |
| 2026-09-28 | First Person: Kameratabelle (SpringArm 0) statt zweiter Kamera | 1.12d |
| 2026-09-28 | Content-Struktur Variante C + `Vendor/` | Block 5 |
| 2026-09-28 | Lizenz-Regel: Platzhalter erlaubt, vor Release ersetzen | 4.16 |
| 2026-10-03 | Wetter: Abfolgen je Jahreszeit/Tageszeit, bewölkt, Regenstärke, Spieltag 60 Min (Schritt 1 gebaut) | Fragerunde Wetter |
| 2026-10-04 | Kampf: Lock-on, Treffer nach Richtung, Block nur vorn, Ich-Sicht mit Schulter-Rückfall, Banditen-Gruppen-KI, Anführer-Spezialangriff, Wölfe 2–3, Lager neu besetzt, Respawn am letzten Bett, Wiederbeleben im Koop, kein Eigenbeschuss, Reparatur, Schadenszahlen aus, Lebensbalken nur am Ziel | Fragerunde Kampf |
| 2026-10-07 | Interface als eigenes Paket 13 (HUD, Fenster, Menüs nach den Interface-Vorgaben, 7 Wochen); Politur → Paket 14, Freundes-Test → Paket 15; Summe 33,5 Wochen | Interface-Runden 06./07.10., Entscheidung S7even 07.10. |
