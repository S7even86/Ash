# Sichtung: Bögen, Pfeile und Halter im Lager (19.10.2026)

Auftrag S7even 19.10. abends: „Such mir im Lager alle Bögen zusammen, die ich habe, und pack sie auf eine Karte; such auch nach einem
Halter für Bögen – und alle Pfeile.“ Hintergrund: Die vier Bögen in Ash (Hunter/Wood/Long/Legend) und der Pfeil sind ESRPG-Modelle,
die S7even ersetzen will. Gehört zum **Bogen-Kapitel**.

## 1. Die Karte

`G:\AshLager\AshLager\Content\Sichtung\L_Sichtung_10_Bogen` (Lager, nicht Ash). Lager öffnen: `G:\AshLager\AshLager\AshLager.uproject`,
**Ash vorher schließen** (Arbeitsspeicher). Drei Reihen von oben: **Bögen** (1–23), **Pfeile** (24–38), **Halter** (39–58), jedes Modell in
Originalgröße mit blauem Schild (Nummer, Modellname, Paket). Bitte wie bei den anderen Karten **Nummern nennen** (gut / weg / Frage).

Bau: `Tools/lager_ressourcen_karte.py bogen` (Lager geschlossen, ohne Grafik, 2 Minuten); Liste der Modelle in
`Tools/archiv-altes-ash/ressourcen_sichtung_packs.json` unter `bogen`; Messwerte in `G:/AshLager/AshLager/Saved/ressourcen_bogen.json`.
Kontrollbilder: auf Wunsch von S7even weggelassen („mir reicht die Map“); die Skripte `Tools/archiv-altes-ash/sichtung_bogen_bilder.py` (Editor-Ansicht + HighResShot, 3 Modelle je Bild) und `Tools/archiv-altes-ash/sichtung_bogen_bilder_zusammen.py` bleiben für später.

Neu ins Lager geholt (Herkunft in `docs/reference/lager-lizenzen.md`, Nachtrag 19.10.): **GanzSe Free Weapons** (Fab, aus dem
Launcher-Zwischenspeicher) und die **UMSP-Köcher, Holzbogen und Pfeile** (16 Dateien aus `E:\Unreal Projekte Clean\UMSP`).

## 2. Alle Nummern

Dreiecke = sichtbares Netz; bei Nanite-Modellen in Klammern das volle Nanite-Netz. Skelett = Skeletal Mesh (Sehne biegt sich mit),
Dreiecke dort ohne Grafik nicht messbar. Länge/Höhe = größte Ausdehnung in cm. Textur = größte Textur in Pixeln.

### Bögen

| Nr | Modell | Paket | Länge/Höhe | Dreiecke | Textur | Kurzurteil |
|---|---|---|---|---|---|---|
| 1 | `SM_xiwkeab_tier_1` | Quixel Bow Wood 01 (Fab, gekauft 06.10.) | 178 cm | 1.054 (Nanite 15.156) | 4096 | ✔✔ echter Scan-Langbogen, einzige Spitzenqualität; starr (keine Sehne) |
| 2 | `survival_kit_bow` | Survival Kit Bow (Fab, CC-BY) | 200 cm | 2.088 | 2048 | ✔ sauberer Jagdbogen, Namensnennung nötig |
| 3 | `SM_Bow` | Essential Bow and Arrow (Demo) | 135 cm | Skelett | – | ? Demo-Bogen des Animationspakets, einfach |
| 4 | `SK_Bow` | Archer Animset Pro | 143 cm | Skelett | – | ? Demo-Bogen, einfach |
| 5 | `SK_Bow_1` | Third Person Archery | 109 cm | Skelett | – | ? Demo-Bogen mit Zieh-Animation (Bow_1_Start/End) |
| 6 | `S_Arrow_Bow` | Brushify Fantasy | 142 cm | 904 (Nanite 29.096) | 4096 | ✔ passt zum Brushify-Stil des Tals |
| 7 | `Bow` | ALS V4 (Epic) | 159 cm | Skelett | – | ? ALS-Prop, älter |
| 8 | `SK_Bow_idle` | Quadruped Creatures (Zentaur) | 176 cm | Skelett | – | ✘ Zentauren-Bogen, Skelett am Tier |
| 9–11 | `Object_4/6/8` | cool_bow (Sketchfab, CC-BY) | 238–428 cm | 459–6.814 | 1024 | ? drei Einzelteile, kommt zu groß an (Maßstab prüfen) |
| 12 | `Bow_stick` | primal_hunter (Sketchfab, CC-BY) | 151 cm | 612 (Nanite 5.246) | 4096 | ? Steinzeit-Bogen |
| 13 | `arco_1_-fbx` | bow_and_arrows (Sketchfab, CC-BY) | 64 cm | 1.932 | 1024 | ? kommt mit 64 cm zu klein an |
| 14–18 | `Object001`, `Cylinder003`, `Line017/018/021` | bow_arrow (Sketchfab, **Lizenz ?**) | 9–101 cm | 24–530 | 2048 | ? fünf Einzelteile, Autor erst klären |
| 19–21 | `SM_Free_GreatBow_Type1–3` | GanzSe Free Weapons (Fab) | 219–262 cm | 1.787–3.616 | 128 | ✘ Low Poly, Fantasy |
| 22 | `SM_WoodenBow` | UMSP V6 | 104 cm | 324 | 1024 | ✘ Palettentextur, einfach |
| 23 | `SK_WoodenBow` | UMSP V6 | 159 cm | Skelett | – | ✘ wie 22, mit Sehnen-Skelett |

