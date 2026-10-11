# GASP-Probe – Bericht (Entwurf, Stand 11.10.2026 nachts)

Ziel: herausfinden, ob GASPs Motion Matching (Epic Game Animation Sample 5.8) die Bewegung von Ash übernehmen kann,
ohne ESRPG zu zerlegen – und was das kostet. Wegwerf-Aufbau auf Zweig `spike-gasp`, Ordner `/Game/Ash/Dev/Spike/GASP`
(git-ignoriert), GASP-Dateien unter `/Game/Vendor/GASP` (git-ignoriert, 1644 Dateien, 3,1 GB).

## Aufbau der Probe

| Teil | Was |
|---|---|
| `BP_AshSpike_GASPChar` | Kind von `BP_AshPlayerCharacter` – alles von ESRPG/Ash bleibt (Inventar, Kampf, Tod, Wasser …) |
| `GASPPuppet` | versteckte UEFN-Puppe an der Figur, läuft GASPs eigenes `SandboxCharacter_CMC_ABP` (Motion Matching) |
| `ABP_AshSpike_MH` | Animations-Blueprint des MetaHuman-Körpers: Pose der Puppe live umrechnen → Slot `UpperBody` (ab `spine_01`) → `DefaultSlot` |
| `RTG_AshSpike_UEFN_To_MH` + `IK_AshSpike_UEFN` | Umrechner Puppe → MetaHuman (Bein-Kette bis zum Fußballen, sonst Einsinken/abgeknickter Fuß) |
| GASPs ABP angepasst | liest Tempo/Beschleunigung/Boden/Luft/Ducken direkt aus der Figur statt über GASPs Figur-Schnittstelle |
| Drehung | Probe-Figur dreht in Laufrichtung (GASP-Art) statt zur Kamera (ESRPG-Art), GASPs Beschleunigung 800 / Reibung 5 / Bremsen 500–2000 |
| 10 Epic-Plugins | PoseSearch, Chooser, BlendStack, AnimationWarping, MotionWarping, AnimationLocomotionLibrary, CurveExpression, DrawDebugLibrary, Mover, MovieSceneAnimMixer (+ GASPs Konsolenvariablen) |

## Messungen (automatische Prüfung `check_gasp_spike.py`, 1 Spieler)

| | GASP-Probe | Normale Figur |
|---|---|---|
| Bilder/s beim Gehen | 76–86 | 78–88 |
| Becken im Stand | 91,4 cm | 94,2 cm |
| Fußballen über Boden | +0,4 cm | −0,7 cm |
| Körper-Fuß neben Puppen-Fuß beim Gehen | Ø 4 cm (max 9) | – |
| Rolle (ESRPG, Wurzelbewegung) | 353 cm | 358 cm |
| Schwerthieb / Trinken (Oberkörper-Slot) | laufen über die Bewegung | laufen |
| Ducken (Becken) | 91 → 43 cm | 94 → 55 cm |

## Handtest S7even (11.10. nachts)

- eingesunken + Fuß abgeknickt → **behoben** (Bein-Kette bis Fußballen, wie damals bei Jess)
- Ducken/Schleichen fehlte → **behoben**; „die Duck- und Schleich-Animation von GASP finde ich gut“
- schief und rückwärts laufen beim Lenken mit der Kamera → Ursache: ESRPG dreht die Figur immer zur Kamera, GASP liest
  das als Seitwärts-/Rückwärtsgehen → **umgebaut** auf GASP-Drehung, *noch nicht im Play geprüft*
- „fühlt sich noch nicht ganz so an wie in GASP“ → GASPs Bewegungswerte jetzt übernommen, *Handtest offen*
- Fackel-Idle fehlt → offen (siehe Lücken)

## Lücken / Arbeit für den echten Einbau

1. **Gegenstands-Haltungen (Fackel, Bogen, Werkzeuge, Waffen):** ESRPGs `ABP_Jess_MH` hat je Gegenstand eine
   Oberkörper-Schicht (`BS_Jess_IdleRun_Upper_<Gegenstand>_MH`, 25 Stück) plus Zustände (Schlafen, Angeln, Zielen,
   Tod, Kampf). Die Probe hat nur die Montage-Slots. **Vorschlag „Hybrid“:** eine Kopie von `ABP_Jess_MH` behalten und
   nur die Bein-/Grundbewegung durch GASPs umgerechnete Pose ersetzen → alle ESRPG-Haltungen und Zustände bleiben.
