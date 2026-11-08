# Lizenz-Lücken in Ash (Bestandsaufnahme vor einer Veröffentlichung)

Stand: 15.10.2026 · nur gelesen, nichts geändert, kein Editor, kein Internet · **keine Rechtsberatung**, nur eine Liste, was belegt ist und was noch fehlt.

Regel von S7even (13.10.): jetzt alles benutzen, Lizenzen gesammelt vor dem Release klären. Diese Datei ist die Sammelliste dafür.

**Quellen:** `docs/reference/lager-lizenzen.md` (Lizenzliste, im Folgenden „Liste“), `docs/reference/vendor-migrationen.md`, `docs/reference/asset-inventory.md` §9 („Fab-Pakete im Projekt“), Fab-Export `docs/fab-library/fab_library_2026-10-06.csv`, Ordner `Ash/Content/` und `Ash/Content/Vendor/`.
**Nutzungsprüfung (grob):** `.uasset` lassen sich nicht durchsuchen. Geprüft wurde, ob `Tools/` (Tabellen wie `ash_meshes.csv`, `DT_Items.csv`, Bau-Skripte) oder `docs/anleitungen/editor-einstellungen.md` den Pfad `/Game/Vendor/<Ordner>/` benutzen, plus die abgeleiteten Animationsordner unter `Ash/Content/Ash/Characters/Animations/`. „nur Sichtung“ = nur auf Prüf-/Sichtungskarten oder in Kandidatenlisten.

**Zeichen:** ✅ / ❓ / ❌ = so steht es in der Liste. **fehlt** = Ordner liegt in Ash, hat aber keine Zeile in der Liste. Die Spalte „Fab-Export 06.10.“ zeigt, ob der Titel in S7evens Fab-Bibliothek steht (P = Personal, Pro = Professional, UEM = UE Marketplace License).

## Zahlen

| Status laut Liste | Anzahl Ordner |
|---|---|
| ✅ | 30 |
| ❓ | 4 |
| ❌ | 0 |
| fehlt in der Liste | 17 (davon 16 im Fab-Export gefunden, 1 = MetaHuman von Epic) |
| **Summe** | **51** (49 Ordner in `Vendor/` + `EasySurvivalRPG` + `MetaHumans`) |

Nicht gezählt (eigene Arbeit oder Engine): `Ash/` (eigene Inhalte), `Splash/`, `Collections/`, `Developers/`, `__ExternalActors__`, `__ExternalObjects__`.

## 1. Tabelle aller fremden Pakete in Ash

