# Bogen: eigener Animationssatz, Zielen, Drehung zur Kamera – Entwurf

Stand 13.10.2026, Chat Animationen. Entscheidungen S7even (13.10.): ganzer Satz; mit Bogen in der Hand immer zur Kamera drehen;
Zielen = Kamera über die Schulter heranholen; rechte Taste **halten** statt umschalten; Weg A „zwei Stufen“; „lets go“.

## Ziel

Mit Bogen in der Hand bewegt sich die Figur wie ein Bogenschütze aus einem Guss: Bogen gesenkt beim Gehen (auch seitwärts und
rückwärts, Blick zur Kamera), mit gehaltener rechter Taste voll gespannt mit Zielrichtung und Schulterkamera, linke Taste halten
lädt, loslassen schießt (leicht/stark). Ziehen vom Rücken und Wegstecken mit eigener Bewegung. Behebt: „bei gezogenem Bogen dreht
sich die Figur nicht zur Kamera“.

## Quelle

Lager `Vendor/Bow_MocapAnimPack` (UE4-Mannequin-Knochennamen, Skelett `Bow_Mannequin_A_Skeleton`, keine Wurzelbewegung), laut S7even
über Patreon. Messung (Abstand der Hände): Sätze `Bow_St_*`/`Bow_Cr_*` = immer voll gespannt (84 cm), `Bow_Patrol_Act_*` = gesenkt (35 cm).

| Wofür | Stehend | Geduckt |
|---|---|---|
| Stehen | `Bow_St_Idle01` | `Bow_Cr_Idle01` |
| Gehen 8 Richtungen | `Bow_St_Walk_F/B/45L/45R/90L/90R/135L/135R` | `Bow_Cr_Walk_…` |
| Laufen 8 Richtungen | `Bow_St_Run_…` (8) | `Bow_Cr_Run_…` (8) |
| Oberkörper gesenkt | `Bow_Patrol_Act_Idle01` | dieselbe |
| Zielrichtung (17 Posen) | `Bow_St_Aim_CC/45U/90U/45D/90D/45L/90L/45R/90R/90L45U/90L90U/90L45D/90L90D/90R45U/90R90U/90R45D/90R90D` | `Bow_Cr_Aim_…` |
| Schuss leicht / stark | `Bow_St_Shoot_Light/Hard` | `Bow_Cr_Shoot_Light/Hard` |
| Ziehen / Wegstecken | `Bow_St_TakeUp` / `Bow_St_HideDown` (vorläufig, Filmstreifen prüft Take/Hide Up/Down) | `Bow_Cr_TakeUp` / `Bow_Cr_HideDown` |
| Sprinten | `Bow_Sprint` | – |

Nicht im ersten Bau: `_IPC`-Kopien, Idle02–04, Kreisläufe, Patrouille, Nahkampf, Treffer/Tod, Ausweichen, Sprünge, Betäubung,
Aufheben, Drehen auf der Stelle, Übergangs-Animationen (zuerst weiches Überblenden).

## Aufbau

1. **Übertragen + Umrechnen.** Ganzes Paket Lager → Ash `/Game/Vendor/Bow_MocapAnimPack` (Ash geschlossen, `lager_migrate.py`).
   Eigener Umrechner `RTG_AshBogen_To_MH` (IK-Rig des Bogen-Skeletts automatisch erzeugt, Ziel Epics `IK_MH_IKRig`, Wurzel-Regel wie
   `umrechner`). Die Liste oben → `/Game/Ash/Characters/Animations/Bewegung/MH/Bogen/*_MH` (Unterordner neu, mit diesem Entwurf freigegeben).
2. **Mischräume.** `BS_AshBogen_St`, `BS_AshBogen_Cr`: Richtung −180…180 × Tempo 0 / Gehen / Laufen (Tempo-Werte aus den Animationen
   gemessen). `AO_AshBogen_St`, `AO_AshBogen_Cr`: Gier −90…90 × Neigung −90…90 aus den 17 Posen (additiv zur Mitte `Aim_CC`).
