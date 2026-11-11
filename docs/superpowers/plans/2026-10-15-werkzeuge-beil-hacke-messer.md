# Werkzeuge Teil 1 (Beile, Spitzhacken, Messer) – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Beile, Spitzhacken und Messer arbeiten mit Paket-Animationen (Simple Survival Pack) statt Jess: Klick-Hieb mit Kombo und
Höhen-Wahl, geduckter Hieb, Halten-Schleife, Notwaffe, Treffer-Rückmeldung, Häuten per E – Werkzeuge nicht mehr an der Halterung.

**Architecture:** Werkzeug-Hiebe werden Nahkampf-Schläge mit `BP_Notify_TraceDamage`-Marke (wie Faust/Kampfaxt); ESRPGs
`TraceDealDamage_Server` rechnet Holz-/Erz-/Grundschaden. Neuer Ash-Baustein `AC_AshWerkzeug` (Muster `AC_AshKampf`) hängt sich
per Weiche vor ESRPGs `TryToolInteraction` (nur Haltung `Tool`) und spielt Zeilen aus `DT_AshAnimations_Player` über ESRPGs
`FindInteractionPlayData` → `TryPlayMontageorAnimation`.

**Tech Stack:** UE 5.8 Blueprints über Blueprint-DSL (`Tools/*.mjs`, MCP), Python im Editor (`Tools/ue_remote.py`), Play-Prüfungen
`Tools/archiv-altes-ash/check_gasp_bewegung.py <teil>` über `Tools/run_check.sh`.

**Spec:** [docs/archiv/vor-umps/superpowers/specs/2026-10-15-werkzeuge-beil-hacke-messer-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-15-werkzeuge-beil-hacke-messer-design.md),
Entscheidungen [docs/archiv/vor-umps/analysis/2026-10-15-kapitel-werkzeuge.md](../../archiv/vor-umps/analysis/2026-10-15-kapitel-werkzeuge.md).

## Global Constraints

- Quelle nur Simple Survival Pack, schon umgerechnet in `/Game/Ash/Characters/Animations/Bewegung/MH` (`AS_*_Seq_MH`). Nichts neu umrechnen.
- Jede Werkzeug-Zeile bekommt eine **eigene Kopie** `<Original>_<Werkzeug>_MH` (Kopie-Regel, NextAnim steckt in der Animation); vorhandene `_MH`-Dateien nie überschreiben.
- Zuordnung (Spec §2): Beil `1H_Attack_01`→`_02` hoch, `1H_Attack_03` tief, `1H_Crouch_Attack_01` geduckt, Halten `Wood-Chopping` Start/Loop/End; Spitzhacke `2H_Attack_01`→`_02` hoch, `2H_Attack_03` tief, `2H_Crouch_Attack` geduckt, Halten `Mining_Loop` + Ende `Mining_Idle`; Messer `1H_Attack_01` (hoch und tief), `1H_Crouch_Attack_01` geduckt.
- Spitzhacken-Zweihandhaltung bleibt 8 s nach dem letzten Hieb oder bis Loslaufen (`HackeHaltezeit` = 8.0, Variable).
- Gilt nur für Haltung `Tool` (E_Stance 2); Bogen, Waffen, Faust, Schaufel/Feldhacke (`Shovel`), Scharfer Stein (`Stone`) unverändert.
- Ausdauer pro Hieb = heutiger ESRPG-Wert; Hieb ins Leere kostet ihn auch.
- Schwimmen/Tauchen: kein Hieb, kein Häuten; im flachen Wasser stehend erlaubt.
- Bau-Regeln: vor jedem Skript prüfen, dass kein Play läuft (`les.is_in_play_in_editor()`); `ABP_AshFigur` nur über `Tools/archiv-altes-ash/abp_bauen.sh`; `BP_AshPlayerCharacter` erst nach ABP-Schritten kompilieren; Play-Prüfungen nur mit Bildschirm an, ≤ 3 Zwei-Spieler-Läufe je Sitzung; kein `git stash`, kein `reload_packages`; Sammelfunktionen (`AshGASPMove` u. ä.) vor Speichern gegenlesen.
- Commits nur auf `phase0-fundament`, nur eigene Dateien (fremde Änderungen im Arbeitsbaum nicht mitnehmen).

## Review Focus