Zum Vergleich in Ash heute: ESRPG `SM_Bow_001` / `SK_Bow` (Jagd-, Holz-, Lang-, legendärer Bogen sind Umfärbungen davon),
Armbrüste `SM_Crossbow_001/002` – nicht auf der Karte, die Dateien liegen nur in Ash.

### Pfeile

| Nr | Modell | Paket | Länge | Dreiecke | Textur | Kurzurteil |
|---|---|---|---|---|---|---|
| 24 | `SM_Arrow` | Essential Bow and Arrow (Demo) | 102 cm | 36 | – | ✘ Platzhalter |
| 25 | `SM_Arrow` | Archer Animset Pro | 83 cm | 100 | 1024 | ? einfach |
| 26 | `SM_Arrow` | Third Person Archery | 93 cm | 418 | – | ? einfach, drei Materialien |
| 27 | `SM_Arrow` | MGE (Quixel) | 96 cm | 572 | 4096 | ✔✔ Megascans-Pfeil, passt zu den MGE-Werkzeugen |
| 28 | `SM_ArrowBundle` | MGE Blockout (Quixel) | 109 cm | 944 | 4096 | ✔ Pfeilbündel (Köcher-Füllung, Gegenstand) |
| 29 | `S_Arrow_Arrow` | Brushify Fantasy | 102 cm | 684 (Nanite 9.554) | 4096 | ✔ passt zum Brushify-Bogen 6 |
| 30–31 | `S_ArrowBroken_01/02` | Brushify Fantasy | 47–55 cm | 475–746 | 4096 | ✔ zerbrochene Pfeile (für `BP_AshArrowBroken`) |
| 32 | `Arrow_LOD0` | primal_hunter (Sketchfab, CC-BY) | 115 cm | 1.057 | 4096 | ? Steinzeit-Pfeil |
| 33 | `SK_Arrow_Action` | Quadruped Creatures (Zentaur) | 98 cm | Skelett | – | ✘ |
| 34–36 | `SM_Free_Arrow_Type1–3` | GanzSe Free Weapons (Fab) | 129–202 cm | 536 | 128 | ✘ Low Poly, überlang |
| 37 | `SM_Arrow` | UMSP V6 | 72 cm | 120 | 1024 | ✘ einfach |
| 38 | `SM_ArrowsItem` | UMSP V6 | 52 cm | 380 | 1024 | ? Pfeilbündel als Gegenstand |

### Halter (Köcher und Gestelle)

