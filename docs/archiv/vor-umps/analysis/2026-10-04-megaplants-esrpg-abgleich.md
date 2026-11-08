# Megaplants ↔ ESRPG-/Ash-Ressourcen (04.10.2026)

**Auftrag (S7even):** Alle Megaplants nach Ash (13 aus dem Lager + Nadelbäume, Jungbäume, Boden & Ufer nachladen) und abgleichen, welche ESRPG-/Ash-Ressourcen damit getauscht werden können.

## Bestand erntbarer Ressourcen in Ash (`Content/Ash/Items/Resources`)

| Foliage Type | Komponente | Mesh heute | Megaplant-Ersatz |
|---|---|---|---|
| `FT_AshTree_Oak` (Holz) | `BP_AshInstanced_Oak` | MAE Oak `SM_Oak_Tree_a` | **English Oak** (Stieleiche) |
| `FT_AshTree_Spruce`, `_SpruceValley_01..03` (Holz) | `BP_AshInstanced_Spruce(_02/_03)` | MGE `PN_interactiveSpruceForest/spruce_full_01` | **Norway Spruce** (nachladen) |
| `FT_AshCollectable_Berry` (Beeren) | `BP_AshInstanced_Berry` | ESRPG `SM_Pepper_Stage` (Paprika-Pflanze!) | **Bilberry** (Heidelbeere, nachladen) oder **Lingonberry** (Preiselbeere, im Lager) |
| `FT_AshCollectable_Nettle` (Kraut) | `BP_AshInstanced_Nettle` | MGE `KidneyWeed` | **Stinging Nettle** (Brennnessel) – exakter Treffer |
| `FT_AshCollectable_Moss`, `_MossValley` | `BP_AshInstanced_Moss` | MGE `MattedPratia` | – (kein Moos bei Megaplants, bleibt) |
| `FT_AshCollectable_Yarrow` (Schafgarbe) | `BP_AshInstanced_Yarrow` | MGE `WhiteEverlasting` | – (keine Schafgarbe, bleibt) |

ESRPG-Originale (`EasySurvivalRPG/FoliageType`): Palmen `FT_Palm_001..005` (tropisch, nicht im Tal), `FT_Fern_001` (Farn, sammelbar) – kein Megaplant-Farn; `FT_Flowers_001/002` (rote/blaue Blumen, sammelbar) – optisch evtl. Small Balsam / Wood Anemone; `FT_Grass_001..004` + `FT_Roots_001` (Verstecken im Gras, `Hide_*`) – Gras kommt künftig aus Brushify; Äste, Steine, Klee, Pflanzen ohne Funktion (Deko).

## Neue Ressourcen-Kandidaten aus Megaplants (nur nach Rückfrage)
- Hasel → Haselnüsse; Holunder → Holunderbeeren; Birke → Rinde/Zunder; Rohrkolben/Schilf → `FT_AshCollectable_Reed` (steht schon als Option im Flussplan).
- Weitere Laubbäume (Buche, Hainbuche, Espe, Pappel, Weide, Birke) → entweder Deko oder fällbar mit gleichem Holz (Slice-Spec: „Holz (2 Baumarten)“).

## Blocker: Megaplants sind Skelett-Meshes
- Alle 13 Megaplants im Lager bestehen **nur aus `SK_`-Meshes** (Skeletal Mesh + Skeleton + `WindSettings`, Dynamic-Wind-Plugin), **kein einziges `SM_`**.
- Die ESRPG-Ernte arbeitet mit **`InstancedStaticMeshComponent`** (`BP_AshInstanced_Oak` geprüft): Foliage Type → Instanz → beim Treffer echter Actor. Ein Skelett-Mesh passt da nicht direkt hinein.
- Folge: Tausch ist **nicht** einfach „Mesh im Foliage Type ersetzen“. Vor dem Tausch braucht es einen Spike im Lager. Mögliche Wege (ungeprüft):
  - A) Skelett-Mesh → Static Mesh umwandeln (Editor „Make Static Mesh“). Wind über Knochen geht verloren; prüfen, ob das Material eigenen Wind hat.
  - B) Megaplant als reine Optik (Skinned-Instanz) malen + unsichtbare ESRPG-Instanz für die Ernte an derselben Stelle.
  - C) ESRPG-Instanz-Komponente auf Skinned-Instanzen umbauen (größter Eingriff in ESRPG).
- Deko-Bäume (nicht erntbar) sind davon nicht betroffen.

## Entscheidung 04.10. (S7even)
Megaplants **vorerst nicht nach Ash**, solange nicht geklärt ist, ob man sie über ESRPG fällen/ernten kann. Damit entfällt vorerst auch das Plugin „Procedural Vegetation Editor“ in Ash. Nächster Schritt später: Spike im Lager (Wege A/B/C oben). Nachladen (Nadelbäume, Jungbäume, Boden & Ufer) ebenfalls erst danach.