2. **Fußschritte:** ESRPG löst Schritte über `BP_Notify_Footstep` in 49 Jess-Animationen aus; GASPs 736 Animationen
   haben eigene Marken (`BP_AnimNotify_FoleyEvent_*`, ~10 Klassen, gemeinsame Elternklasse). Lösung: GASPs Eltern-Marke
   ruft ESRPGs Schritt-Logik auf (eine Stelle statt 736 Animationen).
3. **Drehung im Kampf:** GASP-Art (in Laufrichtung) fühlt sich beim Laufen richtig an; für Schwertkampf/Zielen kann
   GASP auf „Strafe“/„Aim“ umschalten (Figur zur Kamera). Entscheidung mit S7even nötig.
4. **Ducken-Wert:** `E_Stance` gibt es in ESRPG und GASP gleich benannt → in der Probe mit einem Hand-Knoten gelöst;
   beim echten Einbau GASPs Enum umbenennen.
5. **Plugins:** GASPs ABP verlangt u. a. `Mover` und `MovieSceneAnimMixer` (experimentell), obwohl wir Mover nicht
   nutzen. Beim echten Einbau prüfen, ob die Verweise aus einer eigenen Kopie entfernt werden können.
6. **Größe:** 3,1 GB für das „Gehirn“ inkl. ~500 Animationen; Datenbanken für Sprung/Traversal/Slide könnten raus.

## Noch nicht geprüft (braucht S7even am Bildschirm)

- Drehung neu (in Laufrichtung) im Play + Handtest Gefühl
- Ich-Sicht (V): Kamera-Wackeln mit GASP-Bewegung
- Koop (2 Spieler, Listen-Server): läuft der andere Spieler sauber? (GASP ist nicht für Netzspiel gebaut; Bewegung
  der Mitspieler entsteht aus der replizierten Geschwindigkeit – muss gemessen werden)
- Fackel-Haltung mit Hybrid-ABP

## Empfehlung (vorläufig)

**GASP für die Bewegung: ja, als Hybrid** – vorausgesetzt Koop und Ich-Sicht bestehen.
Begründung: Die Kopplung an ESRPG hält (Montagen, Rolle, Ducken, Tod-/Kampf-Logik unverändert), Bildrate gleich,
Umrechnung auf den MetaHuman sauber, S7even mag GASPs Bewegungen.
Gegen eine reine GASP-Figur: ESRPGs Haltungen/Zustände müssten alle neu gebaut werden.

**Aufwand Teilprojekt „Bewegung“ (Schätzung):** ca. 4–6 Arbeitstage
- Hybrid-ABP (Kopie `ABP_Jess_MH` + GASP-Grundbewegung) 1–1,5 Tage
- Drehung/Kampf-Ausrichtung (GASP-Art ↔ zur Kamera) 1 Tag
- Fußschritt-Brücke 0,5 Tage
- Koop-Messung und Netz-Glättung der Mitspieler 1–2 Tage
- Aufräumen (nur nötige GASP-Teile, Enum-Konflikt, Plugins) 0,5–1 Tag
- Prüfungen + Handtests laufend

## Nachtrag 11.10. (Stand, wo es weitergeht)

- **Zweig:** alles Bauen der Probe liegt auf `spike-gasp` (letzter Commit `fe27e3741`); `phase0-fundament` ist unverändert.
  Weitermachen: `git switch spike-gasp`, Ash neu starten (Plugins + GASP-Konsolenvariablen), Prüfung
  `Tools/run_check.sh "Tools/check_gasp_spike.py laufen" ASH-GASPSPIKE` (Vergleich: `… normal`). Figurenwahl für Handtests
  nur im Speicher an `BP_AshGameInstance.PlayerCharacterClass` umstellen, nicht speichern.
- **Wichtiger Nebenbefund:** ESRPG spielt Angriffe über den Slot `Shooting`, Blocks über `Blocking`, Sprünge über `StateSlot`.
  Das Probe-ABP hat nur `UpperBody` + `DefaultSlot` → Schwerthiebe aus dem Spiel wären mit der Probe-Figur unsichtbar
  (die Prüfung legte den Hieb direkt in `UpperBody`). Das stützt den Weg **Mischform**: Kopie von `ABP_Jess_MH`, darin nur
  Beine/Grundbewegung durch GASPs umgerechnete Pose ersetzen.
- **Offen (Play, mit S7even am Bildschirm):** neue Drehung (GASP-Art), Gefühl, Ich-Sicht, Koop (2 Spieler, Proxies),
  Fußschritt-Brücke (GASP `BP_AnimNotify_FoleyEvent` → ESRPG `BP_Notify_Footstep`), Fackel-Haltung über die Mischform.