1. **Werkzeug wechseln mitten im Hieb / in der Halten-Schleife** (Schnellleiste) – Schleife endet, kein hängender Zustand, kein Hieb mit dem neuen Gegenstand. Test in Task 4 (`werkzeug_wechsel_bew`).
2. **Ausdauer leer während Taste gehalten** – Schleife endet sauber mit End/Idle, keine Hiebe ohne Abzug. Test in Task 4 (`werkzeug_halten_bew`, Ausdauer auf 0 setzen).
3. **Klick mit Werkzeug während Ausweichen/Rolle** – kein Hieb, Ausweichen bricht laufenden Hieb ab. Test in Task 3 (`werkzeug_hieb_bew`).
4. **Häuten, während der Kadaver von einem anderen Spieler schon gehäutet wird / gerade verschwindet** – kein doppelter Loot, kein Fehler. Test in Task 7 (`haeuten_bew`, zweiter Start auf gleichem Kadaver).
5. **Faust und Schwert unverändert** – Weiche greift nur bei Haltung `Tool`. Test in Task 3 (vorhandene `faust_kombo_bew` + `kombo_bew` laufen weiter PASSED).

---

### Task 0: Messung – rechnet ESRPG Werkzeug-Marken an Rohstoffen ab?

**Files:** Create `Tools/archiv-altes-ash/werkzeug_setup.py` (Teile `messen`, später weitere); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `werkzeug_mess_bew`).

- [ ] **Step 1:** In `check_gasp_bewegung.py` Teil `werkzeug_mess_bew`: Steinbeil ausrüsten (`equip("Tool_StoneHatchet")`), vor den Test-Baum im Raum „Ernte“ von `L_AshTests` stellen (Lage per `unreal.GameplayStatics.get_all_actors_of_class` + Klassenname `BP_AshTree`), einen Hieb über die heutige Zeile auslösen (`swing`/`swing_release`), Holz im Inventar und Baum-Leben vorher/nachher loggen.
- [ ] **Step 2:** Zweite Runde: Montage einer Paket-Kopie mit nur `BP_Notify_TraceDamage` (temporäre Kopie `AS_1H_Attack_01_Seq_Mess_MH`, per `werkzeug_setup.py messen`) direkt über `TryPlayMontageorAnimation` spielen; erwarten: Baum-Leben sinkt um `WoodcuttingDamage` des Steinbeils (15), Holz kommt ins Inventar.
- [ ] **Step 3:** `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py werkzeug_mess_bew" ASH-GASPBEW` → Ergebnis in die Kapitel-Datei (Abschnitt „Bau“). Wenn Runde 2 keinen Ertrag bringt: Hieb-Weg über ESRPGs `CheckToolHitAnimation` beibehalten und Tasks 2–4 auf „Zeilen tauschen statt Weiche“ umstellen (S7even fragen, bevor weitergebaut wird). Temporäre Kopie löschen (`werkzeug_setup.py messen --aufraeumen`).
- [ ] **Step 4: Commit** „Werkzeuge Task 0: Messung Ertrag über Treffer-Marke“.

### Task 1: Werkzeuge weg von der Halterung

**Files:** Modify `Tools/bewegung_setup.py:1335-1339` (ART-Schleife), `:1420-1421` (`halterung_pruefen`); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`halter_belegung_bew` :3576, `halter_werkzeug_bew` :3700, `halter_doppelt_bew` :3705, `halter_bild_bew` :3749, `halter_rechts_bew` :4176).

- [ ] **Step 1: Prüfung zuerst** – `halterung_pruefen` erwartet `BP_AshStoneHatchet_C`, `BP_AshSteelHoe_C`, `BP_AshIronKnife_C` **nicht** in `ART` (0); neuer Teil `werkzeug_halter_bew`: Steinbeil ausrüsten, wechseln auf Schwert und zurück → kein Mesh an `AshHalter_*`-Sockeln mit Beil-Mesh. Läuft → FAILED.
- [ ] **Step 2:** ART-Schleife: Einträge überspringen, deren Plan-Zeile (`item_bps_plan.HAND[k]` Zeilenname) mit `Tool_` oder `Ash_Knife` beginnt:
  ```python
  WERKZEUG = lambda zeile: zeile.startswith(("Tool_", "Ash_Knife"))
  ```
  dann `bewegung_setup.py halterung_daten` laufen lassen.
