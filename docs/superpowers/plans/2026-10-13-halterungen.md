# Waffen-Halterungen am Körper – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Weggesteckte Waffen hängen sichtbar an Hüfte links/rechts bzw. Rücken. Ziehen, Wegstecken und Wechseln spielen die Paket-Bewegung, und die Waffe wechselt im Griff-Moment zwischen Halterung und Hand.

**Architecture:** Neue Komponente `AC_AshHolster` am `BP_AshPlayerCharacter`.
- **Server:** erkennt den Wechsel des Hand-Gegenstands (`UsableItemActor`), belegt die drei Plätze und überträgt Modell, Lage und Wechsel-Daten.
- **Jeder Rechner:** spielt die Zieh-/Wegsteck-Animation selbst als Montage im Kanal `UpperBody` mit eigener Rate. Er blendet die Modelle an Halterung und Hand nach festen Griff-Zeiten um und führt die rechte Hand an Hüft-Halterungen per Zwei-Knochen-IK.
- **Zustandsmaschine:** Die Zieh-Zustände der Paket-Zustandsmaschine laufen nur noch blitzschnell (Rate 50), damit nichts doppelt spielt.

**Tech Stack:** UE 5.8 Blueprints über MCP-DSL (`Tools/archiv-altes-ash/add_holster.mjs`, Muster `Tools/archiv-altes-ash/add_dodge.mjs`), Editor-Python (`Tools/bewegung_setup.py` Teile `halterung_*`), Play-Prüfungen `Tools/archiv-altes-ash/check_gasp_bewegung.py` Teile `halter_*_bew` über `Tools/run_check.sh`.

**Spec:** `docs/superpowers/specs/2026-10-13-halterungen-design.md` (freigegeben 13.10.)

## Global Constraints

- Plätze: **Hüfte links**, **Hüfte rechts**, **Rücken**.
- Hüfte: die **zwei** zuletzt benutzten Einhand-Waffen/Werkzeuge. Rücken: die **eine** zuletzt benutzte lange Waffe.
- Fackel **nie** am Körper.
- Reihenfolge Hüfte: zuletzt benutzte **links**. Kommt eine neue dazu, wandert die bisherige nach **rechts**; eine dritte fällt weg (nur das Modell).
- Waffe erscheint in der Hand **erst im Griff-Moment**.
- Wechsel A → B: **Wegstecken, dann ziehen, flott**, zusammen ca. **1,2 s**.
- Am Körper nur, was noch in der **Schnellleiste** liegt.
- Einstellung **„Waffen am Körper zeigen“**: nur lokal; aus = Bewegungen bleiben, am Körper hängt nichts.
- Koop: Belegung vom Server an alle; den Sichtbarkeits-Moment rechnet jeder Rechner selbst.
- Projekt-Regeln:
  - PIE-Prüfung vor jedem Blueprint-Skript; kein Editor-Schreiben während einer Play-Kette.
  - `L_AshTests` nie speichern.
  - Bildschirm aus → Play-Prüfungen nur in Häppchen von höchstens 5 Läufen mit Pause.
  - Spieler-Animationen nur über bestehende Wege (keine neuen DT-Zeilen nötig).
  - Kein Push, kein PR, kein git stash.

## Entscheidungen beim Planen (aus der Probe 13.10. nachts, Editor-Lesezugriff)

1. **Paket-Bewegung greift nicht an die Hüfte.**
   - Einhand-Ziehen: die rechte Hand pausiert bei ~0,48 s hinter dem oberen Rücken (Becken +60 cm hoch, 22 cm hinten).
   - Zweihand-Ziehen: Pause bei ~0,25 s hinter dem unteren Rücken (Gürtelhöhe, 22 cm hinten).
   - **Folge:** Der Rücken-Platz sitzt genau dort, wo die Zweihand-Bewegung greift (Lage der Hand im Griff-Moment), dort braucht es kein IK. **Beide** Hüft-Plätze bekommen das Hand-Ziel (Spec nannte es nur für rechts).
   - Kosten bei Irrtum: das IK sieht an der linken Hüfte schlecht aus → Alpha-Stellknopf `HueftIK` auf 0 setzen.
