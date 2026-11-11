# Tier-Pakete – was S7even besitzt

Stand 30.10.2026, Ordner `Downloads/Neuer Ordner/Animals` ergänzt. Quellen: Fab-Bibliothek (Abzug `fab-library/fab_library.json` vom 06.10., spätere Käufe fehlen), Lager `G:/AshLager`, Ash, `Downloads`, Platten E:, F:, G:.
Lizenz: ✅ = in der Fab-Bibliothek, ❓ = kein Kaufnachweis, ❌ = nicht in der Bibliothek, nur als Platzhalter. Einzelheiten in `lager-lizenzen.md`.

**Sichtung:** Karte `/Game/Sichtung/L_Sichtung_18_Tiere` im Lager (Bau `Tools/archiv-altes-ash/sichtung_tiere.py`, Nummern T1–T133, nur Idle, Index `Saved/sichtung_tiere.json`), Seite `archiv/vor-umps/tests/seiten/tier-sichtung.html` (`Tools/archiv-altes-ash/sichtung_tiere_seite.py`).

## Kurz gesagt
- **Echte Wildtiere für Ash:** Animal Variety Pack (Wolf, Hirsch, Fuchs, Schwein, Krähe) und Farm Animals Pack (Kuh, Schaf, Ziege, Schwein, Huhn) sind die brauchbarsten. Der beste Wolf zum Kämpfen ist ROG Creatures (38 Animationen, aber ❓).
- **Bär, Wildschwein, Hase:** Forest Animals Pack (❓, UE 5.4). Bär mit mehr Animationen, aber ohne Wildschwein: AnimX Forest Animals (❓, UE 5.4).
- **Kreaturen/Gegner:** Quadruped Fantasy Creatures, Werwolf, Baum-Ents, Boss-Drachen (alle ✅).
- **Pferd:** Horse Starter Kit ✅, liegt noch nicht auf der Platte.

## 1. Schon in Ash (`Ash/Content/Vendor`)
| Ordner | Paket | Tiere | Lizenz |
|---|---|---|---|
| `AnimalVarietyPack/Wolf` | Animal Variety Pack (Protofactor) | nur Wolf, 29 Animationen | ✅ |
| `QuadrapedCreatures/Barghest` | Quadruped Fantasy Creatures (Protofactor) | nur Barghest | ✅ |

## 2. Im Lager (`G:/AshLager/AshLager/Content/Vendor`)
| Ordner | Paket | Format | Tiere | Animationen | Größe | Lizenz |
|---|---|---|---|---|---|---|
| `AnimalVarietyPack` | Animal Variety Pack (Protofactor) | UE 5.4/5.5, eigene Skelette | Wolf, Hirsch, Hirschkuh, Fuchs, Schwein, Krähe (1,2–5,7 k Ecken) | 17–26 je Tier | 469 MB | ✅ |
| `QuadrapedCreatures` | Quadruped Fantasy Creatures (Protofactor) | UE 5.4/5.5, eigene Skelette | Barghest, Zentaur, Greif, Bergdrache (9,5–28,8 k Ecken) | 19–38 je Tier | 565 MB | ✅ |
| `ROG_Creatures` | ROG Creatures Wolf (Atlant Games) | UE 4.27 | Wolf in drei Fellarten (grau, weiß, ohne Fell) | 38, Angriffe mit Wurzelbewegung, Treffer aus 4 Richtungen | 194 MB | ❓ |
| `Critters/VOL2_Birds` | Critters Vol. 2 – Crows & Seagulls | UE 5.3, starre Modelle mit Vertex-Animation | Krähen, Möwen | im Material, sehr billig | 166 MB | ❓ |
| `Animal_pack_ultra` | Animal Pack Ultra (Hersteller unbekannt) | UE 4.18, eigene Skelette | 32: Bär, Wildschwein, Wolf, Hirsch, Hirschkuh, Rind, Ziege, Steinbock, Huhn, Schwanengans, Wildkaninchen, Ratte, Eisenzeit-Schwein, Frosch, Feuersalamander, Viper, Skorpion, Krabbe, Schnecke, Ameise, Schmetterling, Steinadler, Krokodil, Krake, Hai, Lachs (2), Hecht, Barsch, Rotauge, Makrele, Zackenbarsch | 3–7 je Tier (Laufen, Rennen, Fressen, Tod, teils Angriff) | 365 MB | ❌ |
| `FishingSystem` | Fishing System 5.2 (Hersteller unbekannt) | UE 5.2, Blueprint | 2 Fische (Teil des Angel-Systems) | – | – | ❓ |

