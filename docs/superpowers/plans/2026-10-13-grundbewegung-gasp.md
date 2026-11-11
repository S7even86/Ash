# Grundbewegung mit GASP – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Die Spielfigur bewegt sich ohne Gegenstand komplett mit GASP-Animationen (Stehen mit Unterbrechungen, Gehen/Rennen/Sprinten, Schleichen), mit GASP-Tempo, Kamera-Test-Schaltern und Übergängen Stufe 2.

**Architecture:** GASP-Animationen werden einmal fest auf den MetaHuman umgerechnet (`RTG_AshUEFN_To_MH`) und in zwei klassische Blend Spaces gelegt. In `ABP_AshFigur` kommt ein GASP-Zweig vor den Zwischenspeicher `AshVorOberkoerper` – gleiches Muster wie der Bogen-Zweig (`bewegung_abp.mjs bogen_abp`): Weiche, eigener `DefaultSlot`, Update-Funktion am Ende von `AshUpdate`. Kein Motion Matching, keine Puppe.

**Tech Stack:** UE 5.8 Python (`ue_remote.py`), Blueprint-DSL über Epic Unreal MCP (`bewegung_abp.mjs`), Play-Prüfungen `check_gasp_bewegung.py` + `run_check.sh`.

**Spec:** [docs/archiv/vor-umps/superpowers/specs/2026-10-13-grundbewegung-gasp-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-13-grundbewegung-gasp-design.md)

## Global Constraints

- Tempo: Gehen 206, Rennen 515 (normal), Sprinten 721, Schleichen 232, schnelles Schleichen 325 (GASP-Crouch mit Rate 1,4). Bogen bleibt 200.
- Quelle nur `Ash/Content/Vendor/GASP/Characters/UEFN_Mannequin/Animations` (`M_Neutral_*`), Ziel `/Game/Ash/Characters/Animations/Bewegung/GASP_MH/<Name>_MH`.
- Alle Läufe `force_root_lock = True` (GASP ist nicht an Ort und Stelle).
- Bogen-Zweig (Haltung 4), Jess-Schicht, Montagen/Kanäle (`DefaultSlot`, `UpperBody`, `StateSlot`) bleiben unverändert.
- Ich-Sicht: keine Steh-Unterbrechungen. Koop: Unterbrechung nicht repliziert.
- Vor jedem Skript: kein Play (`bewegung_setup.py` bricht selbst ab). Keine Play-Ketten bei aus­geschaltetem Bildschirm, ≤3 Zwei-Spieler-Läufe je Sitzung.
- Nach jedem Task: S7even-Handtest, erst dann der nächste Task (außer Task 1).
- EventGraph eines ABP nie neu schreiben, nur anhängen (AnimNotify-Ereignisse). Knoten-Suchen auf eigene Knoten eingrenzen.

## Review Focus

1. **Unterbrechung + Losrennen im selben Moment** – erwartet: Unterbrechung blendet in 0,25 s aus, kein Ruck, kein Weiterspielen beim Laufen. Test in Task 2 (`gstehen_bew` Schritt „anlaufen während Unterbrechung“).
2. **Montage während GASP-Zweig** (Rolle, Angriff, Sitzen, Ziehen) – erwartet: sichtbar wie heute. Test in Task 2/3 (`roll`, `swing` in `glaufen_bew`).
3. **Ich-Sicht im Stand > 15 s** – erwartet: Kamera ruhig, keine Unterbrechung. Test in Task 2.
4. **Schräg rückwärts / Richtungswechsel 180° im Rennen** – erwartet: keine Fuß-Verdreher (Blend Space hat −180 und 180). Test in Task 3 (`lenk_on`-Muster).
5. **Fußrutschen** bei allen drei Tempi – erwartet: Standfuß-Geschwindigkeit < 25 % des Tempos. Test in Task 3 und 5.

---

### Task 1: GASP umrechnen + Blend Spaces

**Files:**
- Modify: `Tools/bewegung_setup.py` (neue Teile `gasp_umrechner`, `gasp_umrechnen`, `gasp_bs`, `gasp_pruefen` am Ende)

**Interfaces:**
- Produces: Ordner `B + "/GASP_MH"`, Blend Spaces `B/BS_AshGASP_Bewegung` (X `Direction(Degree)` −180..180, Y `GroundSpeed(Length)` 0..800) und `B/BS_AshGASP_Schleichen` (Y 0..400), Hilfsfunktion `gasp_retarget(names) -> list[str]` (Paketpfade).

