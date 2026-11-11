# Plan: Schwert-Bewegung und Kombos aus Powerful Sword in die Ash-Figur (25.10.)

## Ziel

S7even 25.10. nach dem Spielen der Lager-Figur `BP_PS_Player`: „ja super, genau so soll sich mein char in ash steuern wenn er ein
schwert in der hand hat“. Auf Nachfrage: **„Bewegungen komplett, sowie die beiden combos“**.

Mit gezogenem Schwert bekommt die Ash-Figur also:
- Stehen, Gehen und Joggen aus Combat Master **Powerful Sword** (PS) in 8 Richtungen.
- Sprint aus **9CG** `Run_Fast_Combat` (mit Schwert).
- Das **Steuergefühl** der Lager-Figur: weiches Anfahren und Bremsen, Drehung, Glättung.
- Linksklick-Kombo `PS_Combo_A1`–`A4`, Rechtsklick-Kombo `PS_Combo_C1`–`C3`; zu `C4` siehe offene Fragen.

Das Ausweichen bleibt wie heute in Ash (S7even wählte „Bewegung komplett + Kombos“, nicht „Alles“). Block, Parade, Ziehen und
Wegstecken bleiben ebenfalls.

Vorbild zum Anfassen: im Lager `CombatMasterAnimBundle/Map/DemoMap_PowerfulSword` → Play (Anleitung §52.2, Bauskript
`Tools/archiv-altes-ash/lager_hs_spieler.py PS`, Handtest https://claude.ai/artifact/VqZKUd14nHAbKVMwGsPkLF Punkte 11–16).

## Voraussetzungen

1. **Ash-Editor frei:** Am 25.10. um 02:10 baute das Kapitel Kleidung im Ash-Editor. Erst bauen, wenn S7even freigibt
   (Entscheidung 0010).
2. **Ja von S7even zum Paket-Umzug:** Combat Master liegt im Lager unter `/Game/CombatMasterAnimBundle` (578 Assets, 12 Teile,
   keine Verweise nach außen, Lizenz ❓ in `docs/reference/lager-lizenzen.md`). Pakete nur als Ganzes umziehen
   (`docs/reference/vendor-migrationen.md`):
   - Im Lager headless nach `/Game/Vendor/CombatMasterAnimBundle` sortieren, dafür den Lager-Editor schließen (`lager_sort_pack.py`).
   - Danach per `robocopy` nach `Ash/Content/Vendor/CombatMasterAnimBundle` kopieren und `check_vendor_migration.py` laufen lassen.
   - Achtung: Die Lager-Figuren (`/Game/BCD_Spieler/HS1|HS2|PS`) zeigen auf die alten Pfade. Nach dem Sortieren in
     `Tools/archiv-altes-ash/lager_hs_spieler.py` die Konstante `CM` anpassen und die Figuren mit Play prüfen.
3. **9CG-Sprint ist schon in Ash:** Er liegt umgerechnet als `/Game/Ash/Characters/Animations/Kampf/Schwert/A_Ash_Sword_Run_Fast_Combat_Loop_RM`
   (heutiger Spiel-Satz, `HEUTE["Sprint"]` in `Tools/archiv-altes-ash/anim_testsaetze.py`).

## Befunde aus dem Lager (25.10.)

### Clips (alle UE4-Mannequin, Skelett `SK_Mannequin_Skeleton_PowerfulSword`, alle mit Wurzelweg „_RM“)

Pfad heute: `/Game/CombatMasterAnimBundle/Animations/PowerfulSwordAnims/RM/…`

| Rolle | Clip | Länge | Wurzelweg |
|---|---|---|---|
| Stehen | `Idle/Anim_PS_Idle_RM` | 1,17 s | 0 |
| Gehen 8 Richtungen | `Locomotion/Walk/Anim_PS_Hit_Walk_{F,FR,FL,R,L,BR,BL,B}_RM` | 1,00 s | ~160 cm/s (FR 119, FL/BR/BL ~197) |
| Joggen 8 Richtungen | `Locomotion/Run/Anim_PS_Hit_Run_{…}_RM` | 0,68 s | F 352, R/L ~352, B 343, schräg ~450–500 cm/s |
| leicht | `Attack/ComboAttack/Anim_PS_Combo_A1`–`A4_RM` | 1,32 / 1,40 / 1,18 / 1,60 s | 184 / 132 / 76 / 143 cm |
| schwer | `Attack/ComboAttack/Anim_PS_Combo_C1`–`C4_RM` | 1,50 / 1,22 / 0,72 / 1,95 s | 119 / 17 / 30 / 280 cm |
| frei | `Combo_B1/B2` (293 / 451 cm), `NormalAttack` (386 cm), Treffer klein/mittel/groß, `Standup` | | |

Das Wort „Hit“ in `Hit_Walk`/`Hit_Run` ist nur der Name; die Clips sind normale Bewegungs-Schleifen. Einen eigenen Sprint, einen
Sprung oder ein Ausweichen hat Powerful Sword nicht.

### Schritte rutschen – Paket-Fehler, nicht ganz behebbar

- **Ungleiche Schritte:** Gemessen wurde im Spiel am Fußballen (`ball_l/r`) je Bodenphase, also der Weg des aufgesetzten Fußes
  vom ersten bis zum letzten Bild. Beim PS-Joggen vorwärts sitzt bei Rate 0,85 der rechte Fuß sauber (~40 cm/s, so viel wie beim
  sauberen DSS3-Laufen, das ist die Mess-Untergrenze), der linke gleitet mit über 100 cm/s. Bei Rate 1,05 ist es umgekehrt.
  Keine einzelne Rate passt für beide Füße.
- **Wurzelweg passt nicht zu den Füßen:** Gemessen am Fuß relativ zum Becken, im Clip: vorwärts Wurzel 352, Füße ~240 cm/s; schräg
  Wurzel ~500, Füße ~370. Das Messverfahren `fuss_tempo` in `Tools/archiv-altes-ash/lager_hs_spieler.py` ergab beim sauberen DSS3-Lauf 97 %,
  ist also brauchbar.
- **Ausprobiert und von S7even verworfen:** Laufen 300 mit Raten als Mittel aus Wurzel- und Fuß-Tempo („das Joggen ist so komisch“).
  Ebenfalls verworfen: normal Gehen und mit Umschalt Rennen („rückgängig“).
- **Gefallen hat:** Joggen im **eigenen Tempo 350 cm/s mit Wurzel-Raten** (vorwärts 1,0, schräg ~0,7). Diesen Stand übernehmen.
- Wirklich weg ginge das Rutschen nur mit Fuß-IK. Die Clips haben bewegte `ik_foot_l/r`; Stride Warping bräuchte das Plugin
  Animation Warping. Das ist nicht Teil dieses Plans.

### Werte der Lager-Figur, die S7even gefallen

Quelle: `Tools/archiv-altes-ash/lager_hs_spieler.py`, Teile `vorbereiten` und `feinschliff`.

| Was | Wert |
|---|---|
| Gehen | 150 cm/s (Bewegungsraum-Linie), Rate = 150 / Wurzel-Tempo |
| Joggen (Grundtempo) | 350 cm/s, Rate = 350 / Wurzel-Tempo |
| Sprint (Umschalt) | 750 cm/s, 9CG `Run_Fast_Combat_Loop` (auf der Stelle, gemacht für 780 cm/s) → Rate 0,96 |
| Bewegungsraum | Richtung −180…180 mit **Wrap Input**, Glättung 0,1 s (Average); Tempo 0…750, 50er Raster, Glättung 0,12 s |
| Max Acceleration | 1200 (Anfahren ~0,3 s) |
| Braking Deceleration Walking | 1000, **Braking Friction Factor 0** (Bremsen 0,36 s, in Spielzeit gemessen) |
| Drehung | Use Controller Desired Rotation an, Rotation Rate 540°/s, Use Controller Rotation Yaw aus |
| Kombo | nächster Hieb bei Klick in der zweiten Hälfte (≥ 0,5 × Länge) |

Vermutung, noch nicht bestätigt: Mit der Drehung 540°/s läuft die Figur beim Maus-Drehen kurz schräg zu ihrer Blickrichtung, und der
Bewegungsraum greift dann zu den schwachen Schräg-Clips. Wenn S7even das Joggen im Spiel wieder „komisch“ findet, zuerst die Drehung
auf sofort stellen.

### Ash heute (Stand 24.10.)

- **Schwert-Satz:** `HEUTE` in `Tools/archiv-altes-ash/anim_testsaetze.py`, gebaut von `Tools/archiv-altes-ash/schwert_kampf.py`. Stehen und Bewegung kommen aus
  BCD V3 (`BS_Ash_Sword_Combat`, Schalter `AshSchwertBeine` in `ABP_AshFigur`), der Sprint aus 9CG, die Hiebe aus BCD (Rollen 19–27 in
  `AC_AshKampf`: W1–W4, WH, WLauf, WKonter, WH2, WH3).
- **Tempi:** `TEMPO = Gehen 206 / Joggen 515 / Sprint 721` (ESRPG-Einstellungen RunSpeed/SprintSpeed).
- **Test-Figur:** `BP_AshAnimTestFigur` (Anleitung §51) mit Sätzen je Paket, umschaltbar mit Bild auf/ab. Ein neuer Satz entsteht
  über `SAETZE` in `anim_testsaetze.py`.
- **Umrechnen:** UE4-Mannequin → MetaHuman mit `RTG_AshAuto_Fight_To_MH`, wie bei BCD.
- **Hiebe:** Ihr Schritt nach vorn wird gestaucht (`SCHRITT_MAX`: W 100 cm, WH 120 cm). Die PS-Hiebe A1 (184 cm) und C4 (280 cm)
  wären davon betroffen (siehe offene Fragen).
- **Griff:** Ash hält das Schwert mit dem BCD-Griff; für 9CG-Clips korrigiert die Kurve `AshGriff9CG` (Anleitung §50). Der PS-Griff
  (Sockel `S_SwordR` an `hand_r`) ist noch nicht mit dem Ash-Griff verglichen.

## Aufgaben

### Aufgabe 1 – Paket nach Ash (nach dem Ja von S7even)
- **Schritte:**
  1. Lager-Editor schließen, Combat Master headless nach `/Game/Vendor/CombatMasterAnimBundle` sortieren.
  2. In `lager_hs_spieler.py` `CM` anpassen und die Lager-Figuren kurz mit Play prüfen.
  3. Per `robocopy` nach Ash kopieren, `check_vendor_migration.py` laufen lassen.
  4. `vendor-migrationen.md` und `lager-lizenzen.md` nachtragen.
- **Prüfung:** Die Migrationsprüfung ist grün; in Ash öffnet `Anim_PS_Idle_RM` mit Skelett.
- **Commit:** nur die Unterlagen (Vendor ist git-ignoriert).

### Aufgabe 2 – Satz „PS“ für die Test-Figur
- **Schritte:**
  1. In `anim_testsaetze.py` `PAKETE["PS"]` ergänzen (Ordner `PowerfulSwordAnims/RM`).
  2. Neuen Eintrag in `SAETZE` anlegen:
     - Stehen `Anim_PS_Idle_RM`, Gehen und Joggen per `gang("PS", "Anim_PS_Hit_Walk_{}_RM" / "…Run_{}_RM", {d: d for d in RICHT})`.
     - Sprint aus `HEUTE`.
     - W1–W4 = `Combo_A1`–`A4`, WH/WH2/WH3 = `Combo_C1`–`C3`.
     - WLauf, WKonter, Block, Ziehen, Weg aus `HEUTE` (Ausweichen ist kein Satz-Teil).
  3. **Satz-Tempo:** Gehen 150, Joggen 350, Sprint 750; Raten nach dem Wurzelweg wie in der Lager-Figur. Prüfen, ob das
     Satz-Tempo der Test-Figur Joggen 350 erlaubt (das Tempo je Satz kommt aus dem Standfuß × 1,1 und der Clip-Rate).
  4. `umrechnen` → `bauen` → `pruefen`.
- **Prüfung:** `check_gasp_bewegung.py animtest_alle_bew` mit dem neuen Satz. Dazu die Rutsch-Messung wie im Lager (Fußballen,
  Bodenphase; Skripte im Bericht unten) und eine Bildserie (jedes zweite HighResShot-Bild ist die Editor-Ansicht).
- **Commit:** `anim_testsaetze.py`, Unterlagen.

### Aufgabe 3 – Steuergefühl mit gezogenem Schwert
- **Schritte:**
  1. Herausfinden, wo Ash beim Ziehen und Wegstecken umschaltet (`AC_AshKampf` / `AC_AshHolster`) und wie `AshGASPRotationMode`
     die Drehung steuert.
  2. Beim Ziehen die Werte der Lager-Figur setzen: Beschleunigung 1200, Bremsen 1000, Bremsreibung 0, Drehung 540°/s mit Desired
     Rotation. Beim Wegstecken die alten Werte zurück, denn GASP ohne Schwert bleibt unverändert.
  3. Am Schwert-Bewegungsraum Wrap Input und die Glättung 0,1 / 0,12 s setzen.
- **Prüfung:** Bremsweg in Spielzeit messen (Ziel 0,36 s von 350 auf 0). Ohne Schwert sollen die alten Werte gelten
  (Prüfung `stand_ohne_bild_bew` und GASP-Bewegung).
- **Commit:** Bauskript und Unterlagen. Binärdateien nur, wenn keine fremden Änderungen daran hängen (`git status` prüfen).

### Aufgabe 4 – Übernahme in die echte Figur
- **Schritte:**
  1. Den Satz PS zum Spiel-Satz machen: neuer Teil in `schwert_kampf.py` nach dem Muster von Teil 3 (BCD), also Zeilen in
     `DT_AshAnimations_Player`, Treffer-Marken (`marken`), `AC_AshKampf`-Werte der Rollen 19–27, `BS_Ash_Sword_Combat`, Tempi.
  2. BCD vorher sichern (Muster `Tools/ash_tables/backup/…_vor_…csv`).
- **Prüfung:** `check_gasp_bewegung.py` `schwert_griff_bew`, `schwert_lauf_bew`, `schwert_sprint_bew`, Kombo-Prüfungen
  (`kombo_bew`, `check_weapons.py nahkampf`). Dazu eine Bildserie mit Griff, Joggen, Sprint und Hieben.
- **Commit:** Skripte, Tabellen-Sicherung, Unterlagen.

### Aufgabe 5 – Handtest
- **Schritte:** interaktive Handtest-Seite mit „passt / falsch / später“ und Notiz (Gedächtnis
  `feedback-handtests-interaktiv`). Punkte: Stehen, Gehen, Joggen in 8 Richtungen, Sprint, Anfahren/Bremsen/Drehen, leichte und
  schwere Kombo, Griff beim Sprint (9CG), ohne Schwert unverändert.
- **Prüfung und Commit:** Seite und `docs/tests/…md`, Eintrag in STAND.

## Abschluss

- STAND: Fertig-Zeile und Handtest unter „Wartet auf S7even“; ROADMAP Kapitel Schwert; Anleitung §50 nachtragen (Satz PS,
  Steuergefühl).
- Bericht nach `docs/analysis/` mit Commits, Entscheidungen und Fallen.

## Offene Fragen an S7even (im Bau-Chat stellen, je Runde eine)

1. Schwere Kombo `C4` (1,95 s, 280 cm Schritt): als vierten Hieb anbauen (neue Rolle WH4) oder bei C1–C3 bleiben?
2. Den Schritt nach vorn der PS-Hiebe wie bisher stauchen (100 / 120 cm) oder ganz lassen wie im Lager?
3. Drehung 540°/s wie im Lager, oder sofort mit der Kamera, falls das Joggen beim Drehen komisch wirkt?

## Mess-Skripte aus dem Lager (scratchpad, nicht im Repo)

Diese Muster bei Bedarf in `check_gasp_bewegung.py` übernehmen:
- **Rutschen je Bodenphase:** In Play je Bild `mesh.get_socket_location("ball_l/r")` sammeln. Bodenphase = Fuß höchstens 3 cm über
  seinem Tiefstpunkt in dieser Phase (2 cm liefert bei etwa 22 Bildern pro Sekunde zu wenige Bilder). Je Phase Weg erstes→letztes
  Bild / Dauer; nach linkem und rechtem Fuß trennen.
- **Bremsweg:** Mit `GameplayStatics.get_time_seconds` messen, nicht mit der Zeit des Slate-Takts. HighResShot bremst die Bildrate.
- **Abbruch-Pflicht:** Jeder Prüf-Takt meldet sich nach 5 s ohne Figur und bei jeder Ausnahme selbst ab. Sonst steuert er S7evens
  nächstes Play (ist am 25.10. zweimal passiert).
