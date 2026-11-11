# Ash-Figur-Animation (Teilprojekt A) – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `ABP_AshFigur` (Paket-ABP) wird das Animations-Blueprint der Spielfigur; Angriffe, Treffer-Reaktionen, Rolle und Tod
spielen Paket-Animationen als Montagen über `DT_AshAnimations_Player`; was das Paket nicht hat, liefert vorübergehend die Jess-Schicht.

**Architecture:** `ABP_AshFigur` = Kopie von `ABP_AshBewegung`. Am Ende seines AnimGraph: Oberkörper-Kanal `AshOberkoerper`
(Layered Blend ab `spine_01`) → Linked Anim Graph `ABP_AshJessSchicht` (Kopie von `ABP_AshPlayer_MH`, Eingang = Paket-Pose statt
GASP-Weiche) → Ausgang. In der Jess-Schicht greift ESRPGs Haltungs-Schicht nur noch bei Haltung 3 (Bogen, Schaufel …), Blocken
und Zielen. Volle Paket-Aktionen laufen im Kanal `StateSlot` (in der Jess-Schicht vor der Haltungs-Schicht), die Rolle im
`DefaultSlot` des Paket-ABP, Treffer-Reaktionen in `AshOberkoerper`.

**Tech Stack:** UE 5.8 Editor-Python (`Tools/bewegung_setup.py`), Unreal MCP/DSL (`Tools/archiv-altes-ash/bewegung_abp.mjs`), Play-Prüfungen
`Tools/run_check.sh` + `Tools/archiv-altes-ash/check_gasp_bewegung.py`.

**Spec:** [2026-10-12-ash-figur-animation-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-12-ash-figur-animation-design.md)

## Global Constraints

- Originale in `/Game/Vendor/...` nie ändern; neue Ash-Dateien unter `/Game/Ash/Characters/Animations/Bewegung/`.
- `ABP_AshPlayer_MH` bleibt als Datei unverändert liegen (Rückweg); Tag `vor-ash-figur` vor Task 1.
- ESRPG-Dateien nicht ändern; ESRPG-Tabellen nur über `DT_AshAnimations_Player` (Ash-Kopie).
- PIE-Check vor jedem Skript; `L_AshTests` nie speichern; ≤5 Play-Läufe am Stück bei Bildschirm aus; Koop nur mit Bildschirm an.
- Spieler-Einzelanimationen nur über `DT_AshAnimations_Player`.

## Review Focus

1. Haltung-3-Gegenstand (Bogen) mit Jess-Montage (Spannen/Schießen im Kanal `Shooting`) wirkt weiter → `bogen_bew`.
2. Paket-Angriff (StateSlot) wird nicht von ESRPGs Haltungs-Schicht überdeckt → `kombo_bew` misst Handweg.
3. Tod: Figur bleibt liegen (Montage ohne automatisches Ausblenden) → `tod_bew`.
4. Schwimmen läuft weiter über die Jess-Schicht → `wasser_neu_bew`.
5. Koop: Montagen der Paket-Animationen kommen beim Mitspieler an → `koop_bew` (Bildschirm an).

---

### Task 1: Jess-Schicht `ABP_AshJessSchicht`

**Files:** Modify `Tools/archiv-altes-ash/bewegung_abp.mjs` (Teil `schicht`), `Tools/bewegung_setup.py` (Teil `schicht_kopie`)

**Interfaces:** Produces `/Game/Ash/Characters/Animations/Bewegung/ABP_AshJessSchicht` mit Input Pose als Quelle von `GASPPose`;
`AshFindPuppet` setzt `AshUseStanceLayer = IsMontagePlaying und AshHaltung == 3`, `AshHaltung` wie bisher.

- [ ] Step 1: Tag `vor-ash-figur`; Python `schicht_kopie`: `ABP_AshPlayer_MH` → `Bewegung/ABP_AshJessSchicht` duplizieren.
- [ ] Step 2: Prüfung `schicht_pruefen` (Python): kein `AnimGraphNode_LinkedAnimGraph`, genau ein `AnimGraphNode_LinkedInputPose`,
  kompiliert. Erwartet zuerst FAIL.
- [ ] Step 3: DSL `schicht`: Linked-Anim-Graph-Knoten (Quelle `GASPPose`) löschen, `Animation|LinkedAnimGraphs|InputPose` anlegen,
  mit `GASPPose` verbinden; `AshFindPuppet` neu: `AshUseStanceLayer = (and IsMontagePlaying (== AshHaltung 3))`, Rest wie Teil `haltung`.
- [ ] Step 4: `schicht_pruefen` → OK. Commit.

### Task 2: Haupt-ABP `ABP_AshFigur`

**Files:** `Tools/bewegung_setup.py` (Teile `figur_kopie`, `figur_pruefen`), `Tools/archiv-altes-ash/bewegung_abp.mjs` (Teil `figur`)

**Interfaces:** Consumes `ABP_AshJessSchicht`. Produces `Bewegung/ABP_AshFigur`: Kette Paket → `AshOberkoerper`-Kanal
(LayeredBoneBlend ab `spine_01`, Raumdrehung im Modell-Raum) → Linked Anim Graph Jess-Schicht (Tag `AshJessSchicht`, Eingang
verbunden) → Ausgang. `AshUpdate` liest `AshHaltung` aus der Jess-Schicht (`GetLinkedAnimGraphInstanceByTag`).