- [ ] **Step 1: Prüfung zuerst** – Teil `gasp_pruefen` schreiben: erwartet 7 Steh-, 16 Lauf-, 3 Sprint-, 9 Duck-Animationen in `GASP_MH`, alle Läufe mit Root Lock, beide Blend Spaces mit 26 bzw. 23 Proben ohne leere Animation, Zuordnung im Umrechner ohne „Metacarpal“-Quelle und `Neck`/`Head` getrennt.

```python
G = "/Game/Vendor/GASP/Characters/UEFN_Mannequin/Animations"
GMH = B + "/GASP_MH"
D8 = {"F": 0, "FL": -45, "FR": 45, "LL": -90, "RR": 90, "BL": -135, "BR": 135, "B": 180}
GASP_SET = {
    "Idle": ["M_Neutral_Stand_Idle_Loop"] + [f"M_Neutral_Stand_Idle_Break_v0{i}" for i in range(1, 7)],
    "Walk": [f"M_Neutral_Walk_Loop_{d}" for d in D8], "Run": [f"M_Neutral_Run_Loop_{d}" for d in D8],
    "Sprint": ["M_Neutral_Sprint_Loop_F", "M_Neutral_Sprint_Loop_FL", "M_Neutral_Sprint_Loop_FR"],
    "Crouch": ["M_Neutral_Crouch_Idle_Loop"] + [f"M_Neutral_Crouch_Loop_{d}" for d in D8],
}
TEMPO = {"Walk": 206, "Run": 515, "Sprint": 721, "Crouch": 232}

if PART == "gasp_pruefen":
    bad = []
    for k, names in GASP_SET.items():
        for n in names:
            s = unreal.load_asset(f"{GMH}/{n}_MH")
            if not s: bad.append(f"fehlt {n}_MH"); continue
            if k != "Idle" and "Idle" not in n and not s.get_editor_property("force_root_lock"): bad.append(f"kein Root Lock {n}")
    for bs, want in (("BS_AshGASP_Bewegung", 26), ("BS_AshGASP_Schleichen", 23)):
        a = unreal.load_asset(f"{B}/{bs}")
        smp = a.get_editor_property("sample_data") if a else []
        if len(smp) != want or any(not x.get_editor_property("animation") for x in smp): bad.append(f"{bs}: {len(smp)} Proben")
    rc = unreal.IKRetargeterController.get_controller(unreal.load_asset(B.replace("/Bewegung", "/GASP") + "/RTG_AshUEFN_To_MH"))
    tc = unreal.IKRigController.get_controller(unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig"))
    for c in tc.get_retarget_chains():
        n = str(c.get_editor_property("chain_name")); src = str(rc.get_source_chain(n))
        if "Metacarpal" in n and src != "None": bad.append(f"Kette {n}<-{src}")
    if bad: fail("; ".join(bad))
    print(TAG, "gasp_pruefen OK")
```

- [ ] **Step 2: laufen lassen → FAILED** (`ue_remote.py "G:/Game/Tools/bewegung_setup.py gasp_pruefen" --project Ash`, erwartet „fehlt …“).
- [ ] **Step 3: Teil `gasp_umrechner`** – Muster Teil `bogen_umrechner` (Zeile ~1673): `RTG_AshUEFN_To_MH` laden, Metacarpal-Ketten auf Quelle `None`, `Neck`←`Neck`, `Head`←`Head` (falls UEFN-Rig nur eine Kopf-Kette hat: Kette `Neck` im `IK_AshUEFN` auf `neck_01` anlegen wie `IK_AshManny`), speichern, Zuordnung drucken.
- [ ] **Step 4: Teil `gasp_umrechnen`** – `duplicate_and_retarget` wie `retarget()`, aber Quelle `SKM_UEFN_Mannequin` (`/Game/Vendor/GASP/Characters/UEFN_Mannequin/Meshes/`), Umrechner `RTG_AshUEFN_To_MH`, Ziel `GMH`, Suffix `_MH`, `overwrite=True` (nie löschen – hängt Ash). Danach Root Lock für alle Nicht-Steh-Animationen, Fußschritt-Marken: Teil `schritte` auf `GMH` laufen lassen (Pfad als Argument ergänzen; KINDS um `_Sprint_`→3 erweitern).
- [ ] **Step 5: Teil `gasp_bs`** – Blend Spaces wie `Tools/archiv-altes-ash/lager_bs_vergleich.py` (Proben: Stehen bei −180/−90/0/90/180 mit Tempo 0; je Gangart 8 Richtungen + B bei −180; Sprint F/FL/FR; Schleichen schnell = dieselben 8+1 Crouch-Proben bei 325 mit `rate_scale` 1,4). Danach `open_editor_for_assets` → speichern → `close_all_editors_for_asset` (Raster-Falle).
- [ ] **Step 6: `gasp_pruefen` → OK.** Zusätzlich `bewegung_setup.py kopf M_Neutral_Run_Loop_F_MH` (Kopf dreht nicht doppelt) und Fingerbild wie `bogen_kette_bew`.
- [ ] **Step 7: Commit** `git add Tools/bewegung_setup.py Ash/Content/Ash/Characters/Animations/Bewegung/GASP_MH Ash/Content/Ash/Characters/Animations/Bewegung/BS_AshGASP_* Ash/Content/Ash/Characters/Animations/GASP` → „Grundbewegung Task 1: GASP auf MetaHuman umgerechnet + Blend Spaces“.