- **Lehren (Probe):** Chooser-Tabellen von GASP verlangen genau die Klasse `SandboxCharacter_CMC_ABP` (keine Kopie) →
  Original in `Vendor/GASP` angepasst; `RetargetPoseFromMesh` findet die Puppe erst im Update (bei InitializeAnimation
  noch nicht angemeldet → T-Pose); Bein-Kette der Puppe bis zum Fußballen wie bei `IK_MH_IKRig` (sonst Einsinken/Fuß);
  `E_Stance` gibt es in ESRPG und GASP gleich benannt → Ducken über einen von Hand gesetzten Select-Knoten.

## Handtest 2 (S7even 11.10. abends, Drehung GASP-Art)

Automatische Prüfung vorher: Drehung in Laufrichtung wirkt (90°), Rolle 389 cm, Ducken 91→43 cm, 89 Bilder/s; ein Bild mit 37 cm Fuß-Abstand
Körper/Puppe (beim sofortigen 90°-Eindrehen).
- „ganz okay“, aber **W halten + schnell A/D wechseln verzerrt** → Ursache vermutlich sofortige Drehung (Drehrate −1) – Körper-Umrechnung hinkt
  ein Bild nach. Nächster Schritt: begrenzte Drehrate (~540°/s) + Prüfung mit A/D-Wechsel.
- **Lenken mit der Kamera: läuft an der eigenen Figur noch manchmal schief/rückwärts** → noch etwas dreht die Figur zur Kamera zurück
  (ESRPG beim Kämpfen/Zielen? Kamera-Logik `AC_AshCameraMode`?). Nächster Schritt: Messung je Bild (Gier der Figur, Steuer-Gier,
  Geschwindigkeits-Richtung, GASP RotationMode) beim Lenken, Verursacher finden.

## Handtest 3 (S7even 11.10. spät) – Verzerren und Schief-Laufen behoben, Ich-Sicht + Koop ok

Neue Messung `check_gasp_spike.py lenken` (W + Kamera lenken 90°/s, dann W + A/D alle 0,25 s), je Bild Gier von Kapsel, Laufrichtung,
Kamera, Wurzelknochen von Puppe und Körper, Dreh-Schalter.
- **Kein Zurückdrehen zur Kamera:** Dreh-Schalter blieben die ganze Zeit „zur Laufrichtung“ – ESRPG greift nicht ein.
- **Verzerren = Reihenfolge:** Der Körper nahm die Puppen-Pose vom letzten Bild. Nach jedem A/D-Wechsel war er 1–2 Bilder um genau 90°
  verdreht (GASP gleicht die sofortige Kapsel-Drehung in der Puppen-Wurzel aus, der Körper bekam den Ausgleich zu spät), Fuß bis 104 cm
  neben dem Puppen-Fuß. **Fix:** Körper wartet auf die Puppe (`AddTickPrerequisiteComponent` in `AshSpikeGASPMove`) → max 7 cm.
- **Schief/rückwärts:** sichtbare Figur bis 119° zur Laufrichtung, 11 Bilder rückwärts. **Fix:** Drehrate am Boden 540°/s statt sofort
  → max 39°, 0 Bilder rückwärts.
- Vergleich (sichtbare Figur zu Laufrichtung, Mittel): Kamera-Lenken Probe 37° / ESRPG 19°; A/D Probe 17° / ESRPG 30°. Rest beim
  Kamera-Lenken = träge GASP-Beschleunigung (800), Laufrichtung hinkt nach.
- **Handtest S7even:** Verzerren, Schief-Laufen, Ich-Sicht (V) und Koop (2 Fenster, Listen-Server) „ok“.
- Neue Funde: Handhaltung nicht gut, kein Schwimmen (beides erwartet: Probe hat keine ESRPG-Gegenstands- und Schwimm-Zustände →
  Mischform); „aus dem Wasser ans Land stand ich erhöht“ → Messung `wasser`: am Rand des Testbeckens wechselt die Figur
  Gehen/Fallen/Schwimmen hin und her und bleibt im Schwimm-Modus über dem Rand hängen. **Die normale Figur macht dasselbe**
  (`wasser_normal`) – kein GASP-Fehler, sondern Beckenrand/Wasserfläche; bei der Probe fällt es auf, weil sie dabei steht statt zu schwimmen.
  Zurück an Land steht die Figur wie vorher (Becken/Fuß ±0,3 cm).

**Ergebnis:** Probe bestanden. Nächster Schritt: Bauplan Mischform (Kopie `ABP_Jess_MH` + GASP-Grundbewegung, Reihenfolge Körper nach
Puppe, Drehrate 540, ESRPG-Schwimmen/Haltungen/Slots bleiben, Fußschritt-Brücke, Enum-Konflikt, Plugins).
