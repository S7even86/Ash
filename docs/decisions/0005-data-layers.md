# Entscheidung 0005: Runtime Data Layers und Speichern

Datum: 2026-09-29 · Status: **entschieden** · Bezug: Spec v2 §4.2 „Weltzustand“/„Siegel“, §4.4 Data Layers pro Region, §7 Risiko „Runtime-Data-Layer + ESRPG-Speichern“, Plan v2 Task 4 Spike B, Paket 10/11

## Frage
Die sichtbare Erholung des Tals nach der Siegel-Reparatur soll über Runtime Data Layers laufen (`DL_Valley_Corrupted` aus, `DL_Valley_Healthy` an). Bleibt ein zur Laufzeit umgeschalteter Data Layer über ESRPG-Speichern/-Laden erhalten?

## Vorgehen
- Testkarte `/Game/Ash/Spike/Demo_WP` (lokal, nicht im Repo), Skripte `Tools/archiv-altes-ash/spike_b_setup.py` und `Tools/archiv-altes-ash/spike_b_toggle.py`.
- Data Layer Asset `DL_SpikeCorrupted` (Typ Runtime), Instanz in der Karte mit Anfangszustand **Unloaded**, 3 Würfel zugeordnet.
- PIE (1 Spieler, S7even): Zustand gelesen, per `wp.Runtime.SetDataLayerRuntimeState Activated DL_SpikeCorrupted` (Server) eingeschaltet, mit ESRPG gespeichert (Pos1 → Save), PIE beendet, neu gestartet, geladen (Pos1 → Load → Yes).

## Messung

| Zeitpunkt | Zustand `DL_SpikeCorrupted` | Würfel in der Spielwelt |
|---|---|---|
| Spielstart | Unloaded | 0 (im Spiel unsichtbar, im Editor sichtbar) |
| nach dem Einschalten | **Activated** | **3** (S7even sieht sie) |
| nach Speichern → Neustart → Laden (`LoadMap Demo_WP`) | **Unloaded** | **0** |

**Ergebnis:** ESRPG speichert den Laufzeit-Zustand von Data Layers **nicht**. Beim Laden öffnet ESRPG die Karte neu, alle Layer stehen wieder auf ihrem Anfangszustand.

## Entscheidung
1. **Der Weltzustand speichert die Layer-Zustände selbst:** `BP_AshWorldState` (Server, `BPI_SaveData`, nicht räumlich geladen) führt pro Region den Zustand (`FAshRegionState`, u. a. `SealState`) und leitet daraus die Layer ab (z. B. `SealState = repariert` → `DL_Valley_Corrupted` Unloaded, `DL_Valley_Healthy` Activated).
2. **Nach dem Laden** (in `LoadData_BPI` bzw. beim ersten Tick nach dem Laden) setzt `BP_AshWorldState` auf dem Server die Layer über den Data-Layer-Manager/-Subsystem („Set Data Layer Instance Runtime State“). Clients bekommen den Zustand über die World-Partition-Replikation.
3. Die Layer selbst bekommen den Anfangszustand, der zu einem **neuen Spiel** passt (verdorben aktiv, gesund aus); der Weltzustand ist die einzige Quelle der Wahrheit.
4. Umschalten nur auf dem Server (Autorität); keine Layer-Logik in Level-Blueprints.

## Noch zu prüfen (Paket 10)
- Replikation zum Client beim Umschalten und nach dem Laden (Koop-Test mit 2 Spielern).
- Nachlade-Ruckler beim Aktivieren großer Layer (Foliage/Nester) messen.
- Speichern/Laden mit Actors mit `BPI_SaveData` **innerhalb** eines Layers: nicht vorsehen – Speicher-Actors gehören nicht in Runtime Data Layers (Regel ergänzt zu DEC1).

## Kosten bei Irrtum
Gering: Die Wiederherstellung ist eine kleine Funktion im Weltzustand. Falls Layer-Umschalten zur Laufzeit Probleme macht (Replikation, Ruckler), bleibt der Rückfall aus Spec §7: Verderbnis nur über Spawn-Tabellen + Post-Process, Foliage-Wechsel P1.