### Task 2: Stehen (Grundhaltung + Unterbrechungen)

**Files:**
- Modify: `Tools/archiv-altes-ash/bewegung_abp.mjs` (neuer Schritt `gasp_abp`), `Tools/bewegung_setup.py` (Teil `gasp_zufall`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `gstehen_bew`)
- Modify (Asset): `ABP_AshFigur`

**Interfaces:**
- Consumes: `GASP_MH/M_Neutral_Stand_Idle_*_MH`, `BS_AshGASP_Bewegung`.
- Produces: ABP-Variablen `AshGASP` (bool), `AshGASPSteht` (bool), `AshGASPIchSicht` (bool); Funktion `AshGASPUpdate`; Knoten `RandomSequencePlayer` (Name `AshGASPStehen`).

- [ ] **Step 1: Prüfung `gstehen_bew`** (Muster `stehen_bew`): Figur 20 s still → mindestens 1 Unterbrechung gespielt (aktive Sequenz am Körper-ABP enthält `Idle_Break`), nie zweimal dieselbe hintereinander; dann `walk_on()` während einer Unterbrechung → nach 0,3 s keine `Idle_Break` mehr aktiv; `fp(True)` + 20 s → keine Unterbrechung; Rolle (`roll()`) im Stand sichtbar (Hand weicht ab). Laufen lassen → FAILED.
- [ ] **Step 2: `gasp_abp`** – wie `bogen_abp`: vor `AshVorOberkoerper` eine `BlendPosesbybool` (Schalter `AshGASP`; wahr = GASP-Zweig mit eigenem `Slot'DefaultSlot'`, falsch = bisheriger Eingang inkl. Bogen-Zweig). GASP-Zweig: `BlendPosesbybool` (Schalter `AshGASPSteht`, Blendzeit 0,25) zwischen `RandomSequencePlayer` und `BlendspacePlayer'BS_AshGASP_Bewegung'` (X `Direction(Degree)`, Y `GroundSpeed(Length)`); die Steh-Seite selbst ist `BlendPosesbybool` (`AshGASPIchSicht`) zwischen `Play'M_Neutral_Stand_Idle_Loop_MH'` und dem Zufallsspieler. Funktion `AshGASPUpdate` an `AshUpdate` anhängen:

```lisp
(fn AshGASPUpdate ()
  (bind js <Cast ABP_AshJessSchicht wie in bogen_abp>)
  (Variables|Default|SetAshGASP (and (== (Class|ABPAshJessSchicht|GetAshHaltung :self js) 0) (not (Variables|Default|GetIsInAir))))
  (Variables|Default|SetAshGASPSteht (< (Variables|Default|GetGroundSpeed(Length)) 5.0))
  (Variables|Default|SetAshGASPIchSicht <ESRPG-Ich-Sicht-Wert; Name vorher mit `node Tools/archiv-altes-ash/bewegung_abp.mjs lesen` aus ABP_AshJessSchicht holen>))
```

- [ ] **Step 3: `gasp_zufall`** (Python) – Einträge des `RandomSequencePlayer` setzen: Grundhaltung `chance_to_play` 1,0, `min/max_loop_play_count` so dass 8–15 s (Schleifenlänge messen, aufrunden), 6 Unterbrechungen je Chance 1/6, 1 Durchlauf, `blend_in` 0,25; `shuffle_mode` an (keine Wiederholung). Werte als Konstanten oben im Teil. Falls die Einträge per Python nicht setzbar sind: eigener Zähler in `AshGASPUpdate` (Zeit seit Stillstand, Zufallszeit 8–15 s, Index ≠ letzter) + `Play`-Knoten mit `Sequence`-Pin – im Ledger notieren.
- [ ] **Step 4: `gstehen_bew` → PASSED**, dazu `stehen_bew`, `kampf_bew`, `haltung_bew` (Bogen unverändert) PASSED.
- [ ] **Step 5: Commit** „Grundbewegung Task 2: Stehen GASP Neutral mit Unterbrechungen“ → **Handtest S7even** (Stehen, Unterbrechungen, Ich-Sicht, Losgehen).