| Nr | Modell | Paket | Höhe | Dreiecke | Textur | Kurzurteil |
|---|---|---|---|---|---|---|
| 39 | `SM_xiwkfdk_tier_1` | Quixel Quiver Leather Full 01 (Fab) | 87 cm | 5.050 (Nanite 29.228) | 4096 | ✔✔ Lederköcher mit Pfeilen |
| 40 | `SM_xjsjdis_tier_1` | Quixel Quiver Leather 01 (Fab) | 42 cm | 2.466 (Nanite 18.468) | 4096 | ✔✔ **heute der Köcher in Ash** (leer) |
| 41 | `SM_xiwkedg_tier_1` | Quixel Quiver Leather 02 (Fab) | 42 cm | 1.474 (Nanite 14.016) | 4096 | ✔✔ leerer Lederköcher, zweite Form |
| 42 | `SM_Quiver` | Archer Animset Pro | 50 cm | 920 | 1024 | ? einfach |
| 43 | `SM_Quiver` | Third Person Archery | 73 cm | 75 | – | ✘ Platzhalter |
| 44–45 | `S_Arrow_Quiver_01/02` | Brushify Fantasy | 70–86 cm | 2.800 (Nanite 33.000–41.000) | 4096 | ✔ Köcher mit Pfeilen, Brushify-Stil |
| 46 | `SM_Medieval_Weapons_Rack_01` | Dungeon / Ultimate Ship (PackDev) | 164 cm | 1.076 | 4096 | ✔ Waffenständer (Schwerter), Bogen daran prüfen |
| 47–48 | `SM_Weapon_rack_1`, `SM_Weapon_Rack2` | Free Fantasy Weapon Sample Pack | 123–150 cm | 320–330 | 4096 | ✔ Waffengestelle, leicht stilisiert |
| 49 | `SM_Weapon_WallMount` | Free Fantasy Weapon Sample Pack | 73 cm | 208 | 2048 | ✔ Wandhalter (zwei Haken) – Bogen-Wandhalter-Kandidat |
| 50 | `SM_Holder` | Free Fantasy Weapon Sample Pack | 121 cm | 456 | 4096 | ? Ständer |
| 51–52 | `SM_Forge_Weapon_Rack_1/2` | Infinity Blade Fire Lands (Epic) | 129–176 cm | 576–728 | 2048 | ? 2014-Look |
| 53–58 | `SM_ArrowHolster_01–06` | UMSP V6 | 48–61 cm | 176–776 | 1024 | ? sechs Pfeilköcher (Stufen voll bis leer), Palettentextur |

**Ergebnis Halter:** Ein eigener **Bogen-Halter für den Rücken** existiert in keinem Paket. Alle Pakete tragen den Bogen am Rücken-Sockel
ohne Modell (so auch Ash: `AshHalter_Ruecken_Bow_*`). Als Wandhalter/Gestell im Haus taugen 46–49.

## 3. Gefunden, aber nicht auf der Karte

| Ort | Inhalt | Warum nicht |
|---|---|---|
| `F:\UnrealAssets\Mesh\Weapons\LongBow Pack 5.0` (1,3 GB) | 5 Skelett-Langbögen `SK_Longbow1–5` mit Zieh-Animationen, 5 Köcher `SM_Quiver1–5` | ❌ nicht in der Fab-Bibliothek (Regel: Platten-Pakete nur auf S7evens Wunsch) |
| `F:\…\Hyper Combat Framework v2` | `BasicBow`, `Bow_Legend`, Pfeile, Köcher, Armbrust | ❌ v2-Kopie; Hyper v4 ist über Cosmos lizenziert, aber nicht auf der Platte |
| `G:\UE_Share\AS_Studios_Survival`, `Alive_Survive` (alte eigene Projekte) | `SM_Weapon_SimpleBow`, `SK_SimpleBow`, `SM_Crossbow`, `SM_Arrow_01a–c`, `SM_ArrowSac_01a`, `SM_Wooden_Quiver`, `SM_Quiver` | ❓ Herkunft der Modelle unbekannt |
| Fab-Bibliothek, nicht auf der Platte | Paragon: Sparrow (Bogen am Charakter), Free Arrow Trail (nur Effekt) | zum Holen über den Launcher, falls gewünscht |
| Lager, bewusst weggelassen | OldWest `SM_Holster_01a–c` (Pistolenholster), StarterContent `SM_Arrows` (Richtungspfeile), Bow MocapAnimPack `Bow_Mannequin_A` (Figur mit Bogen) | passen nicht |

## 4. Empfehlung (kurz)

- **Bogen:** Nur Nr. 1 (Quixel-Scan) hat Slice-Qualität, ist aber starr. Für einen biegsamen Bogen aus dem Scan müsste die Sehne als eigenes
  Teil mit Skelett gebaut werden (wie heute `ABP_AshBogenBiegen`). Nr. 2 und 6 sind brauchbare zweite Wahl. Für vier Bogenstufen fehlen
  weiterhin Modelle → Kauf (siehe `docs/reference/mesh-quellen.md`, Zeile „Schild, Köcher, Bogen“) oder Umfärbungen von 1.
- **Pfeil:** Nr. 27 (MGE) als Standardpfeil, 30–31 (Brushify) für zerbrochene Pfeile, 28 als Bündel-Gegenstand.
- **Halter:** Köcher bleibt Quixel (40, mit Pfeilen 39); Wandhalter 49, Gestell 46/47.

## 5. Offen

- S7even sichtet die Karte und nennt Nummern.
- Autor/Lizenz von Sketchfab `bow_arrow` (14–18) klären.
- Soll das LongBow Pack von F: (❌ Lizenz) trotzdem zum Ansehen auf die Karte? Dann neue Reihe hinten, Nummern bleiben.
