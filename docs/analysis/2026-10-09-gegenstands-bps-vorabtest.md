# Vorab-Test Gegenstands-BPs (Plan 2026-10-08, Task 1)

Stand 10.10.2026, Zweig `item-bps`. Gemessen mit Play (2 Spieler, Server + Mitspieler) auf L_AshTests; Tabellen nur im Speicher
geändert und danach ungespeichert neu geladen (git zeigt keine Tabellen-Änderung). ESRPG-Graphen gelesen (nur lesen), Abzüge in
`.superpowers/sdd/2026-10-08-eigene-gegenstands-bps/graphs/`.

## Die vier Fragen

| Frage | Antwort | Messwert |
|---|---|---|
| 1. Reicht eine leere Modell-Spalte, damit das Modell aus dem BP kommt? | **Hand: nein. Stationen: ja.** | Fackel mit leerer Spalte zeigt das ESRPG-Modell `SM_Torch_001` (Vorgabe im ESRPG-BP), nicht unser Modell. Werkbank mit leerer Spalte behält das Modell aus dem BP (aufgestellt: `SM_Garden_Potting_Bench`, mit und ohne Spalte gleich). |
| 2. Woher nimmt die Aufstell-Vorschau ihr Modell? | **Aus der Klasse**, nicht aus der Spalte. | Vorschau = die Tabellen-Klasse wird gespawnt; bei leerer Spalte zeigt sie das BP-Modell. |
| 3. Kann `AC_AshShowStaticMesh` weg? | **Noch nicht.** | `BP_Building_Workbench` versteckt beim Start (Ereignis `UpdateBuildedMeshes`) das Standmodell und zeigt das Skelett. Weg erst, wenn unser Kind dieses Ereignis überschreibt (in Task 3 prüfen). |
| 4. Sehen beide Spieler dasselbe? | **Ja.** | Fackel und Werkbank auf Server und Mitspieler gleich (Modell, sichtbar/unsichtbar). |

## Wo ESRPG das Modell setzt

- **(a) Hand-Gegenstände** (`BP_UsableItem_Base`): Das Bau-Skript (nur auf dem Server) nimmt das Modell aus der Tabellenzeile; ist
  dort keins, nimmt es `DefaultStaticMesh` bzw. `DefaultSkeletalMesh` aus den Einstellungen des BPs. `UpdateStaticMesh` /
  `UpdateSkeletalMesh` setzen es aus den Spawn-Einstellungen, `OnRep_StaticMesh` / `OnRep_SkeletalMesh` geben es an den Mitspieler
  weiter. `OnRep_RelativeTransform` legt die Tabellen-Lage (`RelativeTransform`) **immer** auf das `StaticMeshComponent`.
  `GetSocketTransform` nimmt das Skelett, wenn es eins gibt, sonst das Standmodell.
- **(b) Stationen** (`BP_Building_BaseObject`): `UpdateBuildingVariables` setzt das Modell nur, wenn die Tabelle eins hat (dann auch
  `CorrectMeshTransform`, falls nicht neutral); nur auf dem Server. Leere Spalte → BP-Modell bleibt.
- **(c) Vorschau** (`BP_BuildingComponent.StartBuildObject`): spawnt die Klasse aus der Tabelle mit dem Gebäude-Eintrag; das Modell
  kommt damit aus dem BP (bzw. aus der Spalte, wenn befüllt).
- **(d) Ausrüsten aus der Schnellleiste** (`BP_PlayerManagerComponent`): `TryToSelectHotbarSlot_Server`, `QuickEquipItem_Server`,
  `QuickActionHotbarSlot_Server`, `UpdateSelectedHotbarSlot_Server`, `TryHotbarSlotSubInteraction_Server(Release, Slot)`. Ein
  Prüfskript ruft im Play die Server-Funktion am Spieler-Bauteil auf (genaue Parameter von `TryToSelectHotbarSlot_Server` liest
  Task 2 beim Bau des Prüfskripts).
- Fackel (`BP_UsableItem_Torch`): Feuer (Partikel), Licht, Ton und Modelle sind eigene Bauteile im BP, alle auf dem Ursprung, kein
  Socket. Beim Start flackert das Licht (Zeitleiste); `SetItemHiddenInGame` schaltet Sichtbarkeit und Ton.

## Bogen-Regel (Befund und Behebung 10.10.)

Der Pfeil startet am Socket des **ESRPG-Bogenskeletts**. Seit 07.10. war dieses Skelett in `BP_AshBow` „im Spiel versteckt“ – dann
stimmt die Socket-Lage nicht und der Pfeil fällt 3–6 m neben dem Schützen. Regel: **Skelett aktiv lassen, nur nicht zeichnen**
(`render_in_main_pass` aus, kein Schatten). Behoben in `dfae05ade`, Prüfung Banditen-Pfeile grün.

## Entscheidung je Gruppe

- **Hand:** Spalte leeren reicht **nicht**. Das Kind setzt im eigenen BP `DefaultStaticMesh`/`DefaultSkeletalMesh` auf unser Modell
  **und** hängt unser Modell als **eigenes Bauteil** an (Griff-Lage dort), weil die Tabellen-Lage immer auf das `StaticMeshComponent`
  geschrieben wird. Das ESRPG-Standmodell bleibt leer bzw. unsichtbar; beim Bogen das Skelett wie oben.
- **Stationen:** Modell-Spalte **leeren** reicht; Modell kommt aus dem Kind-BP. Vorschau nutzt die Klasse → Spalte bleibt leer.
- **`AC_AshShowStaticMesh`:** **bleibt** vorerst; Task 3 prüft, ob das Überschreiben von `UpdateBuildedMeshes` im Kind ihn ersetzt.
