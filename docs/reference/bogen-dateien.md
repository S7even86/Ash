# Bogen – wo welche Datei liegt (Stand 17.10.2026, Bogen-Kapitel)

Im Editor: Content Browser → `Content/…`

## Animationen (Anim Sequences) – benutzt vom Spiel

Ordner **`Content/Ash/Characters/Animations/Bewegung/MH/Bogen/`** (83 Dateien, alle `…_MH`, auf den MetaHuman umgerechnet)

| Wofür | Stehend | Geduckt |
|---|---|---|
| Stehen | `A_Ash_BowMocap_Idle` | `A_Ash_BowMocap_Idle_Crouch` |
| Gehen (8 Richtungen) | `Bow_St_Walk_F/B/45L/45R/90L/90R/135L/135R_MH` | `Bow_Cr_Walk_…_MH` |
| Laufen (8 Richtungen) | `Bow_St_Run_…_MH` | `Bow_Cr_Run_…_MH` |
| Oberkörper „bereit“ (Bogen gesenkt) | `A_Ash_BowMocap_Patrol_Idle` | – |
| Ziel-Posen (17) | `Bow_St_Aim_CC/45U/90U/…_MH` | `Bow_Cr_Aim_…_MH` |
| Spannen (linke Taste halten) | `A_Ash_BowMocap_Draw_ESRPG` | – |
| Schuss (loslassen) | `A_Ash_BowMocap_Shoot` (leicht), `A_Ash_BowMocap_Shoot_Hard` (stark, ab 90 %) | `A_Ash_BowMocap_Shoot_Crouch`, `A_Ash_BowMocap_Shoot_Hard_Crouch` |
| Ziehen vom Rücken | `A_Ash_BowMocap_Equip` | `A_Ash_BowMocap_Equip_Crouch` |
| Wegstecken auf den Rücken | `A_Ash_BowMocap_Unequip` | `A_Ash_BowMocap_Unequip_Crouch` |
| Sprint | `A_Ash_BowMocap_Sprint` | – |
| unbenutzt | `Bow_St/Cr_TakeDown_MH`, `Bow_St/Cr_HideDown_MH` (greifen zur Hüfte) | |

Originale (unverändert, nicht im Git): `Content/Vendor/Bow_MocapAnimPack/Animations/…`

## Montagen

**Keine eigenen Montage-Dateien.** Alle Bogen-Montagen entstehen beim Abspielen aus den Animationen oben („dynamische Montage“):
- Spannen und Schuss: aus der Tabelle **`Content/Ash/Characters/Animations/DT_AshAnimations_Player`**, Zeilen `Charge_Start_Bow` und `Charge_Release_Bow` (Kanal `UpperBody`).
- Ziehen und Wegstecken: aus **`Content/Ash/Systems/Combat/AC_AshHolster`**, Liste `ZiehAnims`, Einträge 8–11 (Kanal `UpperBody`, Rate `ZiehRate` 1,2).

## Mischräume und Zielrichtung

Ordner **`Content/Ash/Characters/Animations/Bewegung/`**
- `BS_Ash_BowMocap_Stand`, `BS_Ash_BowMocap_Crouch` – Laufen 8 Richtungen × Tempo
- `AO_Ash_BowMocap_Stand`, `AO_Ash_BowMocap_Crouch` – Zielrichtung
- `IK_AshBogen`, `RTG_AshBogen_To_MH` – Umrechner Paket → MetaHuman

## Wo es eingebaut ist

- `Bewegung/ABP_AshFigur` – AnimGraph (Bogen-Weiche vor `AshVorOberkoerper`), Funktion `AshBogenUpdate`
- `Bewegung/ABP_AshJessSchicht` – Funktion `AshFindPuppet` (Haltung 4 = Bogen)
- `Characters/Player/BP_AshPlayerCharacter` – Funktionen `AshBogenDrehen` (Drehung, Tempo; Stellknöpfe `AshBogenTempo`, `AshBogenDrehTempo`) und `AshBogenPfeil` (Pfeil an die Hände)

