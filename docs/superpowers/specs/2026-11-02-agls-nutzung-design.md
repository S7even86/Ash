# Entwurf: AGLS v2 für die Bewegung in Ash nutzen

Stand 02.11.2026 nachts, Koordinator-Hilfsagent. Nur gelesen: Dateilisten, `AGLS.uproject`, `.uplugin`, `Config/*.ini`, C++-Kopfdateien der Plugins. Kein Editor, keine `.uasset` geöffnet (nur gezählt und nach Namen gruppiert). Paket: `C:\Users\s7eve\Downloads\AGLS v2 5.8\AGLS v2.0.0  UE5.8\` (Komplettprojekt). Plan dazu: [2026-11-02-agls-bewegung.md](../plans/2026-11-02-agls-bewegung.md).

## Ziel

Die Bewegungen aus dem AGLS-Paket (Klettern, Überspringen, Hochziehen, Springen, Schwimmen) in Ash bringen, ohne das Projekt als Ganzes zu übernehmen. Kapitel 9 (Klettern und Überspringen) bekommt damit seine Animationen und eine klare Bauweise. Schwimmen und Grundbewegung werden nur ergänzt, wo AGLS besser ist als das, was schon läuft.

## Vorgaben von S7even

- 28.10.: „die Bewegungen in dem AGLS-Pack sind richtig gut, auch das Springen und Klettern, Schwimmen“.
- 02.11.: „Genau das meine ich, die Bewegungen sind echt gut, auch das Movement“ und „Plane diesen Teil aber erstmal ins Detail.“
- Entscheidung 28.10.: nicht das ganze Projekt importieren, nur was Ash für Bewegung braucht.
- Feste Rahmen: Ash bewegt sich über GASP (Motion Matching), Figuren sind MetaHumans, Schwimmen nutzt Easy-Swim-Animationen, Koop ist Pflicht. Assets gehen nur über das Lager `G:/AshLager` (ganze Pakete), Herkunft steht in `docs/reference/lager-lizenzen.md`. G: hat 73 GB frei.

## Lösung

### 1. Was im Paket steckt

Gesamt 6,3 GB, 10 566 Dateien. Davon sind `Saved`, `Intermediate`, `DerivedDataCache` 550 MB Abfall. `Content` 7 760 Dateien, 5,0 GB; `Plugins` 1 266 Dateien, 786 MB.

| Ordner | Dateien | Größe | Für Ash |
|---|---|---|---|
| `AdvancedLocomotionV4/CharacterAssets/AnimsMM` | 1 626 | 1,47 GB | **ja, Auswahl**: Motion-Matching-Satz (Gehen 226, Laufen 218, Joggen 102, Ducken 227, Treppen 32, Sprünge 64, in der Luft 96, Rollen 18, Drehen 34, Traversal 113: davon Klettern-Start 34, Kante halten 36) |
| `…/CharacterAssets/Animations/Climbing_System` | 288 | 109 MB | **ja**: Climbing_V3 194 (Hangeln, Ecken, Sprünge zwischen Kanten, Übergänge, Hängen), Vault 10 (Überspringen 1 m/2 m, Hochziehen 2 m), Seilschwingen 36, Spitzhacken-Klettern 42, Seilrutsche 7 |
| `…/Animations/Locomotion_Anim_set` | 193 | 81 MB | **teils**: Schwimmen 16, Leiter 56, schmale Kante gehen 17, Rutschen 6, Kriechen 17, Sitzen 8, Lehnen 11, Schauen 13 |
| `…/Animations/Fall`, `Hit_Reaction`, `Death` | 75 | 30 MB | später (Zustände, Kampf) |
| `…/Animations/Attack_and_Fight` | 218 | 113 MB | später prüfen (Nahkampf 95, Finisher 18, Schleich-Finisher 41; Zombie-Paare 13 nicht) |
| `…/CharacterAssets/MannequinSkeleton` | 679 | 219 MB | nötig als Skelett-Quelle (Meshes 6, Rig 12); dazu Animations-Blueprints, Chooser- und PoseSearch-Daten (MatchingData 285), die wir nicht nutzen |
| `…/CharacterAssets/Zombie_Character` | 340 | 325 MB | nein |
| `AdvancedLocomotionV4/Blueprints` | 745 | 245 MB | nein (Fähigkeiten 40, Mensch-KI 252, Zombie-KI 28, Fahrzeuge 15, Waffen 22, Kamera 50, UI 52). Nur `AnimNotifys` 35 und `AnimModifiers` 25 hängen an Animationen. |
| `Characters/UE5_Mannequins`, `UE4_Mannequin` | 110 | 171 MB | ja, Skelette und Umrechner-Posen (Rigs 62) |
| `Characters/MetahumanTaro`, `Paragon` | 502 | 1,03 GB | nein (eigene Vorzeigefiguren) |
| `Audio/Foley` | 650 | 53 MB | später möglich (Schritte, Kleidung, Treffer, Wasser); nicht Teil dieses Kapitels |
| `Audio/Zombie`, `Vehicle`, `Music` | 68 | 202 MB | nein (Musik trägt fremde Künstlernamen, siehe `reference/musik-quellen.md`) |
| `Game`, `LevelPrototyping`, `Levels` | 876 | 398 MB | nein (Demo-Karten, Baukästen, Props) |

Nicht brauchbar für Ash: Gewehre und Pistolen (Guns 195 Animationen, Waffen-Definitionen), Granaten, Deckungssystem (Cover 101), Geisel (Hostage 7), Fahrzeuge (VehiclesMesh 75, InVehicle 6), Zombies (340 + Audio 33), Mensch-KI mit Begleiter (252), Spielstände, Rad-Menü. Das Paket beschreibt sich selbst als Grundlage für **Einzelspieler**-Abenteuer nach Art von Uncharted und The Last of Us (`Config/DefaultGame.ini`).

### 2. Wie Klettern und Bewegung in AGLS technisch laufen

Alle sieben Plugins sind **C++** (Quellen liegen bei, fertige Editor-DLLs für 5.8 in `Binaries/Win64`):

| Plugin | C++-Dateien | Inhalt | Braucht |
|---|---|---|---|
| `HelpfulFunctions` („AGLS Core“) | 120 | **der Kern**: `Cpp_DynamicClimbingComponent` (964 Zeilen, Kantensuche aus IWALS), `Cpp_TraversalActionComponent` (Hürde, Überspringen, Hochziehen, Kante greifen; Chooser-Werte), `Cpp_LadderClimbingComponent`, `Cpp_MatchedMontageComponent`, `JacobMotionWarpingComponent`, `AGLS_AdvancedLedgesFinder`, `AGLS_CharacterMovementComponent`, Mensch-/Zombie-KI, Nahkampf, Waffenhilfen | `JakubCableComponent`, `CombatCore`, StateTree, GameplayStateTree, PoseSearch, BlendStack |
| `ClimbingNavigation` („Advanced AI Logic“) | 54 | **nicht** das Spieler-Klettern, sondern KI-Navigation zum Klettern: NavLinks erzeugen, EQS-Tests, Sicht-Sinn, Pfadverfolgung | MotionWarping, `GraphDebbuger` |
| `IWALS_AbilitySystem` | 38 | Figur `GAS_MainCharacterCpp` (ACharacter + Gameplay Ability System), Anim-Instanz-Kern, Fähigkeits-Sätze | GameplayAbilities, `HelpfulFunctions` |
| `JakubAnimNodes` | 28 | eigene Animationsknoten (Kurvenglättung, Ebenenmischung, Posen-Schnappschuss); ohne das Plugin öffnen die AGLS-Animations-Blueprints nicht | – |
| `CombatCore` | 56 | Datenbanken für Kampf-Animationen, Trefferreaktionen, Sterben; eigener Editor | GameplayTasks |
| `JakubCableComponent`, `GraphDebbuger` | 24 | Seil-Physik, Debug-Graphen | – |

Dazu im Projekt aktiv: AnimationWarping, PoseSearch, Chooser, MotionWarping, AnimationLocomotionLibrary, GameplayAbilities, ChaosVehicles, StateTree, SmartObjects, ContextualAnimation, Mover. Ash hat PoseSearch, Chooser, BlendStack, AnimationWarping, MotionWarping, AnimationLocomotionLibrary, Mover schon an; **GameplayAbilities, StateTree, ContextualAnimation fehlen**.

Wichtige Befunde:
- **Keine Replikation** in Kletter-, Traversal- und Bewegungs-Code (`Replicated`, `NetMulticast`, `Server` kommen nur im Attribut-Satz des Fähigkeitssystems und in der Seil-Physik vor). Koop müssten wir komplett selbst darüberlegen.
- Die Figur ist eine eigene C++-Klasse mit Fähigkeitssystem, nicht mit ESRPGs `BP_AshPlayerCharacter` verwandt. Die Komponenten sind zwar als `BlueprintSpawnableComponent` an jede Figur hängbar, erwarten aber ALS-Strukturen (`FCALS_ComponentAndTransform`), Kurven, Chooser-Datenbestände und die AGLS-Anim-Instanz.
- Ash hat **keinen `Source`-Ordner** (reines Blueprint-Projekt). C++-Plugins laufen zwar mit den beiliegenden DLLs im Editor, aber beim Packen müssen sie gebaut werden (Visual Studio nötig), und jede Engine-Aktualisierung bricht sie.
- Die Lizenz verbietet nicht das Lesen des Codes; nur Herauslösen und Weiterverkauf als eigene Lösung. Ideen daraus (z. B. die Kantensuche) dürfen wir für unser Spiel abgucken.

**Zwei Wege**

| | Weg A: AGLS-Logik übernehmen | Weg B: nur Animationen, eigene Logik |
|---|---|---|
| Was | 7 Plugins + `HelpfulFunctions`-Komponenten an `BP_AshPlayerCharacter`, AGLS-Anim-Instanz neben `ABP_AshPlayer_MH`, Chooser-/Kurven-Daten mitziehen | Animationen auf den MetaHuman umrechnen; Prüfung mit drei Strahlen (Höhe, Tiefe, Platz dahinter) im Figur-BP, Motion-Warping-Ziel, Montage; Server entscheidet (wie `AshServerGehen`) |
| Aufwand | 3–5 Wochen: Figur-Umbau, Koop nachrüsten, Konflikte mit ESRPG-Bewegung und GASP, Packen mit C++ | 1–2 Wochen: Umrechnung 1 Tag, Logik 2–3 Tage, Schwimmen 1 Tag, Testkarte, Handtest, Koop |
| Risiko | hoch: Einzelspieler-Bauweise, drei fremde Komponenten mit 2 000 Zeilen, Engine-Updates, zwei Bewegungssysteme nebeneinander | mittel: Wurzelbewegung plus Motion Warping muss im Koop gleich laufen (bekannt aus Plan §9); Hangeln an Kanten (Climbing_V3) wäre eigene Arbeit in Stufe 2 |
| Gewinn | volles Klettern inkl. Hangeln, Leiter, Seil sofort sichtbar | genau das, was Kapitel 9 will (Hürde, Überspringen, Hochziehen bis 2 m) mit AGLS-Bewegungsqualität; bleibt bei einem Bewegungssystem (GASP) |

**Empfehlung: Weg B.** AGLS liefert die Bewegungsqualität, die S7even gefällt; die Logik dahinter ist für Einzelspieler ohne Netz gebaut und an ALS-Strukturen gebunden. Für Kapitel 9 reicht die eigene Drei-Strahlen-Prüfung aus dem Bewegungsplan §9 mit AGLS-Montagen statt der 14 GASP-Traversal-Clips. Hangeln an Kanten (36 Kante-halten- + 194 Climbing_V3-Clips) kommt, wenn gewünscht, als Stufe 2 auf dieselbe Logik. Ein Abend im AGLS-Projekt selbst (Demo-Karte `PlayerCharacterTesting`), wenn der Editor frei ist, zeigt S7even, welche Clips er genau meint; das ersetzt nicht Weg A.

### 3. Animationen und Umrechnung

| Gruppe | Anzahl | Verwendung |
|---|---|---|
| Überspringen und Hochziehen (`Climbing_System/Vault`) | 10 (Vault 1 m LH/RH/Default, Vault 2 m, Mantle 2 m gehend 2) | Kapitel 9 Kern |
| Klettern-Start und Kante (`AnimsMM/Traversal/Climb`, `LedgeHold`) | 34 + 36 | Kapitel 9 (Climb Mid 2,0 m, Start 2,5 m, HighVault, Mantle 2 m) und Stufe 2 (Kante halten) |
| Sonstiges Traversal in `AnimsMM/Traversal` | 43 | Hürden, Sprünge über Hindernisse (Namen prüfen) |
| Sprünge und Luft (`AnimsMM/Jumps`, `InAir`, `Animations/Fall`) | 64 + 96 + 19 | Sprung und Landung, Sturz |
| Schwimmen (`Locomotion_Anim_set/Swimming`) | 16 (Ruhe, langsam, normal, Kraulen, unter Wasser, schnell, Ruhe→Tauchen 3, Sprung ins Wasser, Drehen 180, Lehnen) | Vergleich mit Easy Swim (24) |
| Hangeln (`Climbing_V3`) | 194 | Stufe 2 |
| Leiter, Seil, Seilrutsche, Spitzhacke | 56 + 36 + 7 + 42 | nicht im Slice |
| Grundbewegung Motion Matching | ca. 1 300 | nur als Probe in der GASP-Datenbank, wenn S7even will |

Skelett: Das Paket führt vier Skelett-Ordner (`CharacterAssets/MannequinSkeleton`, `UE5_Mannequins` Manny/Quinn mit 56 Umrechner-Posen, `UE4_Mannequin`, `MetahumanTaro`). Welche Animation an welchem Skelett hängt, steht nur in den Binärdateien und wurde nicht gelesen. Namen wie `MM_Neutral_*` und `MAM_M_Neutral_*` entsprechen dem GASP/UEFN-Schema, `ALS_*`, `ALSv2_*`, `CMC_*`, `LMv2_*`, `DCSv2_*` dem ALS-Mannequin (UE4-Knochen). Vermutung: zwei Skelette, Prüfung ist Aufgabe 1 im Plan. Umrechnung dann wie gehabt: UEFN-artig über `RTG_AshAuto_UEFN_To_MH` (`bewegung_setup.py gasp_umrechner`), UE4-artig über das Muster `bogen_umrechner` (Mittelhand-Ketten auf None). Immer: Root-Motion-Ziel `root`, Beckenhöhe an einer Ruhe-Animation messen, nur Sequenzen umrechnen, Montagen danach neu bauen (`metahuman-retarget-lessons`).

### 4. Weg ins Lager

Nur kopieren, nichts im Download-Ordner verändern. Ziel `G:/AshLager/AshLager/Content/` an den **Originalpfaden** (wie Easy Swim), weil die Animationen intern `/Game/AdvancedLocomotionV4/…` und `/Game/Characters/…` erwarten; ein Verschieben nach `Vendor/` ginge nur mit `[CoreRedirects]` und `ResavePackages` (Lehre 28.10.) und bringt hier nichts.

Reihenfolge und Platz:
1. `Content/Characters/UE5_Mannequins` (158 MB) und `UE4_Mannequin` (13 MB): Skelette zuerst.
2. `Content/AdvancedLocomotionV4/CharacterAssets` als ganzer Ordner (3 787 Dateien, 2,5 GB), einschließlich `Zombie_Character` (325 MB; bleibt ungenutzt, aber Paare in `Attack_and_Fight/ZombiePairedSeq` zeigen darauf). Ganzes Paket, keine Teilordner (Regel 04.10.).
3. `Content/Blueprints` (18 Dateien: Notifies, Modifier) und `Content/AdvancedLocomotionV4/Blueprints/AnimNotifys` + `AnimModifiers` (60 Dateien, 12 MB), damit Montagen ihre Notifies finden.
4. **Keine Plugins ins Lager.** Animationssequenzen und Montagen laden ohne sie; die Animations-Blueprints in `MannequinSkeleton` melden fehlende Knoten (JakubAnimNodes) und werden nicht geöffnet. Nur für eine Weg-A-Probe wäre das AGLS-Projekt selbst zu öffnen, nicht das Lager.
5. Optional später: `Audio/Foley` (53 MB) als eigenes Töne-Paket.

Platzbedarf im Lager rund 2,7 GB, in Ash später nur die umgerechneten MetaHuman-Kopien (geschätzt 100–300 MB). Der Kopierschritt braucht keinen Editor; die Prüfung (Skelett, Ladefehler) braucht den Lager-Editor, wenn kein anderer Editor läuft. Der Import nach Ash geschieht erst nach Ja von S7even.

### 5. Lizenz und Herkunft

- `Config/DefaultGame.ini`: Produkt „Adventure Game Locomotion System“ v2.0.0, Firma „Jakub W“ (Jakub Woś), Homepage Patreon `JakubW`. Lizenztext: kommerzielle Nutzung erlaubt, Nennung nicht nötig, ganzes Team darf mit einer Kopie arbeiten, Projektdateien nicht weitergeben, Code nicht herauslösen und verkaufen. Der vollständige Text liegt auf Patreon und unter einem Google-Drive-Link in der ini.
- Fab-Export (`fab_library (2).json`, 685 Einträge): **kein** Eintrag zu AGLS, IWALS oder kubac/Jakub. Vorhanden: „Advanced Locomotion System V4“ (UE Marketplace License, 22.10.2024), das Fundament von AGLS. ALS V4 selbst ist frei.
- Plugin-Köpfe: „Copyright Jakub W, All Rights Reserved“, ein Teil der Dateien trägt Epic-Vorlagen-Köpfe.
- Musik im Paket nicht verwenden (`reference/musik-quellen.md`).

Vorschlag für `lager-lizenzen.md` (nicht eingetragen):

```
| `AdvancedLocomotionV4/CharacterAssets`, `Characters/UE5_Mannequins`, `Characters/UE4_Mannequin`, `Blueprints`, `AdvancedLocomotionV4/Blueprints/AnimNotifys` + `AnimModifiers` (Lager-Wurzel, Originalpfade) | Adventure Game Locomotion System (AGLS) v2.0.0 für UE 5.8 / Jakub W (Jakub Woś), Patreon „JakubW“; Downloads `AGLS v2 5.8` | ❓→✅ Patreon-Lizenz laut `Config/DefaultGame.ini`: kommerziell erlaubt, keine Nennung nötig, Dateien nicht weitergeben; nicht im Fab-Export; Patreon-Beleg (Monat, Stufe) von S7even nachtragen, Lizenztext vom Drive-Link sichern | Bewegung ja (Klettern, Überspringen, Schwimmen, Sprünge); Zombies, Gewehre, Fahrzeuge, Musik nein | Kapitel 9, Entwurf `superpowers/specs/2026-11-02-agls-nutzung-design.md` |
```

## Was nicht dazugehört

- Fähigkeitssystem (GAS), Mensch- und Zombie-KI, Deckung, Gewehre, Granaten, Geisel, Fahrzeuge, Begleiter, Spielstände, Rad-Menü, Kamera-System.
- Die sieben C++-Plugins (außer als Lektüre).
- Leiter, Seilschwingen, Seilrutsche, Spitzhacken-Klettern (später eigenes Thema, falls gewollt).
- Grundbewegung ersetzen: GASP bleibt. AGLS-Clips kommen höchstens als Zusatz in die bestehende Datenbank.
- Foley-Töne, Vorzeigefiguren (Taro, Paragon), Demo-Karten, Baukasten-Props.

## Offene Fragen

1. **Weg:** (a) Weg B wie empfohlen: nur Animationen, eigene Kletter-Logik mit Koop; (b) Weg A: AGLS-Plugins und Komponenten übernehmen, Koop selbst nachrüsten; (c) erst ein Abend im AGLS-Projekt (Demo-Karte), dann entscheiden.
2. **Umfang Klettern:** (a) nur Hürde, Überspringen, Hochziehen bis 2 m wie Kapitel 9; (b) zusätzlich Kante greifen und hangeln (Stufe 2, Climbing_V3); (c) Stufe 2 erst nach dem Slice.
3. **Schwimmen:** (a) Easy Swim bleibt, AGLS nur sichten; (b) beide auf einer Sichtungskarte, das Bessere je Zug nehmen; (c) nur Einzelstücke aus AGLS (Sprung ins Wasser, Ruhe→Tauchen).
4. **Grundbewegung:** (a) GASP unverändert; (b) AGLS-Treppen, Rollen, Rutschen als Zusatz in die GASP-Datenbank proben; (c) ganzen AGLS-Motion-Matching-Satz als Probe gegen GASP stellen (1–2 Tage).
5. **Lizenz-Beleg:** (a) Patreon-Beleg (Monat, Stufe) nennen und Lizenztext vom Drive-Link in `docs/reference/` ablegen; (b) ohne Beleg nur im Lager sichten, nicht nach Ash; (c) Beleg später vor dem Release.