| Ordner in Ash | Paket / Herkunft | Liste | Fab-Export 06.10. | Was als Nachweis fehlt | Im Spiel benutzt? |
|---|---|---|---|---|---|
| `Vendor/AnimalVarietyPack` | Animal Variety Pack / Protofactor (Fab) | ✅ | ja (P, Pro, UEM) | – (Fab-Kaufbeleg sichern) | ja – Wolf (`add_wolf.mjs`, `create_wolf.py`) |
| `Vendor/ArtisanToolsPack` | Artisan Tools Pack / SvitchMark (Fab, 06.10.) | ✅ Pro | ja | – | ja – Werkzeuge, Erze, Barren (`ash_meshes.csv`) |
| `Vendor/BasicPickaxe` | Basic Pickaxe (Fab) | **fehlt** | ja (P) | Zeile in der Liste | nur Sichtung (`kandidaten_spec.json`) |
| `Vendor/BloodDecals` | Blood Decals – 3 Free Realistic PBR Decals (Fab, 01.10.) | **fehlt** | ja (P) | Zeile in der Liste | ja – Blutlache/Treffer (`blutlache_setup.py`, `M_AshBlutlache` ist eine Kopie daraus) |
| `Vendor/Bow_MocapAnimPack` | Bow MocapAnimPack, Platte F:, laut S7even über Patreon | ✅ (nur mündlich) | nein (nicht Fab) | **Patreon-Beleg, Name des Erstellers, Patreon-Bedingungen** | ja – 83 Bogen-Animationen `Characters/Animations/Bewegung/MH/Bogen` |
| `Vendor/Brushify` | Brushify – Fantasy Pack / Joe Garth (Fab, 03.10.) | ✅ | ja (P) | – (Liste sagt „beim nächsten Export bestätigen“: Export 06.10. bestätigt es) | ja – Landschaft, Tal, Bäume, Felsen |
| `Vendor/CGTrader/medieval_clothes` | „Medieval Clothes free 3D model“ (CGTrader) | ❓ | nein | **Download-Seite / Lizenzart (Royalty Free, nicht „Editorial“)** | nur Sichtung |
| `Vendor/CloseCombatAnimSet` | Close Combat Animset (Fab) | **fehlt** | ja (P, Pro, UEM) | Zeile in der Liste | ja – 9 Treffer-Reaktionen, umgerechnet auf MetaHuman |
| `Vendor/CraftResourcesIcons` | Craft Resources Icons (Fab) | **fehlt** | ja (UEM) | Zeile in der Liste | unklar – kein Pfad in `Tools/` gefunden |
| `Vendor/DarkFantasyPack_01` | sehr wahrscheinlich Dark Fantasy Equipment Pack / fantasycreations | ❓ („✅ P, wenn bestätigt“) | ja – Titel vorhanden (P, erworben 01.10.) | **Bestätigung, dass der Ordner dieses Produkt ist** | nein (kein Pfad gefunden) |
| `Vendor/Dungeon` | Dungeon Environment / PackDev (Fab) | ✅ P | ja | – | ja – Gegenstands-Meshes, Asset-Zoo |
| `Vendor/DynamicVolumetricSky` | Dynamic Volumetric Sky / Natural Level (Fab) | ✅ | ja | – | ja – Himmel/Wetter im Tal |
| `Vendor/EuropeanBeech` | European Beech / Quixel (Fab) | ✅ | ja | – | ja – Bäume (`add_brushify_trees.py`) |
| `Vendor/FantasyBundle` | Fantasy Bundle Environment Kit 3 in 1 / Denys Rutkovskyi (Fab) | ✅ | ja | – | ja – Bauteile, Werkbank-Zeilen |
| `Vendor/FantasyInterior01` | Fantasy Interior Environment (Fab) | **fehlt** | ja (P, Pro, UEM) | Zeile in der Liste | ja – Stoff/Materialraum, Asset-Zoo |
| `Vendor/Fantasy_Pack` | Fantasy Characters (Pack) / Bugrimov Maksim (Fab) | ✅ | ja | – | ja – Banditen-Figuren + Animationen |
| `Vendor/FightAnimations` | Fight Animations Pack (5.0), Platte `F:/UnrealAssets/Animations/…` | **❓ kein Kaufnachweis** | nein | **Kaufbeleg (Fab oder anderer Shop) – sonst ersetzen** | **ja – Faustkampf: 42 Animationen in `Characters/Animations/Kampf/Faust`** |
| `Vendor/FlexibleCombatSystem` | Flexible Combat System – Basic / Jon Beardsell (Fab; Animationen laut Hersteller aus Paragon) | **fehlt** | ja (P, Pro, UEM) | Zeile in der Liste | ja – Ausweich-Rolle |
| `Vendor/Food_Pack_01` | Food Pack 01 (Fab) | **fehlt** | ja (UEM) | Zeile in der Liste | unklar – kein Pfad in `Tools/` gefunden |
| `Vendor/GASP` | Game Animation Sample / Epic (Fab, 28.09.) | **fehlt** | ja (P) | Zeile in der Liste | ja – 175 Bewegungs-Animationen `Bewegung/GASP_MH`, ABP |
| `Vendor/Garden_Potting_Bench` | Garden Potting Bench / Raveldo (Fab, 06.10.) | ✅ P | ja | – | ja – Werkbank |
| `Vendor/HumanVocalizations` | Human Vocalizations / Gamemaster Audio (Fab) | ✅ | ja (P, Pro, UEM) | – | ja – Stimmen Spieler/Banditen (`stimmen_setup.py`) |
| `Vendor/LakeTown` | Laketown / Erhan Yilmaz (Fab) | ✅ Pro | ja | – | teils – nur in Rohstoff-Listen (`rohstoffe/spec_ash*.json`) |
| `Vendor/MAEOakForest` | MAE Oak Forest / Maelstrom Library (Fab) | ✅ | ja | – | ja – Eichen, Stämme |
| `Vendor/MSPresets` | Megascans-Materialvorlagen (gehören zu European Beech / Aquatic) | ✅ | – (Teil anderer Pakete) | – | ja – Materialbasis |
| `Vendor/MS_Aquatic` | Megascans: Aquatic / Quixel (Fab) | **fehlt** (nur in `vendor-migrationen.md` mit ✅) | ja (UEM) | Zeile in der Liste | ja – Schilf/Seerosen (`place_reeds.py`) |
| `Vendor/MedievalGameEnvironment` | Medieval Village Megascans Sample / Epic-Quixel (Fab) | **fehlt** | ja (P, Pro, UEM) | Zeile in der Liste | ja – viele Meshes im Tal |
| `Vendor/Medieval_Campfire` | Medieval Campfire / Zombified Asset Studios (Fab) | ✅ P | ja | – | ja – Lagerfeuer |
| `Vendor/Medieval_Environment` | Medieval Houses Modular Vol 2 / GameAssetFactory (Fab) | ✅ | ja | – | ja – Häuser, Bauteile |
| `Vendor/ModularLostRuinKit` | Modular Lost Ruins Kit (Fab) | **fehlt** | ja | Zeile in der Liste | ja – Ruine, Banditenlager (`build_bandit_camp.py`) |
| `Vendor/Modular_MedievalTown_WI` | Modular Medieval Town with Interior / Wily Pumpkin (Fab) | ✅ | ja | – | ja – Sack-Mesh, Asset-Zoo |
| `Vendor/PN_WildBerries` | Temperate Vegetation: Wild Berries (Fab) | **fehlt** | ja | Zeile in der Liste | ja – Beeren-Büsche (`realistic_resources.py`) |
| `Vendor/ParagonProps` | Paragon: Agora and Monolith / Epic (Fab) | ✅ P | ja (P) | – | teils – Ruinen-Teile, Rohstoff-Listen |
| `Vendor/QuadrapedCreatures` | Quadruped Fantasy Creatures / Protofactor (Fab) | ✅ | ja | – | nur Sichtung |
| `Vendor/Quixel_Bow_Wood_01` | Historic Medieval Weapon Bow Wood 01 / Quixel (Fab, 06.10.) | ✅ P | ja | – | ja – Bogen (`ash_meshes.csv`) |
| `Vendor/Quixel_Quiver_Leather_01` | Quiver Leather 01 / Quixel (Fab) | ✅ P | ja | – | nur Sichtung |
| `Vendor/Quixel_Quiver_Leather_02` | Quiver Leather 02 / Quixel (Fab) | ✅ P | ja | – | nur Sichtung |
| `Vendor/Quixel_Quiver_Leather_Full_01` | Quiver Leather Full 01 / Quixel (Fab) | ✅ P | ja | – | nur Sichtung |
| `Vendor/ROG_Modular_Armor` | ROG Modular Medieval Accessories and Robes / Atlant Games (Fab) | ✅ | ja | – | nur Sichtung |
| `Vendor/RealisticSwordSoundEffects` | Free Realistic Sword Sound Effects Pack (Fab, 28.09.) | **fehlt** | ja (P) | Zeile in der Liste | ja – Klirren beim Block, Schwung-Töne (`add_kampf.mjs`, `kampf_setup.py`) |
| `Vendor/Realistic_Starter_VFX_Pack_Vol2` | Realistic Starter VFX Pack Vol 2 (Fab) | **fehlt** | ja (P, Pro, UEM) | Zeile in der Liste | ja – Treffer-Effekte (`add_kampf.mjs`) |
| `Vendor/SimpleSurvivalAnimationPack` | Simple Survival Animation Pack / CG When Free (Fab, 12.10.) | ✅ (Nachtrag 12.10.) | nein – Kauf nach dem Export | **neuer Fab-Export als Beleg** | ja – rund 745 Animationen `Bewegung/MH` (`AS_BH/1H/2H_…`) |
| `Vendor/Sketchfab` (14 Modelle) | Sketchfab-Downloads 07.10., je eigener Autor | ✅ CC-BY 4.0 | nein (nicht Fab) | **Autor-Hinweis in den Credits**; bei `bow_and_arrows` und `old_bed` ist der Autor nicht sicher (je zwei Kandidaten) | ja – `bed_low` (Bett), `medieval_water_bag` (Wasserschlauch), `primal_hunter` (Langbogen + Texturen), `cool_bow` und `bow_arrow` (in `make_bows.py` zu Ash-Bögen verschmolzen); Rest nur Sichtung |
| `Vendor/UltimateFarming` | Ultimate Farming / CropCraft (Fab) | ✅ | ja | – | ja – Fasern, Materialraum |
| `Vendor/Wary_NPC_Guards_Male` | Wary NPC Guards (Male) – Voice Pack (Fab) | ❓ („Herkunft vermutlich Fab“) | **ja – im Export (P, erworben 28.09.)** | nur noch in der Liste auf ✅ setzen | nein – „liegt bereit“ |
| `Vendor/Watermills` | Watermills / Nature Environment / Leartes (Fab) | ✅ | ja | – | ja – Mühlrad im Tal (`populate_new_valley.py`) |
| `Vendor/Weapon_Pack` | Free Fantasy Weapon Sample Pack (Fab) | **fehlt** | ja (P, Pro, UEM) | Zeile in der Liste | ja – Schwert, Kampfaxt (`ash_meshes.csv`) |
| `Vendor/Windmills` | Countryside: Windmills & Barns / GeorgeShachnev (Fab) | ✅ | ja | – | teils – Bretter in Rohstoff-Listen |
| `Vendor/n00dFootsteps` | n00dFootsteps / n00dbeaver Studios (GitHub) | ✅ MIT | nein (nicht Fab) | **MIT-Lizenztext + Copyright-Zeile in den Credits / beim Spiel mitliefern** | ja – Metall-Schritte (`metall_untergrund.py`) |
| `EasySurvivalRPG` | Easy Survival RPG V5 (Fab) | **fehlt** | ja (P, Pro, UEM) | Zeile in der Liste | ja – Grundgerüst des Spiels (eingefroren, wird abgebaut) |
| `MetaHumans` (`Common`, `MH_Ash_M`) | MetaHuman Creator / Epic (Figur aus dem UMSP-Projekt `G:\Fresh`, Standard-Kleidung + Grooms) | **fehlt** | – (Epic-Werkzeug, kein Fab-Kauf) | Zeile in der Liste; MetaHuman-Lizenzbedingungen nachlesen | ja – Spielerfigur |