## Neu im Bogen-Kapitel (17.10.)

- **`Content/Ash/Systems/Combat/AC_AshBogen`** – Bogen-Logik des Spielers (Zustand, Spannen, Schuss, Abbruch), Bauteil „AshBogen“ an
  `BP_AshPlayerCharacter`. Haken in der Figur: `AshBogenSpannen` (vor `TryChargeInteraction`), `AshBogenOhnePreset` (vor
  `FindStanceInteractionsPreset`); `AshBogenDrehen` (Drehung + Tempo) liegt jetzt in `Tools/archiv-altes-ash/add_bogen.mjs` (Schritt `drehen`).
- **`Content/Ash/Items/Arrow/BP_AshPfeil`** – Pfeil des Spielers (Kind von `BP_AshArrowProjectile`), Funktion `AshAbschiessen`.
- Montagen-Zeilen `Ash_Bogen_Spannen`, `Ash_Bogen_Schuss_St`, `Ash_Bogen_Schuss_Cr` mit den markenfreien Kopien
  `A_Ash_BowMocap_Draw`, `A_Ash_BowMocap_Shoot` (und `A_Ash_BowMocap_Shoot_Crouch`).
- `ABP_AshFigur`: Bein-Weichen (Variable `AshBogenBeine`), geduckt zielen mit `AO_Ash_BowMocap_Crouch`, `AshBogenUpdate` in `Tools/archiv-altes-ash/add_bogen.mjs` (Schritt `abp`).
- **72 weitere Kopien** in `MH/Bogen` für Runde 2 (`bogen_setup.py umrechnen2`): `Bow_Melee01`, `Bow_Melee02..05_Light/_Hard`,
  `Bow_St/Cr_Dodge_B/L/R`, `Bow_St_Hit_Ligjt_*`, `Bow_St_Hit_Hard_*`, `Bow_Cr_Hit_*`, `Bow_St/Cr_Death_*`, `Bow_St/Cr_Stun_*`,
  `Bow_St/Cr_Idle_Turn90L/90R/180`, `Bow_St/Cr_Turn_Linear_90L/R`, `Bow_St_Jump_Idle/Walk/Run`, `Bow_St_to_Cr`, `Bow_Cr_to_St`,
  `Bow_Patrol_Act_to_St`, `Bow_Patrol_St_to_Act`, `Bow_St/Cr_PickUp_Low/Mid`, `Bow_St/Cr_Idle02..04`, `Bow_Patrol_Act_Idle02..05`.

## Runde 2 (17.10. nachts)

- Eigene Kopien: `Bow_St/Cr_Dodge_B/L/R_Ash_MH` (Wurzelweg eingerechnet), `Bow_St_Idle_Turn90L/90R/180_Ash_MH` (Wurzel-Drehung).
- Zeilen: `Faust_B1..B5` (Bogen-Schlag), `Ash_Bogen_Ausweichen_<St|Cr>_<B|L|R>`, `Ash_Bogen_Treffer_<St|Cr>_<F|B|L|R>`, `Ash_Bogen_Tod_<St|Cr>_<F|B|L|R>`,
  `Ash_Bogen_Drehen_L90/R90/180`, `Ash_Bogen_Leerlauf_1..4`.
- Ungenutzt (bereit): `Bow_Melee0x_Hard`, `Bow_MeleeHit0x` (nicht umgerechnet), `Bow_*_Stun_*`, `Bow_St_Jump_*`, `Bow_*_PickUp_*`, `Bow_St_to_Cr`/`Bow_Cr_to_St`,
  `Bow_Patrol_*_to_*`, `Bow_*_Turn_Linear_*`, `Bow_St/Cr_Idle02..04`.

## Runde 3 (17.10. früh)

- `Content/Ash/Items/Arrow/BP_AshPfeilSteckt` – Pfeil, der in einer Figur steckt (Bauteil „Mesh“ = `SM_AshArrow_Wood`, ohne Kollision,
  repliziert); prüft alle 0,5 s die Figur (`SteckPruefen`) und legt die Pfeile nach dem Tod in Beutesack/Kadaver (`SteckAblegen`).