- [ ] **Step 3:** Die fünf `halter_*`-Teile vom Steinbeil auf `Weapon_Sword` (Hüfte) umstellen; `halter_werkzeug_bew` wird zu „Werkzeug geht nicht an den Körper“.
- [ ] **Step 4:** `halterung_pruefen` OK; Play: `werkzeug_halter_bew`, `halter_belegung_bew`, `halter_rechts_bew` → PASSED.
- [ ] **Step 5: Commit** „Werkzeuge Task 1: Werkzeuge nicht mehr an der Halterung“.

### Task 2: Zeilen, Kopien, Marken

**Files:** Modify `Tools/archiv-altes-ash/werkzeug_setup.py` (Teile `kopien`, `zeilen`, `marken`, `pruefen`); Modify `DT_AshAnimations_Player` (Sicherung `Tools/ash_tables/backup/DT_AshAnimations_Player_vor_werkzeug.csv`).

**Interfaces – Produces:** Zeilen `Werkzeug_Beil_Hoch1/Hoch2/Tief/Geduckt`, `Werkzeug_Beil_Halten_Start/Loop/End`, `Werkzeug_Hacke_Hoch1/Hoch2/Tief/Geduckt`, `Werkzeug_Hacke_Halten_Loop/End`, `Werkzeug_Messer_Stich/Geduckt`, `Haeuten`, `Haeuten_Geduckt` (Kanal `DefaultSlot`, Montage aus Animation, BlendIn 0,1, BlendOut 0,25); Kopien `/Game/Ash/Characters/Animations/Werkzeug/<Original>_<Beil|Hacke|Messer>_MH`.

- [ ] **Step 1:** `werkzeug_setup.py pruefen` schreiben: alle 17 Zeilen vorhanden, jede zeigt auf eine eigene Kopie im Ordner `Werkzeug`, jede Hieb-Zeile hat ≥ 1 `BP_Notify_TraceDamage` (Halten-Loop: eine je Hieb in der Schleife), `Haeuten*` keine; Schwung-Ton-Marke (Spur `AshTon`) vor jeder Treffer-Marke → FAILED.
- [ ] **Step 2: `kopien`** – Tabelle `ROLLEN = {"Werkzeug_Beil_Hoch1": "AS_1H_Attack_01_Seq_MH", ...}` (alle 17 aus Global Constraints), Kopie per `unreal.EditorAssetLibrary.duplicate_asset` nur, wenn Ziel fehlt.
- [ ] **Step 3: `zeilen`** – Muster `kampf_setup.py zeilen` (:161-207): Vorlage-Zeile `Faust_L1`, Anim/Kanal/Raten per Regex, `fill_data_table_from_csv_string`; vorher Sicherung schreiben.
- [ ] **Step 4: `marken`** – Muster `kampf_setup.py marken` (:209-249): ESRPG-Marken aus `AS_BH_Attack_01_Seq_MH` kopieren, `TraceDamage` auf `peak_hand_time`; Schleifen: Hand-Geschwindigkeits-Spitzen je Zyklus (lokale Maxima mit ≥ 0,4 s Abstand) → je eine Marke. Schwung-Ton wie `kampf_setup.py schwung` (:642-660) 0,08 s vor jeder Marke.
- [ ] **Step 5:** Wurzelweg der Schleifen messen (`bewegung_setup.py wurzel_weg` auf `Wood-Chopping_Loop`, `Mining_Loop`); > 5 cm → `force_root_lock` an der Kopie.
- [ ] **Step 6:** `werkzeug_setup.py pruefen` → OK. **Commit** „Werkzeuge Task 2: Zeilen, Kopien, Treffer-Marken“.

### Task 3: `AC_AshWerkzeug` – Klick, Kombo, Höhe, geduckt, Sprint, Wasser

**Files:** Create `/Game/Ash/Systems/Combat/AC_AshWerkzeug` über neues `Tools/archiv-altes-ash/add_werkzeug.mjs` (Schritte `bauteil`, `eingabe`, `hoehe`); Modify `BP_AshPlayerCharacter` (Bauteil anhängen, Weiche in `ItemMainInteraction` vor `TryToolInteraction`); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teile `werkzeug_hieb_bew`, `werkzeug_hoehe_bew`, `werkzeug_fremd_bew`, `werkzeug_gegner_bew`).