- [ ] Step 1: `figur_pruefen` (Python): Abhängigkeit auf `ABP_AshJessSchicht`, kein Verweis auf `ABP_AshPlayer_MH`, Linked-Knoten
  mit Tag `AshJessSchicht`, Slot `AshOberkoerper` vorhanden. Erwartet FAIL.
- [ ] Step 2: `figur_kopie` (`ABP_AshBewegung` → `ABP_AshFigur`), DSL `figur`: Knoten einbauen, `AshUpdate`-Zeile `haltung` neu.
  Tag per Python (`tag` mit Klasse/Pfad-Parameter).
- [ ] Step 3: `figur_pruefen` → OK. Commit.

### Task 3: Figur umschalten, Prüfungen nachziehen

**Files:** `Tools/bewegung_setup.py` (Teil `umschalten`), `Tools/archiv-altes-ash/check_gasp_bewegung.py`

- [ ] Step 1: `check_gasp_bewegung.py`: `BEW`-Prüfung in `setup()` erwartet Körper-ABP `ABP_AshFigur_C` und verknüpfte
  `ABP_AshJessSchicht` (Tag `AshJessSchicht`); Werte (`AshHaltung`, `AshHasItem`, `Stance`, `IsSwimming`) über Hilfsfunktion
  `schicht(p)` statt `mesh.get_anim_instance()`. `stehen_bew` → FAIL (Klasse falsch).
- [ ] Step 2: `umschalten`: `BP_AshPlayerCharacter.CharacterMesh0.anim_class = ABP_AshFigur_C`, speichern.
- [ ] Step 3: Prüfungen stehen, laufen, ducken, sprung, rolle, wechsel (≤5), dann haltung, kampf, wasser_neu, souls, tod; schritte, zielkamera.
  Commit.

### Task 4: Aktionen auf Paket-Animationen

**Files:** `Tools/bewegung_setup.py` (Teile `aktionen`, `aktionen_pruefen`, `marken`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `kombo_bew`, `treffer_bew`)

Zuordnung (Zeile → Animation `MH/<Name>_MH`, Kanal):
`Attack_Common_A1–3` → `AS_BH_Attack_01–03_Seq`, `Attack_Sword_A1–3` + `Attack_Torch_A1` → `AS_1H_Attack_01–03_Seq`,
`Attack_Spear/TwoHanded/Polearm_A1–3` → `AS_2H_Attack_01–03_Seq` (alle `StateSlot`); `HitReaction_Default/Spear/TwoHanded/Polearm/Torch`
→ `AS_{BH,2H,2H,2H,1H}_Hurt_Light_F_Seq` (`AshOberkoerper`); `Ash_HitReact_F/B/L/R` → `AS_BH_Hurt_Light_F/B/L/R_Seq` (`AshOberkoerper`);
`Ash_Dodge_Roll` → `AS_BH_Roll_F_Seq` (`DefaultSlot`, Rate wie bisher); `Death_Default` → neue Montage `Bewegung/AM_AshTod`
aus `AS_BH_Die_01_Seq` ohne automatisches Ausblenden.

- [ ] Step 1: `kombo_bew` (Play): Schwert, 3× Angriff im Abstand des Kombo-Fensters → aktive Montage-Animation nacheinander
  `AS_1H_Attack_01/02/03`; Handweg ≥ 40 cm je Schlag. `treffer_bew`: Trainings-Bandit vor der Figur, ein Schlag → Leben sinkt.
  Erwartet FAIL (Jess-Animationen).
- [ ] Step 2: `marken`: ESRPG-Marken (AnimNotify + NotifyState samt Einstellungen) der bisherigen Jess-Animation jeder Zeile anteilig
  zur Länge auf die Paket-Animation kopieren (eigene Spur `AshKampf`, wiederholbar).
- [ ] Step 3: `aktionen`: Zeilen umschreiben (Sicherung der Tabelle als CSV in `Tools/ash_tables/backup/`), `AM_AshTod` anlegen.
  `aktionen_pruefen` (Python): alle Zeilen oben zeigen auf `/Game/Ash/Characters/Animations/Bewegung/`.
- [ ] Step 4: `kombo_bew`, `treffer_bew`, `rolle_bew`, `tod_bew`, `kampf_bew` → PASSED. Commit.

### Task 5: Doku, Handtest, Review

- [ ] `docs/reference/bewegung-einbau.md` (Aufbau neu: Figur, Jess-Schicht, Kanäle), Editor-Anleitung §40 (Aktionen tauschen in
  `DT_AshAnimations_Player`), Kapitel-Stand §10.
- [ ] Handtest-Seite (neu): Kampf wie Demo, Kombo, Treffer, Rolle, Tod, Bogen, Block, Wasser, Ich-Sicht, Koop.
- [ ] Gesamt-Review (frischer Prüfer), Fix-Runde, Ledger-Rulings an S7even.

**Nicht in diesem Plan:** Angriff aus dem Lauf und geduckt (ESRPG wählt die Angriffszeile selbst; eigener Schritt nach Prüfung von
ESRPGs Angriffsauswahl), Teilprojekte B–D.