- `BP_AshPfeil`: Ereignis `DestroyProjectile` → `AshArrowLanded` (geerbt) → `AshPfeilTreffer` (Stecken, Abprallen, Metall-Effekt).
- `Content/Ash/Systems/Combat/SoundMix_AshFokus` – gedämpfter Ton im Koop-Fokus.
- `Tools/ash_tables/ash_pfeil_treffer.csv` – Treffer-Ton/-Effekt je Fläche, `steckt` ja/nein.
- `AC_AshBogen`: neue Funktionen `BgZeitlupe` (Server, allein), `BgFokus` (eigener Rechner, Koop), Ereignis `EndPlay` setzt Zeit/Ton zurück.
- Zeilen `Ash_Bogen_Schuss_Hart_St/Cr`; Ton-Marken (Spur `AshTon`) in Spann-/Schuss-Animationen.
- Töne-Stand und Einkaufsliste: `docs/analysis/2026-10-17-bogen-toene.md`.

## Mocap-Bewegung ohne Mischungen (17.10. vormittags, S7even)

- `ABP_AshFigur`: gesenkt = `BS_Ash_BowMocap_Stand/Cr` als ganzer Körper; Ebenen-Mischung mit `Bow_Patrol_Act_Idle01` und Bein-Weiche entfernt.
- `BS_Ash_BowMocap_Stand/Cr`: Proben-Tempo = Fuß-Tempo der jeweiligen Mocap-Laufanimation (der Wurzelweg mancher Läufe ist zu schnell).
- Neue Kopien `Bow_St_Jump_Idle/Walk/Run_Ash_MH` (ohne Wurzelweg); Zeilen `Ash_Bogen_Sprung_*`, `Ash_Bogen_Landung_*`, `Ash_Bogen_Fallen`,
  `Ash_Bogen_Leerlauf_1..3` (Bow_St_Idle02..04), `Ash_Bogen_LeerlaufCr_1..3` (Bow_Cr_Idle02..04); `Ash_Bogen_Leerlauf_4` entfällt.
- `AC_AshBogen`: `BgSprung`, `BgLeerlauf` neu; `BP_AshPlayerCharacter.AshBogenDrehen`: Tempo je Laufrichtung.


## Bogen biegt sich + Köcher (Task 12, 17.10.)

- Skelett-Bögen `Content/Ash/Items/SK_AshBow_Wood`, `HunterBow/SK_AshBow_Hunter`, `Longbow/SK_AshBow_Long`, `LegendBow/SK_AshBow_Legend`,
  gemeinsames Skelett `Content/Ash/Items/SKEL_AshBogen` (Knochen `griff`, `arm_o_1/2`, `spitze_o`, `arm_u_1/2`, `spitze_u`, `sehne`).
  Gebaut aus den statischen Modellen mit `Tools/blender/bogen_rig.py`; Lang- und legendärer Bogen haben eine eingesetzte Sehne (das Modell hatte keine).
- Biege-Animation `Content/Ash/Items/ABP_AshBogenBiegen`; Bauteil **AshBogenSK** in den vier Bogen-BPs (gleiche Lage wie AshMesh).
- Köcher: Quixel-Lederköcher 01 `Vendor/Quixel_Quiver_Leather_01/SM_xjsjdis_tier_1` (17.10. nachmittags; die Archery-Kopie
  `Ash/Items/Quiver` ist gelöscht); Bauteile **AshKoecher** / **AshKoecherPfeile** an `BP_AshPlayerCharacter`, Sockel
  `AshHalter_Ruecken_Koecher` (spine_03) am Körper `SKM_MH_Ash_M_BodyMesh`.
- `AC_AshBogen`: `BgKoecherRechnen` (Server), `BgKoecherZeigen` (jeder Rechner).

## Patrouille aktiv ohne Zielen (17.10. nachmittags, S7even)