**Interfaces – Consumes:** Zeilen aus Task 2. **Produces:** `AC_AshWerkzeug.Hieb()` (Client → `ServerHieb(Zeile: Name)`), Variablen `Art` (0 keins, 1 Beil, 2 Hacke, 3 Messer, aus Item-Tags `EasyRPG.Items.Tool.Hatchet`/`Tool.Pickaxe`/`Ash.Tool.Knife`), `KomboSchritt` (int), `LetzterHieb` (Spielzeit), `HackeHaltezeit` (8.0).

- [ ] **Step 1: Prüfungen zuerst.**
  - `werkzeug_hieb_bew`: Steinbeil vor Test-Baum, 2 Klicks → Zeilen `Werkzeug_Beil_Hoch1`, `_Hoch2`, Holz im Inventar steigt; Klick ins Leere (5 m vom Baum) → Ausdauer sinkt, kein Holz; Klick während Rolle (`AC_AshDodge`) → kein Hieb; Sprint + Klick → Geschwindigkeit < 50 vor dem Hieb; im Becken schwimmend → kein Hieb.
  - `werkzeug_hoehe_bew`: Steinhacke vor Test-Brocken am Boden → `Werkzeug_Hacke_Tief`; vor Fels-Wand (Erzader auf Brusthöhe) → `_Hoch1`; geduckt → `_Geduckt`.
  - `werkzeug_fremd_bew`: Steinbeil am Stein → Ertrag > 0 und ≤ 5 (Erz-Wert Steinbeil), Haltbarkeit sinkt um Faktor `FremdAbnutzung` (1,5) stärker als am Baum.
  - `werkzeug_gegner_bew`: Beil am Test-Banditen → Leben sinkt, Richtungs-Reaktion spielt (Muster `gegner_richtung_bew`).
  - Rückfall: `faust_kombo_bew`, `kombo_bew` weiter PASSED.
- [ ] **Step 2: `bauteil`** – Muster `add_kampf.mjs bauteil` (:89): Variablen oben, Replikation `KomboSchritt`, `ServerHieb` (Run on Server) prüft Ausdauer (ESRPG `HasEnoughStamina`), Schwimmen (`IsSwimming` aus `AC_AshWater`), Ausweichen (`ROLLT`-Ausdruck aus `add_kampf.mjs:75`), wählt Zeile, spielt über `FindInteractionPlayData` → `TryPlayMontageorAnimation`.
- [ ] **Step 3: `eingabe`** – Weiche in `ItemMainInteraction`: Haltung == `Tool` und `Art` > 0 → `AC_AshWerkzeug.Hieb`, sonst ESRPG weiter. Sprint: vor dem Hieb `MaxWalkSpeed` auf Gehen, Sprint-Flag aus.
- [ ] **Step 4: `hoehe`** – `Hieb` macht vor der Zeilenwahl einen Strahl (`SphereTraceByChannel`, Radius 20, 150 cm nach vorn) auf Hüfthöhe und einen auf Kniehöhe; nur Knie trifft Rohstoff → „Tief“; Messer immer `Stich`. Geduckt (`IsCrouched`) → `Geduckt`. Kombo: `Hoch1` → `Hoch2` wenn letzter Hieb < 1,2 s her, sonst `Hoch1`.
- [ ] **Step 5:** Abnutzung am fremden Rohstoff: nach `TraceDealDamage_Server` (Haken `hakenVorn`-Muster `add_kampf.mjs:878`) Treffer-Ziel-Klasse prüfen (Baum vs. Stein/Erz) gegen `Art`; fremd → zusätzlicher Haltbarkeitsabzug `(FremdAbnutzung − 1) × normaler Abzug`.
- [ ] **Step 6:** Alle vier Prüfungen + Rückfall → PASSED. **Commit** „Werkzeuge Task 3: AC_AshWerkzeug Klick, Kombo, Höhe“.

### Task 4: Halten-Schleifen + Spitzhacken-Haltezeit + Wechsel

**Files:** Modify `Tools/archiv-altes-ash/add_werkzeug.mjs` (Schritte `halten`, `haltung`); Modify `Tools/archiv-altes-ash/bewegung_abp.mjs` (Oberkörper `2H_Idle` bei `AshWerkzeugHaltung`), `Tools/archiv-altes-ash/abp_bauen.sh`-Schritt; Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`werkzeug_halten_bew`, `werkzeug_wechsel_bew`, `hacke_haltung_bew`).