### Task 3: Bewegen + Tempo (ohne Gegenstand)

**Files:** Modify `Tools/bewegung_setup.py` (Teil `tempo`: Werte), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `glaufen_bew`), ESRPG-Schrittart-Grenzen falls im Fußschritt-Bauteil fest.

**Interfaces:** Consumes `BS_AshGASP_Bewegung`, `AshGASP`. Produces Tempo-Werte an `BP_AshPlayerCharacter`.

- [ ] **Step 1: `glaufen_bew`**: je Gehen (Umschalten), Rennen, Sprinten 3 s geradeaus → Tempo an der Figur ±5 (206/515/721), Standfuß-Geschwindigkeit < 25 % (Muster `schleich_schritte_bew`/`fuss_tempo`), aktive Animation aus `GASP_MH`; 180°-Wende im Rennen ohne Verdreher (Hüft-Gier folgt in < 0,5 s); Schwerthieb-Montage im Lauf sichtbar; Fußschritt-Töne kommen (`steps_on/watch`). Laufen → FAILED.
- [ ] **Step 2:** Teil `tempo`: `WANT_V = {"WalkSpeed": 206.0, "RunSpeed": 515.0, "SprintSpeed": 721.0}`, Kommentar auf GASP ändern; `tempo setzen`. Bogen-Tempo 200 prüfen (`bogen_dreh_bew`). Schrittart-Grenzen: Gehen ≤ 300, Rennen ≤ 600, sonst Sprint.
- [ ] **Step 3:** `glaufen_bew`, `laufen_bew`, `souls_bew`, `schritte_bew`, `bogen_dreh_bew` → PASSED.
- [ ] **Step 4: Commit** „Grundbewegung Task 3: GASP-Bewegen + GASP-Tempo“ → **Handtest**.

### Task 4: Beine GASP mit Einhand/Zweihand

**Files:** Modify `Tools/archiv-altes-ash/bewegung_abp.mjs` (`gasp_beine`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`gbeine_bew`).

**Interfaces:** Consumes GASP-Zweig aus Task 2. Produces `AshGASP` wahr auch bei Haltung 1/2 (Beine), Oberkörper ab `spine_01` aus dem bisherigen Eingang.

- [ ] **Step 1: `gbeine_bew`**: Schwert (1) und Speer (2) ausrüsten, laufen → Becken/Füße folgen GASP (Fußhöhe-Verlauf wie ohne Gegenstand ±3 cm), Hände in der Paket-Haltung (Hand-Abstand zur Waffe wie heute), Angriff + Ziehen sichtbar. → FAILED.
- [ ] **Step 2:** `AshGASP` = Haltung 0/1/2 und nicht in der Luft; im GASP-Zweig bei Haltung 1/2 `Layeredblendperbone` (Basis GASP, Oberkörper = bisheriger Eingang, Filter `spine_01`, wie `AshZiehen`).
- [ ] **Step 3:** `gbeine_bew`, `kampf_bew`, `wechsel_bew` → PASSED. **Commit** „Task 4: GASP-Beine mit Waffe“ → **Handtest**.

### Task 5: Schleichen langsam + schnell

**Files:** Modify `Tools/archiv-altes-ash/bewegung_abp.mjs` (`gasp_schleichen`), `BP_AshPlayerCharacter` (geduckt + Sprint-Taste = schnell), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (`gschleich_bew`).

- [ ] **Step 1: `gschleich_bew`**: ducken, laufen → Tempo 232 ±5; ducken + Sprint halten → 325 ±5, bleibt geduckt; Standfuß < 25 %; Steh-Pose geduckt = `M_Neutral_Crouch_Idle_Loop_MH`. → FAILED.
- [ ] **Step 2:** im GASP-Zweig `BlendPosesbybool` (`AshIsCrouching`) mit `BlendspacePlayer'BS_AshGASP_Schleichen'`; `max_walk_speed_crouched` 232, im Figur-Tick: geduckt und Sprint gedrückt → 325, sonst 232 (repliziert über die Bewegungskomponente, kein eigenes RPC nötig, falls ESRPG Sprint schon repliziert – sonst `ash_rpc.mjs`-Muster).
- [ ] **Step 3:** `gschleich_bew`, `ducken_bew` → PASSED. **Commit** „Task 5: GASP-Schleichen“ → **Handtest**.

### Task 6: Kamera-Test-Schalter

