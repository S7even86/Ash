# Umrechner auf den MetaHuman – Epic/Anleitung gegen unseren Stand (13.10.2026)

Quellen: Epic-Doku „Retarget MetaHuman Creator Animation“ (dev.epicgames.com/documentation/metahuman/retarget-metahuman-creator-animation),
Community-Anleitung ICVR „Animation Retargeting in UE: From Mixamo to Metahuman“ (Okt. 2024). Ash-Werte per Python gemessen.

## Was Epic/die Anleitung sagen

- **Epic, Körper:** „Retarget Animations“ (Rechtsklick auf die Animation) → Ziel = Körpermodell des MetaHuman → Retarget Asset
  **`RTG_MH_IKRig`** („für den Ganzkörper-IK des MetaHuman optimiert“). Gesicht: Umrechner automatisch erzeugen lassen.
- **Anleitung, eigene Rigs:** Quell- und Ziel-IK-Rig je mit Retarget-Wurzel `pelvis`, Ketten Root/Spine/Neck/Head/Arme/Beine und **je Finger nur
  die 3 Hauptknochen** (keine Mittelhand), **Full-Body-IK-Löser** mit Wurzel `pelvis` und **IK-Zielen `hand_l`, `hand_r`, `ball_l`, `ball_r`**,
  Knochen-Einstellungen (Becken Rotations-Steifheit 1, Wirbelsäule, Schlüsselbeine, Knie mit Vorzugswinkel, Fuß mit Grenzen).
  Im Umrechner: **Retarget-Pose angleichen** (A-/T-Pose, „Create New Pose“ und Arme passend drehen), Ketten-Zuordnung prüfen,
  Wurzel-Übersetzung „Globally Scaled“ (damit IK-Hilfsknochen mitlaufen), Feinschliff über IK-Optionen der Ketten (Blend to Source, Offsets).
- **Anleitung, schnell:** „Retarget Animations“ mit **automatisch erzeugtem Umrechner** – laut Anleitung laufen dabei auch die Finger richtig;
  den erzeugten Umrechner kann man speichern.

## Was in Ash steht (gemessen)

| Umrechner | Quelle → Ziel | IK-Ziele Quelle/Ziel | Schritte (Ops) |
|---|---|---|---|
| **Epic `RTG_MH_IKRig`** | `IK_MH_IKRig` → `IK_MH_IKRig` (**MetaHuman → MetaHuman**) | 4 / 4 | Becken, FK-Ketten, **Schrittlänge (Stride Warping)**, **Fußaufsetzen (Speed Planting)**, IK, **Knie-/Ellbogen-Ausrichtung (Align Pole Vector)**, Kurven |
| unser `RTG_AshManny_To_MH` | `IK_AshManny` (Kopie Epic-Mannequin) → `IK_MH_IKRig` | 4 / 4 | Becken, FK-Ketten, IK, Wurzelbewegung, Kurven |
| unser `RTG_AshBogen_To_MH` | `IK_AshBogen` (automatische Ketten) → `IK_MH_IKRig` | **0** / 4 | Becken, FK-Ketten, IK, Wurzelbewegung, Kurven |

## Unterschiede und was daraus folgt

1. **`RTG_MH_IKRig` rechnet MetaHuman → MetaHuman** (z. B. Epics Vorlage-Animationen auf unseren Körper), nicht von anderen Skeletten.
   Für Pakete mit eigenem Skelett braucht es weiter einen Quell-IK-Rig – aber seine Schritte (Speed Planting, Stride Warping, Pole Vector)
   sollten wir übernehmen.
2. **Unserem Bogen-Quell-Rig fehlen die 4 IK-Ziele** (Hände, Fußballen) → der IK-Schritt tut nichts, Füße/Hände werden nur per Drehung
   übertragen (Fußrutschen, Hände treffen den Griff nicht genau). Beim Manny-Rig sind sie da.
3. **Finger:** Anleitung nimmt nur die 3 Fingerknochen – genau unser Fix vom 13.10. (Mittelhand ohne Quelle).
4. **Retarget-Pose nie verglichen:** A-/T-Pose von Quelle und Ziel nicht geprüft – Ursache für schiefe Arme/Hände möglich.
5. **Automatischer Umrechner** („Retarget Animations“ → automatisch erzeugen) haben wir nie verglichen; er erzeugt Ketten, Ziele und Pose selbst.

## Vorschlag für den neuen Chat „Grundbewegungen“

- Erst einen Vergleich bauen: dieselbe Lauf-Animation (z. B. Simple-Survival-Gehen) über (a) unseren Umrechner, (b) den automatisch
  erzeugten, (c) unseren + Epics Schritte (Speed Planting, Stride Warping, Pole Vector) + geprüfte Retarget-Pose → Fußrutschen und
  Kontrollbilder vergleichen, den besten als Standard nehmen.
- Jeder Quell-Rig bekommt die 4 IK-Ziele + Full-Body-IK (wie die Anleitung), Retarget-Pose wird angeglichen.
- Epics MetaHuman-Vorlage-Animationen (`/MetaHumanCharacter/Optional/Animation/TemplateAnimations`) mit `RTG_MH_IKRig` als Grundlage für die
  Grundbewegungen prüfen (falls installiert).