**Interfaces – Produces:** `AC_AshWerkzeug.Halten(bool)`, `HaeltGedrueckt` (repliziert), `AshWerkzeugHaltung` (bool im ABP, true für Hacke bis Haltezeit/Loslaufen).

- [ ] **Step 1: Prüfungen zuerst.** `werkzeug_halten_bew`: Beil, Taste 4 s halten vor Baum → `_Halten_Start`, dann `_Loop` (≥ 2 Treffer), Loslassen → `_End`; Hacke halten → `Mining_Loop`, Loslassen → `_Halten_End`; Ausdauer während des Haltens auf 0 → Schleife endet. `werkzeug_wechsel_bew`: in der Schleife Schnellleiste auf Schwert → Schleife endet, kein Hieb mit Schwert. `hacke_haltung_bew`: nach Hacken-Hieb `AshWerkzeugHaltung` true, nach 8,5 s false; erneuter Hieb + Loslaufen (W 0,5 s) → false.
- [ ] **Step 2: `halten`** – Drücken startet 0,25-s-Zeitgeber; Loslassen davor = Klick-Hieb (Task 3), danach = Halten-Schleife: Start (Beil) → Loop als Montage-Abschnitt mit Wiederholung, je Zyklus Ausdauer-Prüfung; Loslassen/keine Ausdauer/Wechsel/Ausweichen → End-Zeile.
- [ ] **Step 3: `haltung`** – `AshWerkzeugHaltung` im ABP (Oberkörper-Blend `AS_2H_Idle_Seq_MH` bei Art 2), gesetzt nach Hacken-Hieb, aus nach `HackeHaltezeit` oder Geschwindigkeit > 50. Bau über `Tools/archiv-altes-ash/abp_bauen.sh werkzeug_haltung`, danach erst `BP_AshPlayerCharacter` kompilieren.
- [ ] **Step 4:** Drei Prüfungen → PASSED. **Commit** „Werkzeuge Task 4: Halten-Schleifen, Hacken-Haltung“.

### Task 5: Treffer-Rückmeldung, Ich-Sicht

**Files:** Modify `Tools/archiv-altes-ash/add_werkzeug.mjs` (Schritt `rueckmeldung`), `Tools/archiv-altes-ash/kamera_stoss.py` (Faktor `WerkzeugStoss` 0,6), `Tools/archiv-altes-ash/stimmen_setup.py` (Werkzeug-Hiebe nehmen die Faust-Liste, Chance 0,3); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`werkzeug_fx_bew`).

- [ ] **Step 1: Prüfung zuerst.** `werkzeug_fx_bew`: Beil am Baum → Ton `Impact_Wood` gespielt, Kamera-Stoß aktiv, Effekt-Actor/Niagara am Trefferpunkt; Beil am Stein → Funken-Effekt + `Impact_Rock`; Hacke am Baum → `Impact_Wood`; Bandit → Blut + Klinge-auf-Fleisch; Ich-Sicht (`fp(True)`) → Kamera-Drehung folgt dem Schwung (Muster Faust Ich-Sicht-Prüfung).
- [ ] **Step 2:** `rueckmeldung` – am Treffer (Haken nach `TraceDealDamage_Server`): Rohstoff → `DT_Items`-Sounds `Impact_Wood`/`Impact_Rock` + ESRPG-Treffer-Effekt am Trefferpunkt + `BP_AshTrefferStoss` × `WerkzeugStoss`; fremd Beil/Messer auf Stein → Funken (Faust-Funken aus §43.13); Figur → vorhandener `AshTrefferFXSpielen` + Richtungs-Reaktion + kleiner Rückstoß (Faktor leichter Faustschlag).
- [ ] **Step 3:** Stimme: Werkzeug-Hiebe in `stimmen_setup.py` aufnehmen.
- [ ] **Step 4:** `werkzeug_fx_bew` → PASSED. **Commit** „Werkzeuge Task 5: Treffer-Rückmeldung“.

### Task 6: In die Hand nehmen / weglegen

**Files:** Modify `Tools/archiv-altes-ash/add_werkzeug.mjs` (Schritt `ziehen`); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`werkzeug_ziehen_bew`).