2. **Montage statt Zustandsmaschinen-Rate.** Knoten in Zuständen kann das Werkzeug nicht anlegen; eine pro Wechsel veränderliche Rate geht dort nicht. Die Komponente spielt die Paket-Animation deshalb selbst (dynamische Montage, Kanal `UpperBody`, Beine laufen weiter), mit Rate `ZiehRate` (1,2) oder beim Wechsel `(LängeAlt+LängeNeu)/WechselDauer` (1,2 s). So bekommen auch Bogen und Werkzeuge (ESRPG-Arme, Haltung 3) und Einhand→Einhand-Wechsel ihre Bewegung. Die Zieh-Zustände der Zustandsmaschine laufen auf Rate 50 (fast sofort).
3. **Griff-/Ablege-Zeit** = langsamste rechte Hand zwischen 15 % und 85 % der Animation (Gegenstück zum Schwung-Moment).
4. **Lage der Waffe an der Halterung** = Lage relativ zum Hand-Knochen, wie der Server sie in der Hand sah, gesetzt auf eine „gedachte Hand“ je Platz (`SlotPose`, Stellknopf). So hängen alle Waffen gleich, egal wie ihr Modell gebaut ist.
   - Rücken-Pose = Hand im Zweihand-Griff-Moment.
   - Hüft-Pose = Hand-Drehung im Einhand-Griff-Moment (Klinge nach unten), Lage an der Hüfte.
5. **Art je Gegenstand** (Stellknopf `ART` in `bewegung_setup.py`, Schlüssel = Klasse des Hand-Gegenstands):
   - 1 Hüfte: Schwert, Kampfaxt, alle Messer, Beile, Spitzhacken, Hämmer, Holzhammer, Scharfer Stein.
   - 2 Rücken: Speer, alle Bögen, Schaufeln, Hacken (lang wie Stangenwaffen).
   - 3 Fackel: Hüft-Bewegung, nie am Körper.
   - Alles andere: 0 (wie bisher, keine Bewegung).
6. **Koop-Prüfung mit zwei Fenstern** braucht den Bildschirm an → bleibt für den Handtest offen.
7. **Rechte Hand bei der Fackel:** sie liegt an `hand_r_torch`, beim Bogen an `hand_l`. Die Lage wird zum jeweiligen Knochen gemerkt; das Ersatz-Modell beim Wegstecken hängt am selben Knochen.

## Review Focus

- **Schnell hintereinander zwei Tasten** (Wechsel während eines Wechsels): die Komponente bricht den laufenden Ablauf ab und startet neu. Keine Waffe darf unsichtbar in der Hand bleiben. Geprüft in Task 3 (`halter_doppelt_bew`).
- **Angriff oder Rolle mitten im Ziehen** (ESRPG-Montage verdrängt die Zieh-Montage): Die Zeiten laufen weiter, die Waffe wird spätestens zur Griff-Zeit sichtbar. Geprüft in Task 3 (`halter_doppelt_bew`, Rolle).
- **Waffe noch in der Hand, aber aus der Schnellleiste genommen:** Sie bleibt in der Hand (ESRPG); beim Wegstecken kommt sie nicht an den Körper. Geprüft in Task 2.
- **Ziehen geduckt:** Die Geduckt-Varianten der Animation werden gewählt. Geprüft in Task 3 (`halter_ziehen_bew`, Teil geduckt).
- **Mitspieler sieht die Halterungen** (Übertragung): Die Werte sind übertragen markiert. Geprüft in Task 2 über die Übertragungs-Einstellung der Variablen. Ein echter Zwei-Fenster-Test bleibt für den Handtest.

---

### Task 1: Komponente anlegen + Zieh-Daten

**Files:**
- Modify: `Tools/archiv-altes-ash/setup_combat_components.py` (Liste um `AC_AshHolster`)
- Create: `Tools/archiv-altes-ash/add_holster.mjs` (Schritt `vars`)
- Modify: `Tools/bewegung_setup.py` (Teile `halterung_daten`, `halterung_pruefen`)

