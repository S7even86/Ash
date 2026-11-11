# Unbewaffneter Kampf – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ohne Waffe kämpft die Figur mit eigener leichter Kombo (Links), schweren Schlägen (Rechts), Lauf-Angriff, Blocken/Parieren mit Konter (Strg) und Kampfhaltung (R) – gesteuert vom neuen Ash-Baustein `AC_AshKampf`.

**Abweichung vom Entwurf (bewusst):** Schlag-Werte als Werte-Listen (Maps) im Bauteil statt Tabelle `DT_AshKampf` – eine neue Tabellen-Struktur lässt sich weder per Python noch per DSL anlegen (nur per Oberflächen-Klicks); Parade nutzt das vorhandene Ash-`CheckBlocking`/`AshStagger` statt eines neuen ESRPG-Eingriffs in die Schadens-Annahme; dafür ein ESRPG-Eingriff in `ItemMainInteraction`/`ItemSubInteraction` (Weiche ohne Waffe).

**Architecture:** `AC_AshKampf` (ActorComponent an `BP_AshPlayerCharacter`, Muster `AC_AshDodge`) führt eine Kombo-Zustandsmaschine im Tick (Schlag-Zeit, Weiter-Fenster, Puffer, Abbruch-Punkt) und spielt Schläge über ESRPGs Server-/Multicast-Weg (`FindInteractionPlayData` → `TryPlayMontageorAnimation`, Zeilen in `DT_AshAnimations_Player`). Treffer bleiben ESRPGs `BP_Notify_TraceDamage`; Blocken/Parade nutzen das vorhandene Ash-`CheckBlocking`/`AshStagger`; Konter = Schadens-Faktor, den der getroffene Bandit in `CalculateTakenDamage` vom Angreifer liest. Kampfhaltung = Oberkörper-Schicht im `ABP_AshFigur`.

**Tech Stack:** UE 5.8 Blueprints über Blueprint-DSL (`Tools/*.mjs`, MCP), Python im Editor (`ue_remote.py`), Run-on-Server per `Tools/ash_rpc.mjs`, Play-Prüfungen `Tools/archiv-altes-ash/check_gasp_bewegung.py` + `Tools/run_check.sh`.

**Spec:** [docs/archiv/vor-umps/superpowers/specs/2026-10-14-unbewaffneter-kampf-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-14-unbewaffneter-kampf-design.md)

## Global Constraints

- Steuerung: Links antippen = leichte Kombo L1→L4; Rechts = schwer (Stand/Sprint: H0, nach Ln: Hn, n = 1..3); Links im Sprint = Lauf-Angriff → weiter L2; Strg halten = Blocken; Strg-Treffer in den ersten 0,2 s = Parade → Konter-Fenster 1 s, Konter = doppelter Schaden; R antippen = Kampfhaltung an/aus; C = Ducken (Strg nicht mehr).
- Gilt in diesem Plan nur **ohne Waffe** (Haltung 0). Waffen behalten ESRPG-Verhalten bis zu ihren Kapiteln. Bogen: Rechts bleibt Zielen.
- Kampfhaltung: automatisch bei Schlag/Block, Ende nach 8 s ohne Schlag/Block/Treffer (Variable).
- Server entscheidet (Ausdauer, Kombo-Schritt, Parade, Konter); Montagen über ESRPGs Multicast-Weg.
- Tauchen (`Dive` auf `LeftControl`) muss weiter funktionieren.
- Kein Griff/Wurf, kein Aufladen, kein „Wumms“ (eigenes Kapitel).
- Bau-Regeln aus der Grundbewegung: `ABP_AshFigur` nur über `Tools/archiv-altes-ash/abp_bauen.sh` (speichert nur bei Erfolg); `BP_AshPlayerCharacter` erst **nach** ABP-Schritten kompilieren (veralteter Kamera-Baustein); vor jedem Skript kein Play; Play-Prüfungen nur mit Bildschirm an, wenige je Sitzung.