## 3. Aus `Downloads/Neuer Ordner/Animals` (seit 30.10. auch im Lager unter `Vendor/`)
Alle ❓: nicht im Fab-Abzug vom 06.10. Animationszahlen sind Dateien im Animationsordner, also ungefähr. Noch nicht im Editor angesehen.
| Datei | Format | Tiere | Animationen | Größe | Besonderes |
|---|---|---|---|---|---|
| `FOREST ANIMALS PACK 5.4.zip` | UE 5.4, eigene Skelette | Bär, Wildschwein, Hirsch, Hirschkuh, Fuchs, Wolf, Hase | Hirsche 46, Bär 35, Wolf 29, Fuchs 28, Wildschwein 24, Hase 12 | 505 MB | Modelle ohne fertige Blueprints |
| `AnimX Forest Animals 5.4.zip` | UE 5.4, ganzes Projekt | Bär (schwarz, braun, Grizzly, Panda, Eisbär), Hirsch, Fuchs, Fennek, Wolf; alle auch ohne Fell | Wolf 99, Fuchs 95, Bär 79, Hirsch 66 | 3,4 GB | mit Animations-Blueprints und Figur-Blueprints |
| `Animalia - Gray Wolf (young) 4.27.zip` | UE 4.27 | junger Grauwolf | 128 | 97 MB | enthält Ordner `_Shaders/GFur`, Fell erst prüfen |
| `FARM ANIMALS PACK 4.27.zip` | UE 4.27, eigene Skelette | Ziege, Kuh, Schwein, Schaf, Huhn | Ziege 42, Kuh 27, Schwein 26, Schaf 24, Huhn 11 | 1,1 GB | |
| `Small Animal Behavior Set 5.3.zip` | UE 5.3 | Huhn, Hase, Ayu, Koi, Forelle | wenige je Tier | 732 MB | mit Tier-KI, Spawner und Tiergeräuschen |
| `Animal Behavior Kit Pro v1.3 5.3.zip` | laut Name UE 5.3, Projektdatei sagt 5.5 | Hund, Riesenspinne, dazu Ordner `EpicContent` (nicht einzeln geprüft) | Hund rund 20 | 981 MB | KI-System mit Zähmung. ⚠ enthält einen Link auf „UnrealAll“, eine Seite für Gratis-Downloads: Kauf vor Release klären |

ROG Creatures Wolf und Critters liegen dort ebenfalls als ZIP, sind aber schon im Lager (Abschnitt 2).

## 4. Alte Kopien auf F:
| Ort | Inhalt | Format | Lizenz |
|---|---|---|---|
| `F:/UnrealAssets/Templates/The_Island 5.0/Content/AfricanAnimalsPack` | African Animals Pack (Protofactor): Krokodil, Elefant, Nilpferd, Löwe, Löwin, Nashorn, Zebra; 8–21 Animationen je Tier; 616 MB | UE 5.0 | ✅ |
| `F:/UnrealAssets/Templates/The_Island 5.0/Content/AnimalVarietyPack` | Animal Variety Pack ohne Wolf | UE 5.0 | ✅ |
| `F:/UnrealAssets/Mesh/Animal Pack Ultra` | Quelle der Lager-Kopie | UE 4.18 | ❌ |
| `F:/UnrealAssets/Ripper Dog.rar` | unbekannt, 21 MB, von 2021, nicht geöffnet | ? | ❌ |

