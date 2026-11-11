# Plan: Bogen-Bewegung aus Archer Animset Pro (18.10.2026)

## Ziel

Umsetzung des Entwurfs `docs/superpowers/specs/2026-10-18-bogen-archer-bewegung-design.md`. Ledger:
`.superpowers/sdd/2026-10-17-bogen-kapitel/progress.md`, Abschnitt „Archer“.

## Voraussetzungen

- Ash offen, kein Play.
- Pakete `Vendor/ArcherAnimsetPro` und `Vendor/ArcherySystem` liegen in Ash (seit 18.10.).
- Vor dem Bau der Tag `vor-bogen-archer`.
- Werkzeuge: `Tools/archiv-altes-ash/bogen_setup.py` (neue Teile `archer_*`), `Tools/archiv-altes-ash/add_bogen.mjs`, `Tools/check_bogen.py`.

## Aufgaben

### 1. Umrechnen

- Schritte:
  - `IK_UE4Mannequin_Archer` anlegen (Kopie von `IK_UE4Mannequin_CCA`, Quellmodell aus `ArcherAnimsetPro/Meshes/UE4_Mannequin`).
  - `RTG_Archer_To_MH` anlegen (Kopie von `RTG_CCA_To_MH`).
  - Rund 250 Animationen umrechnen, Liste in `bogen_setup.py ARCHER`: In-Place für die Fortbewegung, Root Motion für Ausweichen, Drehen, Treffer, Tod und Sprung, dazu die 36 Blickrichtungs-Posen.
  - Teil `archer_umrechnen`.
- Prüfung `archer_umrechnung`:
  - Alle Dateien da, kein `_MH1`.
  - Ellbogen- und Kniewinkel wie im Original (±10°).
  - Fuß-Tempo wie gemessen (±10 %).
- Commit.

### 2. Gehen und Laufen mit und ohne Zielen, Blickrichtung

- Schritte:
  - Mischräume `BS_AshArcher_St` und `BS_AshArcher_StZiel`: Proben = Fuß-Tempo je Richtung.
  - Zielversätze `AO_AshArcher_St` und `AO_AshArcher_StZiel`: additiv, Grundpose `LookAt_C`.
  - In `ABP_AshFigur`: gesenkt und zielend auf die neuen Mischräume, dazu die Zielversätze.
  - In `AshBogenDrehen`: wieder immer zur Kamera, Tempo je Richtung.
  - Im Stand nach einer Weile `Idle_02`.
- Prüfung `archer_bewegung`:
  - Stand-Pose wie B1.
  - Seitwärts und rückwärts zur Kamera, Füße rutschen höchstens so viel wie bei idealer Wiedergabe plus 15 Punkte.
  - Beim Zielen folgt der Oberkörper der Blickrichtung.
  - Rot vorher, grün danach.
- Angepasst werden `bewegung`, `patrouille` (ersetzt), `drehen` und `bogen_dreh_bew`.
- Commit.

### 3. Geduckt

- Schritte: `BS_AshArcher_Cr`, `BS_AshArcher_CrZiel`, `AO_AshArcher_Cr`, `AO_AshArcher_CrZiel`; geduckter Ast im ABP.
- Prüfung `archer_geduckt`: geduckt stehen, gehen und zielen mit der Archer-Pose, Tempo 145 je Richtung.
- Commit.

### 4. Anlaufen, Abstoppen, Drehen

- Schritte:
  - Zeilen für Anlaufen und Abstoppen je Richtung und Haltung.
  - Auslöser im Bogen-Bauteil auf dem Server, wenn die Laufeingabe beginnt oder endet. Standfuß über die Fußhöhe.
  - Dreh-Schritte mit `Rotate_90/180_L/R` (wieder eingeschaltet, Zeilen neu).
- Prüfung `archer_startstopp`: Losgehen spielt die passende Start-Montage, Anhalten die Stop-Montage mit dem richtigen Fuß. Kamera 90° im Stand ergibt den Dreh-Schritt.
- Commit.

### 5. Zielen-Abläufe, Ausweichen, Sprung, Ziehen, Treffer, Tod

- Schritte, alles mit und ohne Zielen bzw. geduckt:
  - Zeilen für `Idle_2_Aim_Fast`, `Aim_Pull`, `Shoot_2_Aim`/`Shoot_2_Idle` und `Aim_2_Idle`.
  - Ausweichen an `AC_AshDodge`.
  - Sprung-Zeilen.
  - `Equip`/`Unequip` an der Halterung.
  - Treffer- und Tod-Listen.
- Prüfungen: `kern`, `gefuehl`, `ausweichen`, `extras`, `treffer`, `treffer_vorn`, `tod`, `biegen`, `koecher`, `schlag_kombo` grün, Zielen-Ablauf in `archer_zielen`.
- Commit.

## Abschluss

- Handtest-Seite um die neuen Punkte ergänzen.
- Anleitung §47, Dateiliste `reference/bogen-dateien.md`.
- Abschlussbericht und `STAND.md` nach dem Skill `unterlagen-ablage`.