## Review Focus

1. **Links während Ausweichen/Block/Treffer-Reaktion** – kein Schlag, kein hängender Kombo-Zustand. Test in Task 2 (`kombo_bew`: Klick während Rolle).
2. **Ausdauer leer mitten in der Kombo** – Kombo endet sauber, keine Montage ohne Abzug. Test in Task 2.
3. **Strg im Wasser** – taucht weiter, blockt nicht. Test in Task 4 (`kblock_bew`: Strg im Becken → Tauchen).
4. **Waffe ziehen mitten in der Kombo / in Kampfhaltung** – Kombo und Kampfhaltung enden, Waffen-ESRPG übernimmt. Test in Task 5.
5. **Mitspieler sieht Schläge/Block/Haltung** – Koop-Prüfung Task 6.

---

### Task 0: Funde der Grundbewegungs-Prüfung beheben

**Files:** Modify `Tools/archiv-altes-ash/bewegung_abp.mjs` (gasp_abp: S/V-Schalter, Blendzeit-Schleife, StartNeu/StoppNeu), `Tools/archiv-altes-ash/abp_bauen.sh`, `Tools/bewegung_setup.py` (kamera_haltungen-Standard), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (gstart_bew, gstehen_bew, neu gseitstart_bew).

- [ ] **Step 1: Prüfungen zuerst.** `gseitstart_bew`: Ich-Sicht (`fp(True)`), ohne Waffe, Y (gehen), aus dem Stand rückwärts (`st["zug"]=180`) → `AshGASPStart` bleibt in 1 s nie true; loslassen → `AshGASPStopp` nie true. `gstart_bew` ergänzen: 0,5 s nach Start-Ende ist `AshGASPS{Wahl}` noch true (Kette bleibt auf der gewählten Animation). `gstehen_bew` ergänzen: zweite Unterbrechung erzwingen (`g_erzwingen` nach Ende der ersten) → andere Nummer als die erste. Laufen lassen → FAILED.
- [ ] **Step 2: Fix 1** – in der Update-DSL `SetAshGASPS{k}` = `(== (GetAshGASPStartWahl) k)` und `SetAshGASPV{k}` = `(== (GetAshGASPPivotWahl) k)` ohne `Start`/`Pivot`-Kopplung (Wahl behält ihren Wert).
- [ ] **Step 3: Fix 2** – die Blendzeit-/Neustart-Schleife am Ende von `gasp_abp` nur noch für Weichen mit Schalter `GetAshGASP`, `GetAshGASPSteht`, `GetAshGASPP1..P6` (Regex `/GetAshGASP(Steht|P[1-6])?$/`); danach S/V-Ketten-Weichen auf 0,0, Start/Stopp/StoppLauf/StoppSprint 0,2, Pivot 0,15 zurücksetzen (Schritt `gasp_blendzeiten`, setzt Pins + `Node.blendTime` wie in gasp_abp).
- [ ] **Step 4: Fix 3** – `StartNeu` (Geh-Start) und `StoppNeu` zusätzlich `(== (GetAshGASPRotationMode :self ash) 0)`.
- [ ] **Step 5: Kleinkram** – `abp_bauen.sh`: Ausgabe von `compile_blueprint` auf „error“ prüfen → nicht speichern; `kamera_haltungen`-Standard auf `30 330 8 55` (abgenommen 14.10.).
- [ ] **Step 6:** `Tools/archiv-altes-ash/abp_bauen.sh gasp_abp`, `gasp_blendzeiten`; Prüfungen `gseitstart_bew`, `gstart_bew`, `gstehen_bew`, `gwende_bew`, `gstopp_bew` → PASSED. **Commit** „Grundbewegung: Funde der Abschlussprüfung behoben“.

### Task 1: Animationen umrechnen, Zeilen, Marken

