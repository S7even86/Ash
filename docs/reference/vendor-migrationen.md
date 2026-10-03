# Vendor-Migrationen (Lager → Ash)

Ablauf und Regeln: `docs/superpowers/specs/2026-09-30-ash-lager-design.md`. Lager: `G:\AshLager\AshLager`. Lizenzstand der Lager-Ordner: `docs/reference/lager-lizenzen.md`. Nicht im Git: `Ash/Content/Vendor/`.

Werkzeuge: `Tools/lager_sort_pack.py <Pack>` → `Tools/lager_deps.py <Pack> <Unterordner>` → (Ash zu) `Tools/lager_migrate.py <Pack> <Unterordner>` → (Ash offen) `Tools/check_vendor_migration.py <Pack>`. Aufruf jeweils über `Tools/ue_remote.py "<skript> <args>" --project AshLager|Ash`.

| Datum | Pack (Fab, Hersteller, Engine) | Ordner in Ash | Übernommen | Größe | Plugins | Prüfung |
|---|---|---|---|---|---|---|
| 2026-10-01 | Animal Variety Pack (Protofactor, 5.5) | `Vendor/AnimalVarietyPack/Wolf/` | SK_Wolf + Skelett + Physics Asset, 29 Animationen, 6 Materialien, 7 Texturen (45) | 116 MB | – (nur Engine + ACLPlugin, beide Standard) | `check_vendor_migration.py` PASSED; S7even 02.10.: „Wolf ok“ |
| 2026-10-04 | Close Combat Animset (5.6) | `Vendor/CloseCombatAnimSet/` | 9 Treffer-Reaktionen (Root Motion) + UE4-Mannequin (Skelett, Mesh, Material) (26) | 17 MB | – (Engine + ACLPlugin) | `check_vendor_migration.py` PASSED; umgerechnet auf MetaHuman `Tools/retarget_combat_anims.py` (Paket 7a) |
| 2026-10-04 | Flexible Combat System – Basic (Jon Beardsell, 5.6; Animationen laut Hersteller aus Epics Paragon-Figuren) | `Vendor/FlexibleCombatSystem/` | nur `Roll` + UE4-Mannequin des Pakets mit Materialien (76) – Quelle `G:\FlexibleCombatSystem`, ins Lager kopiert | 281 MB | – (Engine) | `check_vendor_migration.py` PASSED; S7even 04.10.: Ausweichen = Rolle |
| 2026-10-03 | Fantasy Characters (Pack) / Bugrimov Maksim (Lager-Ordner `Fantasy_Pack`) | `Vendor/Fantasy_Pack/` | 92 Animationen + Banditen-Figuren Barbarian, Fantasy_Barbarian, RPG_Knight, Viking_Ulf, Warrior (234 Pakete; Zwerg/Golem/Ork/Troll/Werwolf bleiben im Lager); UE4-Mannequin-Skelett (`DemoScene/Mesh/UE4_Mannequin_Skeleton`, kam als Abhängigkeit mit) | 393 MB | – (Engine + ACLPlugin) | `check_vendor_migration.py` 3 Hinweise nur an der Vorschau-Puppe `DemoScene/Mesh/SK_Mannequin` (keine Physik, Material-Slots leer) – harmlos; für Paket 7b |

## Befunde

- **Prüfskript-Kontrollen (01.10.):** Gegenprobe `GibtEsNicht` → FAILED (richtig). Vergleich mit dem älteren Pack `BasicPickaxe` → FAILED, weil dessen Vorführkarte `_Showcase/BasicPickaxe_Showcase` auf `/Engine/EngineSky/M_SkyTimeOfDay` zeigt, das es in UE 5.8 nicht mehr gibt. Das ist ein echter, harmloser Fehler in einer Demo-Karte des Herstellers, kein Fehler der Prüfung.
- **Einsortieren im Lager:** `rename_directory` ließ beim Animal Variety Pack 57 von 220 Assets als unbenutzte Duplikate am alten Ort stehen; `lager_sort_pack.py` räumt das inzwischen selbst auf.