**Interfaces:**
- Produces, Komponente `/Game/Ash/Systems/Combat/AC_AshHolster`, Bauteil-Name am Spieler `AshHolster`:
  - `ZiehAnims` (Array AnimSequence, 8, Reihenfolge wie `ZIEH_ANIMS`)
  - `ZiehGriff` (Array float, s bei Rate 1)
  - `ZiehLaenge` (Array float)
  - `SlotPose` (Array Transform, 3: 0 Hüfte L, 1 Hüfte R, 2 Rücken; relativ zum Knochen `pelvis`)
  - `ArtNamen` (Array String: Klassennamen) mit `ArtWerte` (Array int)
  - `ZiehRate` (float 1,2), `WechselDauer` (float 1,2), `HueftIK` (float 1,0)

- [ ] Schritt 1: Prüfteil `halterung_pruefen` schreiben.
  - Er lädt `AC_AshHolster`, sonst Fehler „Komponente fehlt“.
  - Je Animation prüft er: Wurzelbewegung aus; Griff zwischen 15 % und 85 %; Hand im Griff-Moment höchstens 45 cm von `spine_05` (Einhand) bzw. 30 cm vom Rücken-Platz (Zweihand).
  - `ArtNamen` enthält `BP_AshSword_C`→1, `BP_AshWoodenSpear_C`→2, `BP_AshTorch_C`→3.
- [ ] Schritt 2: laufen lassen → FEHLER „Komponente fehlt“.
- [ ] Schritt 3: Anlegen.
  - Komponente über `setup_combat_components.py AC_AshHolster`.
  - Variablen über `add_holster.mjs vars`.
  - `halterung_daten`: Wurzelbewegung der 8 Animationen aus; Griff-Zeiten (langsamste Hand); Posen; Art-Liste schreiben.
- [ ] Schritt 4: `halterung_pruefen` grün.
- [ ] Schritt 5: Commit.

### Task 2: Belegung auf dem Server + Abgleich mit der Schnellleiste

**Files:**
- Modify: `Tools/archiv-altes-ash/add_holster.mjs` (Schritt `server`)
- Modify: `Tools/archiv-altes-ash/setup_combat_components.py` (Bauteil `AshHolster` an `BP_AshPlayerCharacter`)
- Test: `Tools/archiv-altes-ash/check_gasp_bewegung.py` Teil `halter_belegung_bew`

**Interfaces:**
- Consumes: `ArtNamen`/`ArtWerte` (Task 1).
- Produces, übertragen:
  - `SlotMesh` (Array StaticMesh, 3), `SlotRel` (Array Transform, 3), `SlotBone` (Array Name, 3)
  - `Wechsel` (int, +1 je Wechsel)
  - `AltMesh`, `AltRel`, `AltBone`, `AltArt`, `AltNach` (Platz −1/0/1/2)
  - `NeuArt`, `NeuVon` (Platz, aus dem die neue Waffe kam, −1 keiner)
- Produces, nur Server: `SlotID` (Array Name), Hand-Merker `HandKlasse`, `HandMesh`, `HandRel`, `HandBone`, `HandID`, `HandArt`.
- Funktionen: `ServerTakt()` (Komponenten-Takt, nur mit Autorität), `ArtVon(Klasse: String) → int`, `Abgleich()` (alle 0,5 s).

Regeln in `ServerTakt`, beim Wechsel des Hand-Gegenstands (Klassenname anders als `HandKlasse`):
- **Alter Gegenstand A:**
  - Art 1: aus Hüfte entfernen, falls dort; liegt links etwas anderes, wandert es nach rechts; A nach links (`AltNach` 0).
  - Art 2: Rücken = A (`AltNach` 2).
  - Art 3/0: `AltNach` −1.
- **Neuer Gegenstand N:** Platz mit `SlotID` = N-ID wird frei (`NeuVon` = dieser Platz, sonst −1).
- Danach `Wechsel` +1 und Merker = N (Modell = erstes sichtbares StaticMesh-Bauteil mit Modell; Lage relativ zum Knochen des Anhänge-Sockels).
- `Abgleich`: Platz-ID nicht in der Schnellleiste (`GetItemList`) → Platz leeren.

- [ ] Schritt 1: Testteil `halter_belegung_bew` (1 Spieler).
  - Schwert wählen, wegstecken → Platz 0 = Schwert-Modell.
  - Steinbeil wählen, wegstecken → 0 = Beil, 1 = Schwert.
  - Speer wählen, wegstecken → 2 = Speer.
  - Fackel wählen, wegstecken → nichts Neues am Körper.
  - Schwert aus der Schnellleiste nehmen → Platz 1 leer.
  - `Wechsel` zählt mit; Variablen übertragen (Replikation „Replicated“).