- [ ] **Step 1: Prüfung zuerst.** Beil wählen → Montage `AS_Equip_BH-To-1H_Seq_MH` spielt (geduckt: `Equip_Crouch_BH-To-1H`), Mesh erst ab der Greif-Marke sichtbar; weglegen → `Unequip_1H-To-BH`; Messer wählen → keine Montage, Mesh sofort. Trage-Haltung: mit Beil, Hacke und Messer stehen/gehen/joggen → `AshHaltung` = 1 und Oberkörper aus dem Paket-Einhand-Satz (`AS_1H_Idle/Walk/Jog`), nicht ESRPG-Arme.
- [ ] **Step 2:** `ziehen` – bei Hand-Wechsel (Server erkennt über `UsableItem.ItemHandle`, Muster `AC_AshHolster`) für Art 1/2 Montage + Mesh-Sichtbarkeit an Greif-Zeit (Muster `ZiehGriff`), Art 3 nichts.
- [ ] **Step 3:** → PASSED. **Commit** „Werkzeuge Task 6: Werkzeug greifen und weglegen“.

### Task 7: Häuten per E

**Files:** Modify `Tools/archiv-altes-ash/setup_carcass.py` (Inventar statt Hand), neues `Tools/add_haeuten.mjs` (BP_AshCarcass + `AC_AshWerkzeug.Haeuten`); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`haeuten_bew`).

**Interfaces – Produces:** `AC_AshWerkzeug.ServerHaeuten(Kadaver: Actor)`, `HaeutenLaeuft` (repliziert).

- [ ] **Step 1: Prüfung zuerst.** `haeuten_bew`: Wolf töten (DebugSpawner-Helfer aus Paket 7d), Messer nur im Inventar (Hand leer) → E → `Haeuten` spielt, Messer-Mesh an der rechten Hand sichtbar, nach Ende Beute im Inventar + Kadaver gehäutet; zweiter Lauf: W nach 0,5 s → Abbruch, keine Beute, Messer weg; geduckt → `Haeuten_Geduckt`; ohne Messer → kein Häuten; zweiter Start auf denselben Kadaver während des Häutens → abgelehnt.
- [ ] **Step 2:** `setup_carcass.py`: Prüfung „Messer im Inventar“ (Tag `Ash.Tool.Knife` an irgendeinem Inventar-Gegenstand); bestes Messer = höchste Stufe (Stahl > Eisen > Kupfer > Messer) für Beute-Faktor (ESRPG-Ernte-Wert des Messers).
- [ ] **Step 3:** `add_haeuten.mjs`: Interaktion → `ServerHaeuten` → Zeile nach `IsCrouched`, Messer-Mesh (`AshMesh` des Messer-BPs) als Kind am Hand-Sockel, Abbruch bei Bewegungseingabe/Treffer (`AshSchadenMal`-Haken), Beute erst am Montage-Ende; Schneide-Töne + Blut-Partikel als Marken in der Kopie.
- [ ] **Step 4:** Messer-Tags: `Ash_Knife*` in `DT_Items` von `Tool.Stone`/`Stance.Stone` auf `Stance.Tool` + `Ash.Tool.Knife` (über `Tools/ash_tables`-CSV + `apply_*`), damit Art 3 greift; Prüfung `werkzeug_hieb_bew` Messer-Runde (Stich → `Werkzeug_Messer_Stich`).
- [ ] **Step 5:** → PASSED. **Commit** „Werkzeuge Task 7: Häuten per E“.

### Task 8: Review, Handtest, Anleitung, Abschluss

- [ ] **Step 1:** Unabhängige Gesamtprüfung (eine Review-Runde, Diff-basiert), Befunde abarbeiten.
- [ ] **Step 2:** Alle Werkzeug-Prüfungen + Rückfälle (`faust_kombo_bew`, `kombo_bew`, `halter_*`) in kleinen Häppchen → PASSED.
- [ ] **Step 3:** Handtest-Seite (Artifact, Urteils-Knöpfe, db `punkte`): Griff je Beil/Hacke/Messer (S7even meldet Korrekturen), Trage-Haltung, Hiebe/Kombo/Höhen/Halten, Töne/Späne/Funken, Kamera-Stoß, Ich-Sicht, Häuten, Wasser.
- [ ] **Step 4:** Anleitung `docs/anleitungen/editor-einstellungen.md` neuer Abschnitt „Werkzeuge“ (wo Zeilen, Faktoren, Haltezeit, Stoß einstellen); Kapitel-Datei + Memory aktualisieren; Testkiste mit allen Beilen/Hacken/Messern prüfen.
- [ ] **Step 5: Commit** „Werkzeuge Teil 1: Abschluss“.