**Voraussetzung:** S7even hat auf `/Game/Sichtung/L_Sichtung_Faust` Nummern gewählt für: L1–L4, H0–H3, Lauf, Konter, Block-Schleife, Block-Treffer, Kampfhaltung (Schleife). Eintrag in `Tools/archiv-altes-ash/kampf_auswahl.txt` (`Rolle = Nr`).

**Files:** Create `Tools/archiv-altes-ash/kampf_setup.py` (Teile `umzug`, `umrechnen`, `zeilen`, `marken`, `pruefen`); Modify `DT_AshAnimations_Player` (neue Zeilen).

**Interfaces – Produces:** Animationen `/Game/Ash/Characters/Animations/Kampf/Faust/<Rolle>_MH`; Zeilen `Faust_L1..L4`, `Faust_H0..H3`, `Faust_Lauf`, `Faust_Konter`, `Faust_BlockTreffer` in `DT_AshAnimations_Player` (Kanal `DefaultSlot`, Montage aus Animation wie die `AKTIONEN`-Zeilen in `bewegung_setup.py`); Schleifen `Faust_Block_MH`, `Faust_Haltung_MH` (für das ABP, keine Zeile).

- [ ] **Step 1:** `kampf_setup.py pruefen` schreiben: alle 14 Rollen gewählt, Animation im Ash-Ordner vorhanden, Zeile vorhanden, jede Schlag-Zeile hat genau eine `BP_Notify_TraceDamage`-Marke (Block/Haltung keine) → zuerst FAILED.
- [ ] **Step 2: `umzug`** – gewählte Lager-Animationen samt Skelett/Mesh-Abhängigkeiten nach Ash: Lager-Muster `lager_migrate.py` (ganzes Paket nicht nötig, nur Abhängigkeiten der gewählten Sequenzen), Ash zu (Absprache S7even). Herkunft in `docs/reference/lager-lizenzen.md` (❓-Zeilen bleiben ❓).
- [ ] **Step 3: `umrechnen`** – automatischer Umrechner je Quell-Skelett (Muster `bewegung_setup.py gasp_umrechner`: Auto-IK-Rigs + Auto-FBIK + Pose angleichen + Mittelhand-Regel), Ziel-Ordner oben; Root Lock nur für Block/Haltung (Schleifen).
- [ ] **Step 4: `zeilen`** – Zeilen in `DT_AshAnimations_Player` (CSV-Muster `fill_data_table_from_csv_string`, Sicherung `Tools/ash_tables/backup/DT_AshAnimations_Player_vor_faust.csv`).
- [ ] **Step 5: `marken`** – Spur `AshKampf`: `BP_Notify_TraceDamage` am Schwung-Moment = schnellste Hand **oder** schnellster Fuß (Tritte), Wurzel ausgenommen (Muster `peak_hand_time`, um Füße erweitert).
- [ ] **Step 6:** `pruefen` → OK. **Commit** „Kampf Task 1: Faust-Animationen, Zeilen, Treffer-Marken“.

### Task 2: `AC_AshKampf` + leichte Kombo + Lauf-Angriff (Strg-Ducken weg)

**Files:** Create `Tools/archiv-altes-ash/add_kampf.mjs` (Schritte `bauteil`, `funktionen`, `eingabe`), Modify `Tools/archiv-altes-ash/setup_combat_components.py` (Bauteil `AshKampf` anhängen), `Ash/Config/DefaultInput.ini` (Zeile `Crouch=LeftControl` weg, über `unreal.InputSettings.remove_action_mapping` + `save_key_mappings`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`kombo_bew`).

