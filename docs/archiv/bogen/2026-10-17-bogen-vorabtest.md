# Bogen-Kapitel – Vorab-Prüfung (Task 1, 17.10.2026 nachts)

Plan `docs/superpowers/plans/2026-10-17-bogen-kapitel.md`, Werte in `Tools/archiv-altes-ash/bogen_fakten.py`, Probe `Tools/archiv-altes-ash/bogen_vorab.py`.
Nur gelesen und gemessen, nichts gespeichert.

## Wie der alte Bogen läuft

- **Linksklick** → ESRPG `ItemMainInteraction(Release, Container, Slot)` auf dem Server. Gegenstand „aufladbar“ → Drücken =
  `TryChargeInteraction` (prüft Pfeile über `CheckAmmo`, spielt `ChargeStartAnims`, `SetChargingMode true`), Loslassen =
  `SetChargingMode false`; eine Marke in der Animation ruft `CheckChargeRelease` → Schuss-Animation → `LaunchItem` → `ItemUsed_Server`
  → Fähigkeit `BP_Ability_Launch` erzeugt das Geschoss, `TryToConsumeItem_BPI` zieht den Pfeil ab.
- **Rechtsklick** → `ItemSubInteraction` → `SetAimingMode(true/false)` (Halten = zielen, Zielkamera). Bleibt so.
- **Bogen-Item** (`BP_UsableItem_Bow`) spielt nur die Spann-/Schuss-Animation am Bogen-Skelett und zeigt den Pfeil.
- **Geschoss-Basis** `BP_Projectile_Base` kann schon: Kopftreffer (`CriticalBoneNames` der Figur, bei allen Gegnern `head`) mit
  Krit-Faktor und Kopftreffer-Meldung, Schaden mit Verursacher, Stoß, Baum-/Erzschaden, Ton/Partikel/Abziehbild je Fläche.
- **Haltbarkeit**: `TryToChangeItemDurability(Container, Slot, Wert)`.
- **Status-Effekte** für Runde 4: `BP_StatusEffect_TickDamage` (Schaden über Zeit), `BP_StatusEffect_OverrideSpeed` (langsamer).
- **Asset-Wechsel** (17.10.): `BP_AshPlayerCharacter` überschreibt `CheckAmmo` und merkt `AshLastAmmo`; `BP_AshArrowProjectile`
  Pfeilarten-Faktoren Holz 0,67 / Feuerstein 1 / Eisen 1,5 / Stahl 2, `AshArrowFate` stellt den steckenden Pfeil auf die richtige Art.
  Nach dem Umbau `check_weapons.py pfeilarten` und `schaerfen` laufen lassen.

## Tasten

- **R** = ESRPG „Reload“ (Nachladen), beim Bogen ohne Wirkung → R wird beim Zielen mit Bogen zur Schussart-Taste.
- **Mausrad** = Bauen und Karten-Zoom; beim Zielen mit Bogen frei.

## Fertigkeiten

Das Fertigkeiten-System (Fernkampf-Stufen, Vorteile, Erfahrung durch Treffer) ist **noch nicht gebaut** – das Fenster ist ein Platzhalter
für Paket 9. Folge: Zielwackeln/Spannzeit-Vorteile wirken vorerst nicht (Faktor 1), und Mehrfachschuss (Stufe 4) und Pfeilregen
(Stufe 7) brauchen bis Paket 9 eine andere Freischaltung → **Frage an S7even vor Runde 4.**

## Wurzelweg der neuen Bogen-Animationen (Original-Paket)

| Gruppe | Befund | Folge |
|---|---|---|
| Bogen-Schläge | Wurzel bewegt sich mit (bis 43 cm) | Wurzelweg nutzen |
| Ausweichen | kein Wurzelweg, Becken 31–42 cm raus und zurück | Weg (≈150 cm) muss der Code liefern |
| Treffer leicht / geduckt | auf der Stelle | passt |
| Treffer schwer | Wurzelweg 106–159 cm | Wurzelweg nutzen (Rückstoß im Bild) |
| Tod | Wurzel 0, Becken fällt bis 159 cm weg | wie andere Tode: Körper fällt aus der Kapsel |
| Betäubung | Start/Ende ±104–136 cm hin und zurück | Wurzelweg nutzen oder Kopie auf der Stelle |
| Drehen auf der Stelle | St 90L dreht die Wurzel, die anderen nur das Becken | Drehung über Kopie mit Wurzel-Drehung vereinheitlichen |

## Entscheidungen der Nacht (S7even schläft, „zur Not ändern wir Animationen nochmal“)

Stehen als `Ruling:` im Ledger `.superpowers/sdd/2026-10-17-bogen-kapitel/progress.md` und im Morgenbericht.