**Abgeleitete Inhalte:** Umgerechnete Animationen und verschmolzene Meshes unter `Ash/Content/Ash/…` gehören rechtlich weiter zum Quellpaket (z. B. `Kampf/Faust` → Fight Animations, `Bewegung/MH/Bogen` → Bow MocapAnimPack, `Retargeted` → Jess aus ESRPG, Ash-Bögen → Sketchfab). Stichprobe in `Ash/Content/Ash`: **keine** Dateien aus den ungeklärten Lager-Paketen (Kubold, Essential Sword & Shield, Modern RPG, Survival Game Kit, Hyper v2) gefunden.

**Nur „Personal“-Lizenz** (laut Fab-Export; Grenze 100 k $ Jahresumsatz, für die Release-Checkliste): BasicPickaxe, BloodDecals, Brushify, Dungeon, GASP, Garden Potting Bench, Medieval Campfire, Paragon, Quixel Bogen + Köcher, Realistic Sword Sound Effects, Wary NPC Guards, Dark Fantasy Equipment Pack.

## 2. Credits-Pflicht (Namensnennung im Abspann)

Vorschlag für den Wortlaut (vor dem Release mit der jeweiligen Download-Seite abgleichen). Fab-Standardlizenz verlangt keine Nennung.

**CC-BY 4.0 – Sketchfab** (Muster: *„Titel“ von Autor, Quelle, lizenziert unter CC BY 4.0 – https://creativecommons.org/licenses/by/4.0/ – verändert*). Benutzt im Spiel:
- „Bed Low“ von filthycent (Sketchfab), CC BY 4.0, verändert (Maßstab).
- „Medieval water Bag“ von Sizu (Sketchfab), CC BY 4.0, verändert (Maßstab).
- „Primal hunter“ von minghau (Sketchfab), CC BY 4.0, verändert (Langbogen zusammengesetzt, Texturen wiederverwendet).
- „Cool Bow“ von Incg5764 (Sketchfab), CC BY 4.0, verändert (zu einem Modell zusammengeführt).
- „Bow& Arrow“ von Froggreen (Sketchfab), CC BY 4.0, verändert (zu einem Modell zusammengeführt).

Liegen in Ash, nur Sichtung – Nennung nur, wenn sie ins Spiel kommen:
- „BlackSmith Free“ und „Medieval clothing Free“ von Red_Ilya · „Flask“ von Normal Map Enjoyer · „Gambeson“ von Leon.Steiner · „4 Piece Leather Armor – MetaHuman“ von DevonLux · „Palisade“ von adam127 · „Dark Necromancer – Corrupted Staff & Skulls“ von s8819296 (KI-erzeugt → bei Steam als KI-Inhalt angeben) – alle CC BY 4.0.
- „Bow and arrows“ (alixor22 **oder** Severi) und „Old Bed“ (donnichols **oder** asin10009): Autor erst klären.

**MIT – n00dFootsteps:**
- „n00dFootsteps – Copyright (c) 2022 n00dbeaver Studios – MIT-Lizenz“. Die MIT-Lizenz verlangt, dass Copyright-Zeile und Lizenztext mitgeliefert werden (z. B. als Datei `ThirdPartyNotices.txt` neben dem Spiel).

**Unklar, ob Nennung nötig:**
- Bow MocapAnimPack (Patreon): Bedingungen des Erstellers unbekannt – mit dem Beleg klären.
- Unreal Engine selbst: die UE-EULA enthält eine Vorgabe für einen Hinweis im Spiel/Abspann – Wortlaut dort nachlesen.

Nur im Lager (nicht in Ash), zur Erinnerung: Burlap Sacks (CC-BY), Survival Kit – Bow (CC-BY), CMU-Mocap (Quelle „mocap.cs.cmu.edu“ erbeten), Quaternius UAL (CC0, keine Nennung).

## 3. Was S7even klären muss (nach Wichtigkeit)

**❌ in Ash:** keiner. (Die ❌-Altkopien liegen nur im Lager, z. B. `Animal_pack_ultra` seit 15.10. – nicht nach Ash übernehmen ohne Nachweis.)

**Benutzte ❓ / Nachweis fehlt:**
1. **Fight Animations Pack** – ❓, aber der ganze Faustkampf (42 Animationen) baut darauf. Kaufbeleg finden (Fab, Marketplace, anderer Shop) oder vor dem Release ersetzen.
2. **Bow MocapAnimPack** – nur mündlich ✅ (Patreon). Beleg sichern: Name des Erstellers, Patreon-Seite, Bedingungen (kommerziell? Nennung?). Trägt 83 Bogen-Animationen.
3. **Simple Survival Animation Pack** – gekauft 12.10., steht aber in keinem Fab-Export. Neuen Fab-Export ziehen (trägt rund 745 Animationen).
4. **Sketchfab-Autoren** – für die 5 eingebauten Modelle Download-Seiten sichern (Bildschirmfoto/Link); bei `bow_and_arrows` und `old_bed` Autor klären, falls sie ins Spiel kommen.
5. **17 Pakete ohne Zeile in der Liste** – 16 davon stehen im Fab-Export 06.10., es ist nur Schreibarbeit: BasicPickaxe, BloodDecals, CloseCombatAnimSet, CraftResourcesIcons, EasySurvivalRPG, FantasyInterior01, FlexibleCombatSystem, Food_Pack_01, GASP, MS_Aquatic, MedievalGameEnvironment, ModularLostRuinKit, PN_WildBerries, RealisticSwordSoundEffects, Realistic_Starter_VFX_Pack_Vol2, Weapon_Pack. Dazu MetaHumans (Epic-Bedingungen nachlesen).

**Unbenutzte ❓ (schnell erledigt):**
6. **Wary NPC Guards** – steht im Fab-Export (28.09.) → in der Liste auf ✅ setzen.
7. **DarkFantasyPack_01** – Titel „Dark Fantasy Equipment Pack“ steht im Export → nur bestätigen, dass der Ordner das ist.
8. **CGTrader `medieval_clothes`** – Download-Seite/Lizenzart prüfen oder aus Ash entfernen, wenn es nicht gebraucht wird.

**Allgemein vor dem Release:**
9. Alle Fab-Kaufbelege als frischen Export ablegen (`docs/fab-library/`), weil der letzte Export vom 06.10. ist.
10. „Personal“-Pakete (Liste oben) beachten, falls der Umsatz die Grenze erreicht.
11. KI-erzeugte Inhalte (Nekromanten-Stab) bei Steam angeben, falls benutzt.