**Interfaces – Produces:** Bauteil `AshKampf` (Klasse `/Game/Ash/Systems/Combat/AC_AshKampf`) mit
- Variablen (Standardwerte per Python): `KampfZeilen` Map<Name,Name> Rolle→Zeile; `WeiterVon`, `WeiterBis`, `Abbruch`, `Faktor`, `Ausdauer` je Map<Name,float> (Rolle → Wert); `Schlag` (Name, aktuelle Rolle, `None` = frei), `SchlagZeit` (float), `Puffer` (Name, gemerkte nächste Rolle), `AshSchadenFaktor` (float, repliziert, 1,0).
- Funktionen: `Leicht()`, `Schwer()` (lokal, rufen `ServerSchlag(Name Rolle)`), `NaechsteRolle(bool schwer) -> Name`, `Tick` (Zeit, Fenster, Puffer, Ende), `Starte(Name Rolle)` (Server: Ausdauer prüfen/abziehen, Zeile über `FindInteractionPlayData` → `TryPlayMontageorAnimation`, `AshSchadenFaktor` = Faktor), `Ende()`.
- Server-Ereignis `ServerSchlag` (Run on Server, Reliable – `ash_rpc.mjs`).

Werte (Stellknöpfe, Startwerte): Weiter-Fenster = letzte 45 % der Schlag-Länge bis Ende; Abbruch = 60 % der Länge; Faktor L 1,0 / H 1,8 / Lauf 1,3 / Konter 2,0; Ausdauer L 8 / H 15 / Lauf 10 / Konter 0.

- [ ] **Step 1: `kombo_bew`** (Muster `kampf_bew`): ohne Waffe, `AshKampf.Leicht` 4× im Abstand 0,35 s → Rollen `L1,L2,L3,L4` nacheinander (Mitschrift von `Schlag`), danach `Schlag` = None; einmal Leicht, nichts mehr → nach Schlag-Ende `None`; Leicht während Rolle (`roll()`) → kein Schlag; Rolle während L1 vor dem Abbruch-Punkt → Rolle startet erst ab dem Abbruch-Punkt (Zeit messen), danach sofort; Ausdauer auf 5 setzen → kein Schlag; Sprint + Leicht → `Lauf`, danach Leicht → `L2`; Strg (`LeftControl`) drückt nicht mehr Ducken (`IsCrouching` false), C duckt. → FAILED.
- [ ] **Step 2:** Bauteil anlegen + Variablen + Standardwerte; Funktionen per DSL. Kern der Tick-Logik (Reihenfolge wie `AshGASPUpdate`: Zwischenwerte in Variablen):

```lisp
(fn KampfTick (dt)
  (Variables|Default|SetSchlagZeit (select (== (Variables|Default|GetSchlag) None) 0.0 (+ (Variables|Default|GetSchlagZeit) dt)))
  ; Puffer im Weiter-Fenster ausführen
  (if (and (!= (Variables|Default|GetPuffer) None) (>= (Variables|Default|GetSchlagZeit) (Utilities|Map|Find (Variables|Default|GetWeiterVon) (Variables|Default|GetSchlag))))
    (CallFunction|ServerSchlag (Variables|Default|GetPuffer))
    (Variables|Default|SetPuffer None))
  ; Fenster vorbei ohne Puffer -> Kombo zu Ende
  (if (>= (Variables|Default|GetSchlagZeit) (Utilities|Map|Find (Variables|Default|GetWeiterBis) (Variables|Default|GetSchlag)))
    (CallFunction|Ende)))
```