**Files:** Modify `BP_AshPlayerCharacter` (Tasten F5/F6/F7, Variablen), `Tools/archiv-altes-ash/bewegung_abp.mjs` (`kamera_schalter`), `docs/anleitungen/editor-einstellungen.md` (wo die Werte stehen).

- [ ] **Step 1:** Variablen (Instanz-editierbar, Kategorie „Ash Kamera Test“): `AshKamNachziehen` bool, `AshKamLag` 8,0; `AshKamSprint` bool, `AshKamSprintFOV` 6,0, `AshKamSprintArm` 40,0; `AshKamSchulter` bool, `AshKamArmPlus` 60,0, `AshKamSeite` 45,0.
- [ ] **Step 2:** Tasten F5/F6/F7 schalten je bool + `PrintString` „Nachziehen: AN/AUS“ (2 s). Tick: Werte weich (Interp 6) auf Kamera-Arm/Kamera; nur Schulter-Sicht.
- [ ] **Step 3:** Prüfteil `kamera_test_bew`: jede Taste per Python-Aufruf umschalten → Arm-Länge/FOV/Lag ändern sich in die erwartete Richtung, Ich-Sicht unverändert. PASSED. **Commit** → S7even testet und nennt Werte; danach feste Werte, Tasten raus (eigener kleiner Commit).

### Task 7: Stufe 2 – Drehen auf der Stelle

**Files:** Modify `Tools/bewegung_setup.py` (`gasp_umrechnen` um `M_Neutral_Stand_Turn_*` + `M_Neutral_Crouch_Idle_Turn_*` erweitern), `Tools/archiv-altes-ash/bewegung_abp.mjs` (`gasp_drehen`), `check_gasp_bewegung.py` (`gdrehen_bew`).

- [ ] **Step 1: `gdrehen_bew`**: Figur steht, Ziel-Blickrichtung um 90°/180° ändern (Zielen bzw. Anlauf-Richtung hinter sich) → passende Dreh-Animation aktiv, Figur endet in Zielrichtung ±10°, Füße gleiten nicht (Standfuß < 15 cm Weg). → FAILED.
- [ ] **Step 2:** In `AshGASPUpdate`: Gier-Abstand Figur ↔ Ziel; > 60° im Stand → Montage der passenden Drehung (45/90/135/180 L/R, geduckt eigene) im `DefaultSlot`, Figur-Drehung per Wurzelbewegung der Montage (Montagen dürfen Wurzelbewegung, siehe bewegung-einbau „Wurzelbewegung nur aus Montagen“). Server startet, Mehrspieler über die vorhandene Montage-Replikation von ESRPG.
- [ ] **Step 3:** PASSED + `souls_bew`, `koop_bew` (Bildschirm an). **Commit** → **Handtest**.

### Task 8: Stufe 2 – Anlaufen und Abbremsen

**Files:** wie Task 7 (`gasp_umrechnen` um `M_Neutral_{Walk,Run}_{Start,Stop}_*` und `*_Reface_Start_*` erweitern; `bewegung_abp.mjs gasp_startstopp`; `gstart_bew`).

- [ ] **Step 1: `gstart_bew`**: aus dem Stand vorwärts → Start-Animation aktiv, Tempo erreicht nach ≤ 0,6 s; Losrennen 180° hinter sich → Reface-Start, Figur zeigt danach in Laufrichtung, kein Gleiten; aus dem Rennen loslassen → Stopp-Animation mit richtigem Standfuß, Figur steht nach ≤ 0,8 s, Bremsweg passt zur Animation (±20 cm). → FAILED.
- [ ] **Step 2:** Im GASP-Zweig Zustandsmaschine `AshGASPStartStopp` (Stehen → Start → Schleife(Blend Space) → Stopp → Stehen); Start-Richtung aus Eingabe vs. Blickrichtung, Fuß aus der Schleifen-Phase (Marken `AshSchritte`), Bremswerte der Bewegungskomponente an die Stopp-Länge anpassen (Teil `tempo`).
- [ ] **Step 3:** PASSED + alle `*_bew` aus Task 2–7. **Commit** „Stufe 2 fertig“ → **Abnahme S7even**. Danach erst Plan-Teil Stufe 3 (eigener Plan).

### Abschluss (in Task 8 enthalten)

- `docs/reference/bewegung-einbau.md`: neuer Abschnitt „GASP-Grundbewegung“ (Teile, Reihenfolge, Lehren), „Offen“ bereinigen.
- Ledger `.superpowers/sdd/2026-10-13-grundbewegung-gasp/progress.md` aktuell halten.