3. **Haltung „Bogen“ (4).** `AshFindPuppet` (`bewegung_abp.mjs`) liefert 4 für die vier Ash-Bögen (statt 3 = ESRPG-Arme). In
   `ABP_AshFigur` eine Weiche vor dem Oberkörper-Kanal: Haltung 4 → Beine aus `BS_AshBogen_St/Cr` (Richtung = Geschwindigkeit relativ
   zum Körper, Tempo = Bodentempo); Oberkörper ab `spine_01`: **bereit** = `Bow_Patrol_Act_Idle01`, **zielen** (`ShouldAiming`) = Mischraum +
   `AO_AshBogen_*` (Kontroll-Neigung über `GetBaseAimRotation`, repliziert). Wechsel 0,2 s. Sprinten: `Bow_Sprint` ganzer Körper.
4. **Drehung.** `BP_AshPlayerCharacter.AshBogenDrehen` (jedes Bild aus `AshKomboLenken`): Haltung 4 und nicht Sprint → Bewegung dreht
   nicht zur Laufrichtung, sondern weich zur Steuer-Gier (`OrientRotationToMovement` aus, `UseControllerDesiredRotation` an, Drehtempo
   Stellknopf); sonst die alten Werte zurück (beim ersten Bild gemerkt).
5. **Zielen halten + Kamera.** ESRPG-Eingabe: Loslassen der rechten Taste schaltet Zielen aus, wenn es an ist (Änderung in
   `docs/archiv/esrpg/esrpg-changes.md`). Schulterkamera über ESRPGs Zielkamera-Werte der Bogen-Haltung (`AimingCameraOffset/Length`, Stellknöpfe).
6. **Schießen.** Die Schuss-Zeile(n) des Bogens in `DT_AshAnimations_Player` zeigen auf `Bow_St/Cr_Shoot_Light_MH`; voll geladen
   (Lade-Anteil ≥ Stellknopf 0,8) → `_Hard`. Pfeil-Abschuss bleibt ESRPG (Zeitpunkt = Marke an der Loslass-Stelle, gemessen an der
   schnellsten Öffnung der Hände).
7. **Ziehen/Wegstecken.** `AC_AshHolster` bekommt für Bögen eigene Zieh-Animationen (Art 4 in `ART`, 4 neue Einträge in `ZiehAnims`:
   TakeUp/HideDown × stehend/geduckt; Griff-Zeit aus der Hand-Bewegung). Bogen hängt weiter an `AshHalter_Ruecken_<Bogen>`.

## Fehler und Ränder

- Kein Bogen-Modell im Haltungs-Weg (Gegenstand ohne `AshMesh`) → Haltung bleibt wie heute (3).
- Zielen im Sprint → Sprint endet (ESRPG-Regel bleibt); Zielen geduckt → Cr-Satz.
- Ich-Sicht: bleibt unverändert (eigener Weg, nicht Teil dieses Baus).
- Koop: Haltung, Zielen, Neigung und Drehung laufen über bereits replizierte Werte; Prüfung mit 2 Fenstern nur bei Bildschirm an.

## Prüfung (check_gasp_bewegung.py, RED→GREEN, je Schritt ≤ 5 Play-Läufe)

- `bogen_haltung_bew`: Bogen in der Hand → Haltung 4, Schwert → 1.
- `bogen_dreh_bew`: Bogen, Kamera 90° drehen → Figur folgt in ≤ 0,6 s auf ≤ 10°; seitwärts laufen → Figur bleibt zur Kamera; Sprint → dreht zur Laufrichtung.
- `bogen_lauf_bew`: seitwärts/rückwärts → Bogen-Mischraum aktiv, Fuß-Rutschen ≤ Grenze wie `duck_sprint_bew`.
- `bogen_ziel_bew`: rechte Taste halten → zielt, Kamera-Arm kürzer; loslassen → aus.
- `bogen_schuss_bew`: laden + loslassen → Pfeil fliegt, Schuss-Montage leicht/stark je Ladezeit.
- `zieh_serie_bew` mit Bogen → Bildserie Ziehen/Wegstecken.