`NaechsteRolle`: frei → schwer ? `H0` : (Sprint ? `Lauf` : `L1`); `L1/Lauf`→`L2`/`H1`; `L2`→`L3`/`H2`; `L3`→`L4`/`H3`; `L4`/`Hn`/`Konter`→ `L1`/`H0`. `Leicht()` mit offenem Konter-Fenster → `Konter`.
- [ ] **Step 2b: Abbruch-Punkt** – `AC_AshDodge.TryDodge` fragt vorher `AshKampf.DarfAbbrechen()` (`Schlag` = None oder `SchlagZeit` ≥ `Abbruch[Schlag]`); sonst Ausweichen merken und beim Erreichen des Abbruch-Punkts im `KampfTick` auslösen; beim Ausweichen `Ende()`.
- [ ] **Step 3: Eingabe ohne Waffe** – Linksklick heute: `HotbarMainAction` → ESRPG `ItemMainInteraction` → `TryAttack`. In `ItemMainInteraction` (ESRPG `BP_Character_Player`) am Anfang: Haltung 0 → `AshKampf.Leicht` und zurück (ein Eingriff, in `docs/reference/esrpg-lehren.md`). Rechts (`HotbarSubAction` → `ItemSubInteraction`) genauso → `AshKampf.Schwer`. Waffen unverändert.
- [ ] **Step 4:** `Crouch=LeftControl` aus `DefaultInput.ini` entfernen (`Dive=LeftControl` bleibt). `ash_rpc.mjs … AshKampf ServerSchlag`. Figur-BP zuletzt kompilieren/speichern.
- [ ] **Step 5:** `kombo_bew`, `kampf_bew` (Waffen unverändert), `ducken_bew` (C) → PASSED. **Commit** → **Handtest**.

### Task 3: Schwere Schläge (Rechts)

**Files:** Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`kschwer_bew`); Werte in `AC_AshKampf` (Task 2 hat die Logik schon).

- [ ] **Step 1: `kschwer_bew`**: Schwer aus dem Stand → `H0`; Leicht, Leicht, Schwer → `L1,L2,H2`; Leicht, Schwer, Leicht → `L1,H1,L1`; Sprint + Schwer → `H0`; Ausdauer nach H0 um 15 gesunken; Schaden am Test-Banditen (`AshDebugSpawner`-Muster) nach H0 ≈ 1,8 × nach L1. → FAILED (Faktor wirkt noch nicht).
- [ ] **Step 2: Schadens-Faktor** – `BP_AshEnemy_Bandit_Base.CalculateTakenDamage` überschreiben: Ergebnis × `AshKampf.AshSchadenFaktor` des Angreifers (Instigator → Pawn → Bauteil `AshKampf`, fehlt es: × 1). Ash-BP, kein ESRPG-Eingriff.
- [ ] **Step 3:** `kschwer_bew`, `kombo_bew` → PASSED. **Commit** → **Handtest**.

### Task 4: Blocken (Strg) + Parade + Konter

**Files:** Modify `Tools/archiv-altes-ash/add_kampf.mjs` (Schritt `block`), `Tools/archiv-altes-ash/add_combat.mjs`-Logik nur lesen/aufrufen (`CheckBlocking`, `AshStagger`, `AshSetBlockingMode`), `Tools/archiv-altes-ash/bewegung_abp.mjs` (Schritt `kampf_block_abp`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`kblock_bew`).

**Interfaces – Consumes:** `SetBlockingMode(bool)`, Ash-`CheckBlocking` (Parade-Fenster 0,2 s, Kegel 120°, `AshStagger` → Bandit 1,5 s betäubt), `BlockStaminaCost` 10. **Produces:** `AC_AshKampf.KonterBis` (float, Spielzeit), `AshKampf.Blockt` (bool, repliziert), ABP-Variable `AshKampfBlock`.