- [ ] Schritt 2: laufen → FEHLER (kein Bauteil `AshHolster`).
- [ ] Schritt 3: `add_holster.mjs server`, Bauteil anhängen, kompilieren, speichern (Datei auf Platte prüfen).
- [ ] Schritt 4: grün.
- [ ] Schritt 5: Commit.

### Task 3: Anzeige, Zieh-Montagen, Griff-Moment (jeder Rechner)

**Files:**
- Modify: `Tools/archiv-altes-ash/add_holster.mjs` (Schritt `anzeige`)
- Modify: `Tools/bewegung_setup.py` (`ziehen_oben`: Zustands-Rate 50 statt `ZIEH_RATE`)
- Modify: `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Hilfe `zieh_aktiv(ai)`: Zieh-Montage ODER Marke; 4 Stellen umstellen; Teile `halter_ziehen_bew`, `halter_wechsel_bew`, `halter_werkzeug_bew`, `halter_doppelt_bew`)

**Interfaces:**
- Consumes: übertragene Werte aus Task 2, Zieh-Daten aus Task 1.
- Produces:
  - Bauteile `AshSlot0..2` (StaticMesh), `AshHandKopie` (StaticMesh)
  - lokale Merker `ZeigeMesh[3]`/`ZeigeRel[3]` (eingefroren), `T0`, `TAblage`, `TZiehStart`, `TGriff`, `TEnde`, `LetzterWechsel`, `ZiehNeuOffen` (bool)
  - für Task 4: `AshIKZiel` (Vector, Welt) und `AshIKAlpha` (float)

Ablauf `Takt` (jeder Rechner, nach `ServerTakt`):
1. `Wechsel` ≠ `LetzterWechsel` → Start.
   - `T0` = jetzt. Bisherige Anzeige einfrieren.
   - Rate = beide Arten > 0 ? (L_alt + L_neu) / `WechselDauer` : `ZiehRate`.
   - Wegsteck-Montage für A (Art 1/3 → Einhand, 2 → Zweihand, geduckt → Geduckt-Variante), falls `AltArt` > 0.
   - `TAblage` = T0 + Griff_alt / Rate; `TZiehStart` = T0 + L_alt / Rate − 0,1 (ohne A: T0); `TGriff` = `TZiehStart` + Griff_neu / Rate.
2. Zeit ≥ `TZiehStart` und Zieh-Montage noch nicht gestartet und `NeuArt` > 0 → Zieh-Montage für N.
3. Anzeige:
   - vor `TAblage`: eingefrorene Plätze, Hand-Kopie (A-Modell am `AltBone` mit `AltRel`) sichtbar;
   - danach: übertragene Plätze, Platz `NeuVon` zeigt bis `TGriff` noch das N-Modell (eingefrorener Wert);
   - Einstellung aus → alle Plätze unsichtbar.
4. Hand-Gegenstand (`UsableItemActor`) unsichtbar (nur lokal: `SetHiddenInGame` am Wurzel-Bauteil mit Kindern), solange Zeit < `TGriff` und `NeuArt` > 0; danach sichtbar.
5. Sicherheitsnetz: nach `TGriff` + 1 s alles aufgeräumt.

- [ ] Schritt 1: Testteile schreiben.
  - `halter_ziehen_bew`: Schwert an der Hüfte → Taste: bis Griff Hüft-Modell sichtbar und Hand-Gegenstand versteckt, danach umgekehrt; Zieh-Montage `Equip_BH-To-1H` aktiv; geduckt: `Equip_Crouch_BH-To-1H`.
  - `halter_wechsel_bew`: Schwert in der Hand → Speer: erst Wegsteck-Montage Einhand, dann Zieh-Montage Zweihand; Speer sichtbar in der Hand nach 1,0–1,45 s; Schwert danach an Platz 0; Hand-Kopie bis zur Ablage sichtbar.
  - `halter_werkzeug_bew`: Steinbeil und Bogen aus leeren Händen → Zieh-Montage aktiv.
  - `halter_doppelt_bew`: Schwert → nach 0,3 s Speer → nach 0,3 s Beil; am Ende Beil sichtbar in der Hand. Dazu Ziehen + Rolle bei 0,2 s → Waffe am Ende sichtbar.
- [ ] Schritt 2: laufen (Häppchen) → FEHLER.
- [ ] Schritt 3: `add_holster.mjs anzeige`; `bewegung_setup.py ziehen_oben` (Rate 50); kompilieren, speichern.
- [ ] Schritt 4: die 4 Teile grün; dann Rückfall-Häppchen: `ziehen_bew`, `ziehen_sprint_bew`, `wegstecken_bew`, `h3_wechsel_bew`, `fackel_bew`, `lichtplatz_bew`.
- [ ] Schritt 5: Commit.

### Task 4: Hand-Ziel an der Hüfte (Zwei-Knochen-IK)

**Files:**
- Modify: `Tools/archiv-altes-ash/bewegung_abp.mjs` (Schritt `halter_ik`: oberste AnimGraph-Ebene vor `Root`: Lokal→Komponente → Two Bone IK `hand_r` (Ziel Welt, Alpha) → Komponente→Lokal; Variablen `AshIKZiel`, `AshIKAlpha` im ABP)
- Modify: `Tools/archiv-altes-ash/add_holster.mjs` (`Takt` setzt die beiden ABP-Werte)
- Test: Teil `halter_rechts_bew`

**Interfaces:**
- Consumes: `AshIKZiel`/`AshIKAlpha`-Berechnung.
  - Alpha = `HueftIK` × Glocke um `TGriff` (Ziehen, `NeuArt` 1, Platz `NeuVon` oder 0) bzw. um `TAblage` (Wegstecken, `AltArt` 1, Platz `AltNach`).
  - Breite 0,3 s vor, 0,25 s nach dem Moment.
  - Ziel = Welt-Lage der gedachten Hand des Platzes (`pelvis` × `SlotPose`).

- [ ] Schritt 1: `halter_rechts_bew`: zwei Hüft-Waffen am Körper, die rechte ziehen → im Griff-Moment `hand_r` höchstens 15 cm von der rechten Halterung; dasselbe links.
- [ ] Schritt 2: FEHLER (Hand > 15 cm).
- [ ] Schritt 3: bauen.
- [ ] Schritt 4: grün; Rückfall `h3_schlag_bew`, `hinrichtung_vorn_bew`, `sitzen_bew`.
- [ ] Schritt 5: Commit.

### Task 5: Einstellung „Waffen am Körper zeigen“

**Files:**
- Modify: `Tools/setup_menus.py` (Feld `AshShowHolster` bool true; Texte `set_holster`/`set_holster_help`)
- Modify: `Tools/add_menus.mjs` (SET `set_holster`, Seite Spiel)
- Modify: `Tools/check_menus.py` (Schlüsselliste Spiel)
- Modify: `Tools/archiv-altes-ash/add_holster.mjs` (jede Sekunde lokal `GetAshValue("set_holster")` lesen → `Zeigen`)
- Test: `halter_einstellung_bew`

- [ ] Schritt 1: Test: `SetAshValue set_holster 0` → Platz-Modelle unsichtbar, Zieh-Montage läuft weiter; danach 1 → sichtbar.
- [ ] Schritt 2: FEHLER.
- [ ] Schritt 3: bauen (`setup_menus.py`, `add_menus.mjs core widgets`, `add_holster.mjs anzeige`).
- [ ] Schritt 4: grün + `check_menus.py`.
- [ ] Schritt 5: Commit.

### Task 6: Doku + Rückfall-Ketten

- `docs/reference/bewegung-einbau.md` Abschnitt „Halterungen“: Aufbau, Stellknöpfe, Wiederherstellen.
- `docs/anleitungen/editor-einstellungen.md`: wo `SlotPose`, `ART`, `ZiehRate`, `WechselDauer`, `HueftIK` eingestellt werden.
- Rückfall in Häppchen ≤ 5: `kombo` (`h3_schlag_bew`), `sprint_angriff_bew`, `ziehen_sprintweg_bew`, `hinrichtung_hinten_bew`, `hinrichtung_speer_bew`, `sitzen_bew`, `r_halten_bew`; `check_combat.py nahkampf`, `pfeil`.
- Commit.