- Neu umgerechnet: `Bow_Patrol_Idle01..14`, `Bow_Patrol_Walk`, `Bow_Patrol_Run`, `Bow_Patrol_Act_Walk`, `Bow_Patrol_Act_Idle01`,
  `Bow_MeleeHit01..09` (Treffer-Reaktionen, noch nicht eingebaut) – `bogen_setup.py umrechnen2` (Liste `PATROUILLE`).
- Mischraum `BS_Ash_BowMocap_Patrol` (Kopie der Achsen von `BS_Ash_BowMocap_Stand`, jede Richtung vorwärts); `ABP_AshFigur` gesenkt aufrecht.
- Leerlauf-Zeilen `Ash_Bogen_Leerlauf_1..4` = `Bow_Patrol_Act_Idle02..05`.
- `BP_AshPlayerCharacter.AshBogenDrehen`: ohne Zielen aufrecht in Laufrichtung, Tempo `AshBogenTempoPatrouille`; `AC_AshKampf.DrehTick`: keine Bogen-Dreh-Schritte.

## Archer-Bewegung (18.10., ersetzt „Patrouille aktiv“)

- Quelle `Vendor/ArcherAnimsetPro` (UE4-Mannequin), Umrechner `Characters/Animations/IK_UE4Mannequin_Archer` + `RTG_Archer_To_MH`,
  Ziel `Characters/Animations/Bewegung/MH/Archer/*_MH`: 319 Animationen (In-Place für Fortbewegung/Zielen, Root Motion für Drehen,
  Ausweichen, Treffer, Tod, Sprung) + 48 Root-Motion-Fassungen für Anlauf/Stopp (`Bow_Run/Walk/Crouch_*_Start/Stop_*_MH`).
- Eigene Kopien: `A_Ash_BowMove_IP_Aim_Pull_Halten` (Spannen, Endstand bis 10 s), `A_Ash_BowMove_Falling_Loop_Edit` (Fallen ohne Root Motion).
- Mischräume `Bewegung/BS_Ash_BowMove_Stand/StZiel/Cr/CrZiel`, Zielversätze `Bewegung/AO_Ash_BowMove_Stand/StZiel/Cr/CrZiel`; die 36 LookAt-Posen
  sind additiv (Grundpose LookAt_C).
- Zeilen in `DT_AshAnimations_Player`: `Ash_Bogen_Archer_*` (Leerlauf, Drehen_*, Anlauf_*, Stopp_*, Spannen, Schuss_*, ZielAn_*, ZielAus,
  Ausweichen_*, Treffer_*, Tod_*, Fallen, Landung).
- Logik: `AC_AshBogen.BgAnlaufStopp`, `BgZielWechsel`, `BgSpielen` (merkt `LetzteMontage`); `AC_AshKampf.DrehTick` (Bogen-Dreh-Schritte wieder
  an); `AC_AshDodge.Rollen` (16 Bogen-Plätze); `BP_AshPlayerCharacter.AshBogenDrehen`, `AshSetHitReaction`, `AshHealthZero`;
  `AC_AshHolster.ZiehAnims` 8–11.
- Werkzeuge: `bogen_setup.py archer_umrechnen/archer_pruefen/archer_misch/archer_abp/archer_drehen/archer_startstopp/archer_treffer_tod/
  archer_ausweichen/archer_fallen/archer_zielen`, `add_bogen.mjs abp/drehen/anlaufstopp/zielwechsel/treffer/tod`, `add_kampf.mjs bauteil
  --only DrehTick`, `add_dodge.mjs --only Rollen`, `bewegung_setup.py halterung_daten/zieh_marken`.
- Nicht mehr benutzt (liegen noch, nichts gelöscht): `BS_Ash_BowMocap_Patrol`, `BS_Ash_BowMocap_Stand/Cr`, `AO_Ash_BowMocap_Stand/Cr`, die Patrouille- und
  Mocap-Bewegungs-Animationen, die In-Place-Fassungen der Archer-Anlauf/Stopp-Animationen.