- [ ] **Step 1: `kblock_bew`**: Strg halten (`LeftControl`-Taste per `SetBlockingMode`-Weg der Taste) → `Blockt` true; Bandit schlägt (vorhandener Test-Banditen-Angriff) → Gesundheit unverändert, Ausdauer −10; Strg genau vor dem Treffer → Parade: Bandit betäubt, `KonterBis` > jetzt; Leicht im Fenster → Rolle `Konter`, Schaden ≈ 2 × L1; Strg im Wasserbecken (`into_water`) → taucht, `Blockt` false. → FAILED.
- [ ] **Step 2:** `LeftControl`-Tastenknoten (`Input|KeyboardEvents|LeftControl`, **Consume Input aus**, sonst stirbt `Dive`) → nicht schwimmend und Haltung 0: gedrückt `SetBlockingMode true`, losgelassen `false`; `Blockt` setzen; Kampfhaltung an.
- [ ] **Step 3:** In `AshStagger` (Ash) zusätzlich `AshKampf.KonterBis = Spielzeit + 1,0`; `NaechsteRolle` gibt bei offenem Fenster `Konter`.
- [ ] **Step 4:** ABP: Block-Schleife `Faust_Block_MH` als Oberkörper-Schicht (ab `spine_01`, Muster `gasp_beine`) solange `AshKampfBlock`; Block-Treffer über Zeile `Faust_BlockTreffer` (in `HitBlocked`-Weg: Zeile für Haltung 0 setzen). `Tools/archiv-altes-ash/abp_bauen.sh kampf_block_abp`.
- [ ] **Step 5:** `kblock_bew`, `kombo_bew`, `wasser_neu_bew` → PASSED. **Commit** → **Handtest**.

### Task 5: Kampfhaltung (R)

**Files:** Modify `Tools/archiv-altes-ash/add_kampf.mjs` (Schritt `haltung`), `Tools/archiv-altes-ash/bewegung_abp.mjs` (Schritt `kampf_haltung_abp`; R-Weg aus Schritt `r_halten`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`khaltung_bew`).

**Interfaces – Produces:** `AC_AshKampf.Haltung` (bool, repliziert), `HaltungBis` (Spielzeit), `HaltungDauer` 8,0; ABP-Variable `AshKampfHaltung` + `AshKampfHaltungAlpha` (FInterpTo 8).

- [ ] **Step 1: `khaltung_bew`**: R antippen (ESRPG `Reload` gedrückt/losgelassen < 0,5 s) ohne Waffe → `Haltung` true; nochmal → false; Leicht → true, nach 8,5 s ohne Kampf → false; Strg → true; R **halten** mit Waffe steckt weiter weg (`wechsel_bew`-Muster); Waffe ziehen in Kampfhaltung → `Haltung` false; Waffe ziehen mitten in L2 → `Schlag` = None (Kombo endet), Waffen-Angriff danach normal. → FAILED.
- [ ] **Step 2:** R antippen: im ESRPG-`Inputs`-Weg aus `r_halten` beim Loslassen, solange der 0,5-s-Zeitgeber noch läuft und Haltung 0 → `AshKampf.HaltungUmschalten` (Server-Weg). Auto-Start in `Starte`/Block; Ende im `KampfTick` (`Spielzeit > HaltungBis`) und bei Haltung ≠ 0.
- [ ] **Step 3:** ABP: Oberkörper-Schicht `Faust_Haltung_MH` mit Gewicht `AshKampfHaltungAlpha` (nach der Waffen-Schicht, Muster `gasp_beine`), Unterbrechungen im Stand aus, solange Kampfhaltung. `Tools/archiv-altes-ash/abp_bauen.sh kampf_haltung_abp`.
- [ ] **Step 4:** `khaltung_bew`, `gstehen_bew`, `wechsel_bew` → PASSED. **Commit** → **Handtest**.

### Task 6: Koop + Abschluss

- [ ] **Step 1:** Voraussetzung: S7even hat `AshServerGehen`/`AshServerJoggen` auf Run on Server gestellt (Anleitung „Geh-Taste Y“). `koop_bew` erweitern: Gast schlägt L1–L3, blockt, Kampfhaltung → Host sieht Montagen/Block-Schicht/Haltung; Gast geht (Y) ohne Zurückspringen. Bildschirm an, 1 Lauf.
- [ ] **Step 2:** `docs/reference/kampf-einbau.md` (Aufbau, Werte, Stellknöpfe, Werkzeuge), `docs/anleitungen/editor-einstellungen.md` (wo die Kampf-Werte stehen), `docs/reference/esrpg-lehren.md` (ItemMainInteraction/ItemSubInteraction-Weiche). **Commit**, Abschluss-Prüfung durch frischen Prüfer.
