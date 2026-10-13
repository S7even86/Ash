# Bogen – wo welche Datei liegt (Stand 13.10.2026)

Im Editor: Content Browser → `Content/…`

## Animationen (Anim Sequences) – benutzt vom Spiel

Ordner **`Content/Ash/Characters/Animations/Bewegung/MH/Bogen/`** (83 Dateien, alle `…_MH`, auf den MetaHuman umgerechnet)

| Wofür | Stehend | Geduckt |
|---|---|---|
| Stehen | `Bow_St_Idle01_MH` | `Bow_Cr_Idle01_MH` |
| Gehen (8 Richtungen) | `Bow_St_Walk_F/B/45L/45R/90L/90R/135L/135R_MH` | `Bow_Cr_Walk_…_MH` |
| Laufen (8 Richtungen) | `Bow_St_Run_…_MH` | `Bow_Cr_Run_…_MH` |
| Oberkörper „bereit“ (Bogen gesenkt) | `Bow_Patrol_Act_Idle01_MH` | – |
| Ziel-Posen (17) | `Bow_St_Aim_CC/45U/90U/…_MH` | `Bow_Cr_Aim_…_MH` |
| Spannen (linke Taste halten) | `Bow_St_Spannen_MH` | – |
| Schuss (loslassen) | `Bow_St_Shoot_Light_MH` (benutzt), `Bow_St_Shoot_Hard_MH` (noch nicht) | `Bow_Cr_Shoot_Light/Hard_MH` (noch nicht) |
| Ziehen vom Rücken | `Bow_St_TakeUp_MH` | `Bow_Cr_TakeUp_MH` |
| Wegstecken auf den Rücken | `Bow_St_HideUp_MH` | `Bow_Cr_HideUp_MH` |
| Sprint | `Bow_Sprint_MH` | – |
| unbenutzt | `Bow_St/Cr_TakeDown_MH`, `Bow_St/Cr_HideDown_MH` (greifen zur Hüfte) | |

Originale (unverändert, nicht im Git): `Content/Vendor/Bow_MocapAnimPack/Animations/…`

## Montagen

**Keine eigenen Montage-Dateien.** Alle Bogen-Montagen entstehen beim Abspielen aus den Animationen oben („dynamische Montage“):
- Spannen und Schuss: aus der Tabelle **`Content/Ash/Characters/Animations/DT_AshAnimations_Player`**, Zeilen `Charge_Start_Bow` und `Charge_Release_Bow` (Kanal `UpperBody`).
- Ziehen und Wegstecken: aus **`Content/Ash/Systems/Combat/AC_AshHolster`**, Liste `ZiehAnims`, Einträge 8–11 (Kanal `UpperBody`, Rate `ZiehRate` 1,2).

## Mischräume und Zielrichtung

Ordner **`Content/Ash/Characters/Animations/Bewegung/`**
- `BS_AshBogen_St`, `BS_AshBogen_Cr` – Laufen 8 Richtungen × Tempo
- `AO_AshBogen_St`, `AO_AshBogen_Cr` – Zielrichtung
- `IK_AshBogen`, `RTG_AshBogen_To_MH` – Umrechner Paket → MetaHuman

## Wo es eingebaut ist

- `Bewegung/ABP_AshFigur` – AnimGraph (Bogen-Weiche vor `AshVorOberkoerper`), Funktion `AshBogenUpdate`
- `Bewegung/ABP_AshJessSchicht` – Funktion `AshFindPuppet` (Haltung 4 = Bogen)
- `Characters/Player/BP_AshPlayerCharacter` – Funktionen `AshBogenDrehen` (Drehung, Tempo; Stellknöpfe `AshBogenTempo`, `AshBogenDrehTempo`) und `AshBogenPfeil` (Pfeil an die Hände)