## 5. Nur in der Fab-Bibliothek (auf keiner Platte gefunden)
| Titel (Hersteller) | Format | Inhalt | Animationen |
|---|---|---|---|
| Horse Starter Kit (Living Systems) | UE 5.7/5.8 | Pferd mit Sattel und Zügeln, Reiter auf Epic-Skelett, Bewegungs-Blueprints | 69 (Pferd + Reiter) |
| „Werewolf“ – Mythical Creature (Andrew Ermakov) | UE 5.7/5.8, FBX, Maya | Werwolf auf Epic-Skelett, 4K | 6 |
| Pack of tree ents (SAN 3D Art) | UE 5.6/5.7, FBX | 5 Baum-Ents auf Epic-Skelett | 47 |
| Dragon for Boss Monster: PBR (Dungeon Mason) | UE 5.7/5.8 | 4 Drachen, vierfache Menschengröße | 16–18 je Drache |
| Animal – Cat, Free Bundle (CocainClub) | UE 5.6/5.7 | Katze, 30 k Ecken, 12 Fellvarianten | 10 |
| German Shepherd 3D Dog (RetroStyle Games) | UE 5.7, FBX | Schäferhund, einfach (1,5 k Ecken) | 7 |
| Low Poly Cow – Holstein (RetroStyle Games) | UE 5.7, FBX | Kuh, einfach (2,5 k Ecken) | 5 |
| Animals FREE – Low Poly (ithappy) | UE 5.7/5.8, FBX, Blender, GLB, OBJ | 7 Tiere im Spielzeugstil | – |
| Sci-Fi Dog (Shumniy) | UE 5.7/5.8 | Roboterhund, passt nicht zum Stil | 26 |
| Advanced Flock System (BitProtectStudio) | UE 5.7/5.8, C++ | Fischschwärme, 3 Fische | – |
| AFRICAN ANIMALS PACK (Protofactor) | UE 5.4/5.5 | siehe Abschnitt 4 | |

Dazu passend: Animal Foot Print Decal Pack (Tierspuren, 20 Materialien, CC-BY), Deadly Creatures Sound Effects Pack 1 (143 Knurr- und Brüllgeräusche).

## Lücken
- Fische als lebende Tiere: Small Animal Behavior Set (❓), Animal Pack Ultra (❌), Advanced Flock System (✅).
- Kein Tier-Paket hier ist sicher ✅ für Bär, Wildschwein oder Hase. Der Kaufvorschlag aus `mesh-quellen.md` (Forest Animals Pack) bleibt für den Release offen.

## Auswahl (S7even 30.10., Stand der Besprechung)
Vorgabe: so wenige Pakete wie möglich. Bericht: `analysis/2026-10-30-tierpakete-pruefung.md`.
- **Jungtiere:** verkleinertes Modell, keine eigenen Proportionen.
- **Alphawolf:** ROG Creatures Wolf als Mini-Boss oder Quest-Gegner, nicht als normaler Wolf.
- **Ziegenbock:** T87 (`Ibex_Rig`, Animal Pack Ultra).
- **Vögel:** gern mehr Arten, möglichst aus vorhandenen Modellen mit anderer Farbe und Größe.
- **Fische:** vier Arten.
- **Gegner:** nicht alle gleich aussehend, über Farbton und Größe je Tier.
- **Vorschlag, nicht entschieden:** Forest Animals (Wild), Farm Animals (Nutztiere), Animal Pack Ultra (Bock, Fische, Vögel), ROG (Alphawolf), dazu aus dem schon genutzten Animal Variety nur die Krähe.

## Urteile S7even (Abnahme-Seiten, ausgelesen 30.10.)
- **Wild:** Wolf T24 (AnimX mit Fell, nur als besonderer Einzelwolf). **Wölfe entschieden:** Rudel = Forest T7 mit 3 Fellen, Einzelwolf = AnimX T24, Alpha = ROG T34, Alphawolf T34 (ROG weiß), Bär T1, Wildschwein T2 und T90 (unterschiedliche Lebensräume), Hirsch T4, Hirschkuh T3, Hase T6, Fuchs T5, Hund später.
- **Kleintiere:** Ratte T106, Viper T89, Skorpion T88, Frosch T95, Krabbe T96, Krake T103.
- **Nutztiere:** Huhn T42, Schwein T45, Eber T101 (das dunkle), Kuh T43, Stier T80 nur in anderer Farbe, Schaf T46, Ziege T44, Bock T87.
- **Vögel:** Huhn T42, Krähe T36, Gans T111, Adler T98. Critters als Kulisse: Modelle erst prüfen, darunter tote Vögel am Boden.
- **Fische:** Barsch T104, Lachs/Forelle T109, Hecht T105, vierter T99, Hai T100. T107 stand in der alten Fassung auf passt, offen.
- **Unter Vorbehalt:** Barghest T68, Ripper Dog T78, Krokodile T47 und T82.
