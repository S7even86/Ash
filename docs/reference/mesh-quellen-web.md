# Mesh-Quellen im Web (Fab / Quixel / andere Stores) – Stand 2026-09-29

Ziel: Lücken im vorhandenen Asset-Bestand für das Dark-Medieval-Fantasy-Survival-RPG (UE 5.8) schließen.
Kriterien: realistisch bis leicht stilisiert, dunkel; Nanite-fähig oder saubere LODs; günstig (Gesamtbudget < 500 €, kostenlos zuerst).
Bereits vorhandene Packs (Quixel Medieval Game Environment, Lost Ruins, Medieval Town, Houses Vol 2, Dungeon, Skeleton Knight, Quadruped Fantasy Creatures, Animal Variety Pack, Infinity Blade, ROG Robes, Project Nature, Megascans Trees, Stone Pine, MAE Oak, Procedural Biomes, Soul: Cave, Fantasy Characters Pack) werden hier NICHT erneut empfohlen.

Recherche-Methode: nur Websuche + Fetch von Drittseiten. fab.com und unrealengine.com/marketplace liefern 403 – **Preise und UE-Versionen stammen fast ausschließlich aus Such-Snippets oder Drittseiten** und müssen vor dem Kauf auf Fab geprüft werden. Preise in USD (Fab rechnet in EUR ungefähr 1:1 um, plus MwSt.).

Konfidenz-Legende: **[V]** = über Seite/Artikel verifiziert · **[S]** = nur Such-Snippet · **[?]** = Preis/Detail nicht ermittelbar.

---

## 0. Lage bei Quixel Megascans auf Fab (2025/2026)

- **Bis 31.12.2024** war die komplette Megascans-Bibliothek (~18.000 Assets) auf Fab kostenlos beanspruchbar; wer sie damals in die Bibliothek genommen hat, behält sie dauerhaft. Diese „Legacy"-Bibliothek erhält keine Updates mehr; der alte Quixel-Bridge-Zugang erlaubt nur noch das Herunterladen bereits erworbener Assets, keine neuen Käufe. [V: gamefromscratch, quixel.com/license]
- **Seit 2025** ist Megascans ein Bezahlmodell: Einzelassets ab ca. 0,99 $, prozedurale Kits ab 4,99 $, Asset-Packs ab 24,99 $. [S: cgchannel / Fab-Snippets]
- **Dauerhaft kostenlos** bleiben ca. 50 „Megascans Free"-Assets (fab.com/megascans-free) plus alle **Quixel Megaplants** (Verkäufer „Quixel Megaplants"): Bäume/Setzlinge wie English Oak, Baltic Pine, Norway Spruce, Silver Birch, Elder, Black Alder, Common Hazel, European Aspen/Beech, Goat Willow, Hornbeam, Yoshino Cherry, Giant Bamboo u. a. Alle Nanite-Foliage-fähig, mit Presets für den Procedural Vegetation Editor (UE 5.7+, experimentell). Fab Standard License. [V: quixel.com/news April 2026, 80.lv]
- **Neue Megascans-Kollektionen 2026 (bezahlt)**: Medieval Farm (Scheuneninterieur, Karren, Fässer, Werkzeug), New Wood, European Rural Furniture, Nordic Rauk Coast (nordische Küstenfelsen – gut für Steinkreise/Monolithen), Urban Ruin, European Broadleaf Forest. Preis pro Kollektion nicht ermittelbar [?]; laut Roadmap folgt „Medieval Banquet". [V: quixel.com/news; S: productboard]
- **Megascans-Sample „Medieval Village Megascans Sample"** (Fab-Listing 2e11a225…): kostenloses, begehbares Dorf, für UE 5.3 auf Nanite umgestellt. Nutzt dieselbe Kollektion wie das bereits vorhandene „Medieval Game Environment" → nur als Referenz-Szene interessant, keine neuen Meshes. [S]
- **Lizenz**: Fab Standard License, zwei Preisstufen: *Personal* (< 100.000 $ Bruttoumsatz/12 Monate) und *Professional*. Verkäufer müssen beide anbieten, dürfen aber unterschiedliche Preise setzen. Für dieses Projekt gilt Personal. Einmal erworben = dauerhaft nutzbar. [V: Fab-Doku „Licenses and Pricing"]
- **Nanite-Status**: Neue 3D-Megascans und Megaplants sind Nanite-fertig; ältere Legacy-Assets haben klassische LODs (High/Medium/Low) und können in UE per „Enable Nanite" umgestellt werden.
- **Pflanzen/Kräuter bei Quixel**: Megaplants sind 2026 nur Bäume und Setzlinge; Sträucher/Gräser sind angekündigt („hundreds of vegetation assets … trees to shrubs to grasses"). Pilze/Beeren-Büsche existieren nur in der Legacy-Bibliothek (3D-Plant-Kategorie „mushroom", „fern", „bush") – wenn 2024 beansprucht, dort nachsehen. [V: quixel.com/news; S]

## 0b. Fab „Limited-Time Free" (Free for the month) – Mechanik

- Alle **zwei Wochen** stellt Epic 3 Assets von Partnern zeitlich befristet kostenlos; einmal in die Bibliothek genommen = dauerhaft (Standard License). Seite: fab.com/limited-time-free bzw. unrealengine.com/fabfreecontent. [V: zerotobeast, gamefromscratch]
- **Aktuelle Runde 22.09.–06.10.2026, 15:59 MESZ (9:59 ET)**: [V: zerotobeast]
  - **Paladin RPG Set** – Polyphoria – sonst 69,99 $ – parametrische MetaHuman-Rüstung (UE 5.6 + MetaHuman Creator Core Data), abgespeckte Version von „Modular Heavy Armour". **Sofort holen** (deckt Bedarf Nr. 3 teilweise).
  - Asian Canal Environment – Leartes – sonst 99,99 $ – nicht relevant.
  - Global Search Pro – Editor-Plugin (UE 5.3+), sonst 17,99 $ – praktisches Werkzeug, mitnehmen.
- Vergangene relevante Runden (jetzt kostenpflichtig, falls nicht rechtzeitig geholt): Medieval Village (Marco Maria Rossi, 496 Meshes, Nanite/Lumen, frei bis 30.12.2025), Ancient Temple Ruins (Rasmus Bagner, 80 Nanite-Assets, frei bis 13.01.2026), Flying Fantasy Town (stilisiert, Juli 2025). → Im eigenen Fab-Bestand prüfen, ob beansprucht.
- Zusätzlich: Epic-Samples (City Sample, Valley of the Ancient, Electric Dreams, Game Animation Sample 5.7 mit Mover-Plugin) sind dauerhaft frei; **2025/2026 gab es kein neues Epic-Sample mit Mittelalter-Meshes** – nur Quixel-Kollektionen (bezahlt) und die Limited-Time-Runden oben. [V: unrealengine.com Tech-Blog; S]

---

## 1. Mittelalterliche Waffen (Schild, Speer, Äxte, Bögen) + Animationen

| Empfehlung | Verkäufer | URL | Preis | UE | Nanite/LOD | Warum | Konf. |
|---|---|---|---|---|---|---|---|
| **Realistic Medieval Weapons and Shields Kit** | (Fab-Listing 345fe1f2…) | https://www.fab.com/listings/345fe1f2-b61c-4e31-b737-dca2c63e043f | [?] (Marketplace-Zeit ~15–25 $) | 4.26+ / 5.x | Low-Poly, LODs [S] | 3 Äxte, 1 Bogen, 1 Armbrust, 2 Dolche, 2 Hämmer, Streitkolben, **3 Schilde, 2 Speere**, 2 Schwerter – genau das fehlende Set, realistisch, FP/TP-tauglich | [S] |
| **Medieval Weapons Bundle** (34 Meshes) | (Fab 9169dd2d…) | https://www.fab.com/listings/9169dd2d-34e6-49dc-8214-7ccf9f235cb5 | [?] | 5.0+ | [?] | Historisch genaue Meshes: Great Axe, Kite Shield, Speer, Billhook, Halberd, Poleaxe, Scheiden; Demo-Map | [S] |
| Medieval Weapon Pack (AlperenErol) | AlperenErol | https://www.fab.com/listings/a6ebdc2b-3a45-4e35-9dc1-1b99c37e08ba | [?] | 5.x | [?] | 1 **Köcher**, 1 Bogen, **3 Schilde**, 2 Schwerter, Kriegsaxt – kompakt, realistisch | [S] |
| Roginich – Medieval Weapons & Shields Bundle | Roginich | https://www.fab.com/listings/afb92334-2027-4ecb-bcce-d4ec4c0dcf8b | [?] (Kategorien einzeln kaufbar) | [?] | [?] | 47 Assets in 6 Kategorien (Schwerter, Äxte, Kolben, Stangenwaffen, Fernkampf, Schilde); einzelne Kategorien billig nachkaufbar | [V: Forum, ohne Preis] |
| Premium-Option: 400,000+ Weapons – Modular Procedural Kit | (Fab 75b2c70e…) | https://www.fab.com/listings/75b2c70e-d8d3-4840-96a2-32ed39d86745 | [?] (vermutlich > 50 $) | 5.x | **Nanite + Fallback-LODs** | Modulare Schwerter/Äxte/Hämmer/Speere/Keulen – riesige Varianz für Loot-System | [S] |
| Nicht mehr kaufbar: Dark Fantasy Weapons (Naked Singularity, 30 $) | – | – | – | 4.26–5.3 | – | Nicht auf Fab migriert, nur alte Vault-Besitzer | [S] |

**Passende Schwert-&-Schild-Animationen** (Fab, UE5-Manny, retargetbar auf ESRPG-Charakter):
- **GameDevHero – Sword and Shield Animations V1/V2/V3** – 287 Anims (V1), Root Motion + In-Place, UE5-Mannequin. Auf itch.io ab 2,99 $/1,99 $/3,99 $ („or more"), Bundle ab 17,99 $; auf Fab Listing c50f1764… [V: Forum + itch] → **beste Budget-Wahl**.
- Essential Sword & Shield Animation Pack – ab 34,99 $ (Fab 21ab233f…), mit spielbarem Character-BP; es gibt auch „Essential Spear And Shield Animation Pack" (6278c094…) für Speer. [S]
- 260 Sword and Shield Mocap Animations – Fab 9c8bc427…, 14 Angriffe, 10 Blocks, 7 Combos; Preis [?]. [S]
- Premium: Kubold Sword & Shield Animset Pro – ab 64,99 $, 130+ Mocap-Anims, FBX enthalten (UE4-Skelett, Retarget nötig). [S]

## 2. Schilde (Rund/Kite) und Köcher

- **RPG Weapons & Shields** – Fab ad386b69… – Kite-, Rund-, Rechteck-Schilde, Buckler; „photorealistic medieval"; Preis [?]. [S]
- **Medieval Weapon Pack (AlperenErol)** – siehe oben: 3 Schilde + Köcher in einem Pack. [S]
- **Medieval Trival Arrow Quiver with Feathered Arrows** – Fab 3bc06c64… – Einzel-Köcher mit Pfeilen; Preis [?] (Einzelassets auf Fab meist 2–10 $). [S]
- Stylized Shield Pack – nur falls leicht stilisiert ok; Preis [?]. [S]
- Free Fantasy Weapon Sample Pack (bereits vorhanden) enthält evtl. Schild – vorher prüfen.
- Alternative: Megascans-Legacy-Bibliothek hat keine Schilde; Quixel-Suche nach „shield" liefert nur Farne. [S]

## 3. Banditen-/NPC-Kleidung & Rüstung für MetaHuman

Fab hat eine eigene MetaHuman-Kategorie; „parametrisch" = passt sich in MetaHuman Creator (UE 5.6+) automatisch an Körpergröße an. Preise bei den Vollpaketen (Polyphoria u. a.) liegen typischerweise 50–150 $ – **Budgetfalle**. Günstige/kostenlose Reihenfolge:

| Empfehlung | Verkäufer | URL | Preis | Hinweis | Konf. |
|---|---|---|---|---|---|
| **Paladin RPG Set (kostenlos bis 06.10.2026)** | Polyphoria | https://www.fab.com/listings/59fb644c-2d7f-401f-ab48-4cf02dce7392 | 0 $ (sonst 69,99 $) | Parametrische MetaHuman-Rüstung, UE 5.6; als schwere Ritter-/Wächter-Rüstung | [V] |
| **Medieval Cloth 03: Medieval Town Folk** | Bartosz Wozny | https://www.fab.com/listings/5ea65a61-dd50-407f-9787-b11f7f494f00 | [?] (Einzelanbieter, vermutlich günstig) | Tunika, Gürtel, Hose, Stiefel, **Kapuze**, 3 Texturvarianten, 2 Körpertypen – ideal für Banditen/Dorfbewohner | [S] |
| **Medieval Bandit – Metahuman** | (Fab dd6412d0…) | https://www.fab.com/listings/dd6412d0-5b1a-46e9-a410-a6408ea95d00 | [?] | Modulare SK-Gruppen (Hüte, Haare, Köpfe, Brust) für Bandit/Söldner/Nordmann/Kreuzfahrer; UE4+UE5-Skelett; Master-Material + Masken | [S] |
| Medieval outfit – MetaHuman Parametric tunic/jacket/peasant robe (Mesh Chords) | Lev_Prostoy | https://www.fab.com/listings/70f37ae9-5644-4ae2-a8f6-22bd7e3218a1 | [?] | Parametrisch, Cloth-Fuzz-Shader, Bauern-/Banditenlook | [V: Forum, ohne Preis] |
| PolyWear – Rigged Medieval Metahuman Clothes | PolyWear | https://www.fab.com/listings/ef230525-475a-4961-bc61-8ce0a1139e96 | [?] | 5 Tuniken, 4K PBR, nur MetaHuman Male Medium/Normal | [V: Forum, ohne Preis] |
| Metahuman – Medieval Clothes & Dress I/II/III | (Fab 31ab9919…, 52e6d5e6…, 86375381…) | siehe IDs | [?] | Skinned auf mehrere MetaHuman-Körpergrößen | [S] |
| Premium-Option: Modular Medieval NPC V2 – Metahuman | Polyphoria | https://www.fab.com/listings/4eb02787-c32d-4a10-b36b-bb237cffd738 | [?] (Snippet-Umfeld 99–150 $) | Parametrische Outfits Spätmittelalter (Dorfbewohner, Hof), UE5-Skelett | [S] |

Hinweis: Das vorhandene ROG Medieval Robes ist nicht MetaHuman-parametrisch; für Banditen reicht evtl. Medieval Cloth 03 + Paladin-Teile + eigene Material-Varianten.

## 4. Ritual-/Siegel-Props (Steinkreise, Runensteine, Altäre, Obelisken, Statuen)

| Empfehlung | Verkäufer | URL | Preis | Nanite/LOD | Warum | Konf. |
|---|---|---|---|---|---|---|
| **Free Dark Fantasy Stone Statue, Pedestal, and Sword** | (Fab 9aceb3ef…) | https://www.fab.com/listings/9aceb3ef-8c74-432b-b83a-4edfa957926f | **0 $** | Nanite-optimiert | Kapuzen-Steinfigur mit Zeremonienschwert + Podest, einzeln nutzbar – Schrein/Krypta/Ritualplatz | [S] |
| **Ancient Ruins – Free Asset Pack (26 Pieces)** | JamesRoHa / Hyperdense (Fable X) | https://www.fab.com/listings/c6bd4209-8420-499f-99b7-f47b8492b2d1 | **0 $** | UE5, [?] | 26 modulare Ruinenteile, roter Verwitterungs-Shader, für Dark Fantasy | [V: Forum] |
| **Medieval Stone Bridge + Hebe Fountain (Old-European series, UE 5.8)** | BongFilter / Pierogi3 | https://www.fab.com/listings/4c64ce34-195b-4b45-8e14-70273cc984b5 · https://www.fab.com/listings/cd1dc9b7-be6e-46c8-8e7d-7367b1c4ac92 | **0 $** | Nanite, handgebaute UCX-Kollision, 4K | Brücke + Brunnen mit Statue; Serie soll Stadtmauern/Tore/Fachwerk bekommen – Seller beobachten | [V: Forum] |
| **Runestone Pack** | Gamertose | https://www.fab.com/listings/9c0a79f4-a19a-41c3-87c6-1b5e68d5d5ad (itch: 7,99 $) | ~7,99 $ | [?] | Runensteine mit 15 Symbol-Texturvarianten + Props | [S] |
| Rune Stones Package / 19 Assets | (Fab 615ff111…) | https://www.fab.com/listings/615ff111-13a1-45ad-b60a-2e3a6a38351b | [?] | PBR | 19 Runensteine | [S] |
| Glowing Runestones | (Marketplace-Migration) | https://www.unrealengine.com/marketplace/en-US/product/glowing-runestones | [?] | [?] | Leuchtende Runen + VFX (Bodenrisse, Ambient-Runen) → für „Siegel" | [S] |
| Magic Altar – Ancient Fantasy Pedestal | (Fab 67f8b859…) | https://www.fab.com/listings/67f8b859-6c75-4b40-adf6-d53df6defafd | [?] (Einzelasset) | [?] | Altar mit leuchtenden lila Runen – Quest-Objekt | [S] |
| Premium-Option: **Dark Fantasy Ruins** (75 Meshes) | (Fab 0960c079…) | https://www.fab.com/listings/0960c079-ccc0-4b67-b833-42ad36d3e18b | [?] | Nanite (5.0+) | Gotische Ruinen, mid-high poly | [S] |
| Premium-Option: DARK FANTASY GOTHIC STATUES | Naked Singularity | https://www.unrealengine.com/marketplace/en-US/product/dark-fantasy-statues-low-high-for-nanite | [?] | Low-Poly + Nanite-Version | Ritter-, Drachen-, Engel-, Pferdestatuen (Soulslike) | [S] |
| Steinkreis/Menhire: kein dediziertes realistisches Pack gefunden. Empfehlung: Megascans **Nordic Rauk Coast** (bezahlt, [?]) oder bereits vorhandene Megascans-Felsen hochkant + Runen-Decals (Runestone Pack Texturen) | – | – | – | – | – | [S] |

## 5. Banditenlager (Zelte, Palisaden, Wachtürme, Kisten, Lagerfeuer)

| Empfehlung | Verkäufer | URL | Preis | Nanite/LOD | Warum | Konf. |
|---|---|---|---|---|---|---|
| **[Nanite] Medieval War Camp Kit** | (Fab 3cc08b13…) | https://www.fab.com/listings/3cc08b13-9cb1-46a5-9bd2-47d743ee82b9 | **29,99 $** | Nanite, 4K | Zelte, Lagerprops, Palisaden – Nanite-Serie desselben Sellers wie „Medieval Harbor Kit"/„Medieval Village Kit" | [S] |
| Medieval Camp Environment Prop Pack | (Marketplace-Migration) | https://www.unrealengine.com/marketplace/en-US/product/medieval-camp-environment-prop-pack | [?] (früher ~15 $) | Low-Poly | 1 Zelt, 3 Sonnensegel, Palisadenstück, 6 Schilde, Feuerkorb, Fahnen, Banner – Turnier-/Lagerlook | [S] |
| Medieval Tents & Camping Props Pack | (Marketplace) | https://www.unrealengine.com/marketplace/en-US/product/medieval-tents-camping-props-pack | [?] | [?] | Zelte + Camping-Props | [S] |
| **Wooden Fort (Medieval Wooden Fort – Military Camp)** | Hivemind | https://www.fab.com/listings/17efc872-56e4-46b2-a084-135d2a97a39a | [?] (Hivemind-Umfeld 29,99–79,99 $) | optimiert, Vertex-Paint, Schnee-Parameter | Flaggen, Banner, Zelte, **Palisaden, Wachtürme**, Zinnen, Fässer – explizit „bandit camp"; BPs zum schnellen Zusammenbau | [S] |
| Premium-Option: **Medieval War Camp (Nanite Megapack)** | Hivemind | https://www.fab.com/listings/b95f77f7-00d8-4264-b8b1-27aa945b6055 | **79,99 $** | Lumen + Nanite, 317 Meshes | Komplettes Kriegslager/Waldsiedlung; Bewertung 4,6 | [V: gamedevwishlist (Unity-Preis) + S] |
| Premium: Modular Medieval Village (Bandit village) | Hivemind | https://www.fab.com/listings/76716e34-0fe4-403c-8b77-cdd7935c668e | ab 99,99 $ | [?] | Banditendorf mit Interieurs – zu teuer fürs Budget | [S] |

## 6. Wolf / Hirsch / Wildschwein / Bär mit Animationen (realistisch)

| Empfehlung | Verkäufer | URL | Preis | Inhalt | Konf. |
|---|---|---|---|---|---|
| **FOREST ANIMALS PACK** | Protofactor | https://www.unrealengine.com/marketplace/en-US/product/forest-animals-pack | [?] (Protofactor-Packs meist 40–60 $) | Bär (24 Anims), Wildschwein (13), Hirschkuh (8), Hirsch (11), Fuchs, Hase, Wolf (17); 4K, mehrere LODs, 31–35 Bones; UE 4.15+ – **alle vier Tiere in einem Pack, performance-freundlich** | [S] |
| AnimX: Forest Animals | (Fab d2c4b03a…) | https://www.fab.com/listings/d2c4b03a-f38d-4366-a233-02a1d49796d5 | [?] | Advanced Deer/Bear/Wolf/Fox, Low-Poly-Versionen für Fox/Wolf – kein Wildschwein | [S] |
| Premium-Option: **Animalia – Starter Kit** | GiM (Games in Motion) | https://www.unrealengine.com/marketplace/en-US/product/animals-vol-01-forest-animals | [?] (Einzeltier-Packs ~180 $ – Starter Kit vermutlich > 200 $) | Grauwolf, Braunbär, Rothirsch, Bison, Fuchs, Waschbär, Ratte, Spinne; 60-fps-Mocap, 4K, gFur – Referenzqualität, aber teuer; Animalia Wild Boar (pack) separat | [V: gameassetdeals Wolf-Pack 179,99 $; S] |
| Nicht empfohlen: LowPoly Wild Animals (199 Tiere, 40+ Anims) – stilisiert/low-poly, passt nicht zur Optik | – | – | – | – | [S] |

Hinweis: Das vorhandene Animal Variety Pack hat bereits Wolf/Hirsch/Wildschwein (stilisierter). Der Forest Animals Pack ergänzt Bär + realistischere Varianten in einem Kauf.

## 7. Untote / Ghule (realistisch, animiert)

| Empfehlung | Verkäufer | URL | Preis | Inhalt | Konf. |
|---|---|---|---|---|---|
| **Undead Pack** (6 Charaktere) | (Fab 761b172e…) | https://www.fab.com/listings/761b172e-7224-40a9-920f-59cc1afcaf10 | [?] | Necromancer, Terror, Lich, Undead 1–3; UE5-Epic-Skelett, Animationen enthalten; UE 5.4–5.6 | [S] |
| **Ghoul** (29 Anims) | (Fab fa42c93f…) | https://www.fab.com/listings/fa42c93f-b12f-4384-8826-b50c00be11b8 | [?] (Snippet nennt 69,99 $) | 5 Angriffe, 4 Gehen, 5 Rennen, 4 Tode; UE4-Skelettstruktur, läuft in UE5 | [S] |
| Old Undead Draugr – Zombie Warrior (#72) | (Fab 0abdd481…) | https://www.fab.com/listings/0abdd481-4921-4063-bf22-a3fc8e67ab53 | 29,99 $ (statt 39,99 $) | Nordischer Draugr in verrotteter Rüstung, PRO-Paket mit Quelldateien; leicht stilisiert | [S] |
| Undead warriors pack | (Fab a18a3b9a…) | https://www.fab.com/listings/a18a3b9a-2b97-4f65-82d9-38d296b61439 | [?] | 4 animierte Untote, PBR, Epic-Skelett (UE4) | [S] |
| Animationen dazu: Necromancer and Undead Animations (Fab e2dfd29a…), Undead Zombie Animation Pack 1 (deed52be…), Zombie Starter MoCap Pack (26 Anims, günstig) | – | – | [?] | Für Retarget auf eigene Meshes (Skeleton Knight vorhanden) | [S] |
| Premium-Option: Dismemberable Zombie Pack 01 | (Fab dc8cb28c…) | https://www.fab.com/listings/dc8cb28c-6f61-47bf-b1fb-a4cdfdda1f43 | [?] | UE5-Skelett, Zerstückelungssystem, ARKit-Blendshapes | [S] |

## 8. Bauteile: realistisches Holz/Stein-Modulkit (Valheim-artiges Snapping)

| Empfehlung | Verkäufer | URL | Preis | Nanite/LOD | Warum | Konf. |
|---|---|---|---|---|---|---|
| **Modular Wooden Buildings** | Hivemind | https://www.fab.com/listings/da4eef5a-f6b1-4ae3-8258-34fc51915e27 | **49,99 $** | Nanite (5.0+), „full high-quality Nanite kit" | Explizit „building system ready / survival game building systems"; Häuser, Hütten, Wachtürme, Stege, Zäune; 18 BP-Prefabs + 38 Props – **beste Passung zum ESRPG-Ersatz** | [S] |
| Modular Medieval Buildings (Modular Medieval Houses) | Hivemind | https://www.unrealengine.com/marketplace/en-US/product/modular-medieval-buildings | [?] (29,99–79,99 $ Umfeld) | [?] | Ebenfalls „perfect for survival game building systems", Stein/Fachwerk-Varianten | [S] |
| Survival Base Builder – Medieval Wooden Fort Modular Kit | 3D Tudor | https://www.fab.com/listings/ccfd9cee-0f1c-4e48-b51f-8c3282026e13 (Gumroad ~19,99–39,99 $) | ~20–40 $ | [?] | Wände, Türme, Tore, Plattformen, Treppen, Barrikaden – Palisaden-/Fort-Bauteile fürs Snapping | [S] |
| Premium-Option: House Forge: Modular House Building Kit | (Fab 277b975e…) | https://www.fab.com/listings/277b975e-2158-41ef-908a-ef08bc26a409 | ab 99,99 $ | Nanite-ready | 4 Kits, 146+ Teile, vorgesetzte Snap-Rotationen, Kollisionen – teuer | [S] |
| Hearthvale: Medieval Houses & Tavern Kit | (Fab fb890a55…) | https://www.fab.com/listings/fb890a55-be4e-45b1-9401-4e6299224e11 | [?] | [?] | 5-Unit-Grid-Snapping | [S] |

Praxis-Hinweis: Für Valheim-Snapping zählt einheitliches Raster (z. B. 200/400 cm) und Pivot an der Kante – bei jedem Kit vor dem Kauf die Rastergröße in der Beschreibung/Fragen prüfen; Hivemind-Kits nutzen ein konsistentes Raster laut Beschreibung [S].

## 9. Kräuter / Beeren / Pilze (sammelbar)

| Empfehlung | Verkäufer | URL | Preis | Warum | Konf. |
|---|---|---|---|---|---|
| **Wild Harvest: Berries / Mushrooms / Herbs / Grains** | NV3D (Matt_NV3D) | Berries https://www.fab.com/listings/fa10b35f-4793-4aa3-8c5b-6fc282ca2677 · Mushrooms https://www.fab.com/listings/91a2fea5-12fc-4eef-bb89-0b1bb90a18a3 · Herbs https://www.fab.com/listings/f7b57522-aba7-41a6-a66a-ad2d6cecbca9 | [?] pro Pack (Unity-Pendant günstig) | 6 Arten je Pack (Blaubeere, Preiselbeere, Johannisbeere, Himbeere, Stachelbeere, Erdbeere; Pfifferling, Fliegenpilz, Kräuterseitling, Totentrompete, Enoki, Schmetterlingstramete), Wachstumsstufen, Ernte-BP, UI-Icons, SFX – **fertiges Gather-System** | [V: Forum, ohne Preis] |
| Nanite Flower Pack / Nanite Forest Environment Pack | (Fab 183eb674…, 660eb816…) | https://www.fab.com/listings/660eb816-b257-4207-9dfa-b8c35f774c8c | [?] | 43 bzw. 136+ botanisch korrekte Nanite-Pflanzen – für Kräuter-Optik (Lumen/Nanite) | [S] |
| Quixel Legacy-Bibliothek (falls 2024 beansprucht) | Quixel | Fab-Bibliothek | 0 $ | 3D-Plants: Pilze, Farne, Beerensträucher (Legacy-LODs, Nanite per Klick) | [S] |
| Megaplants (kostenlos) | Quixel Megaplants | https://www.fab.com/sellers/Quixel%20Megaplants | 0 $ | Nur Bäume/Setzlinge – Sträucher/Gräser angekündigt | [V] |

## 10. Boote (Ruder-/Fischerboot)

| Empfehlung | Verkäufer | URL | Preis | Nanite | Konf. |
|---|---|---|---|---|---|
| **Medieval Boats, Rowboats & Ships Pack Vol. 1** | (Fab 725f78c6…) | https://www.fab.com/listings/725f78c6-bd43-4881-a28d-10cd5ccbef08 | [?] | Low-Poly, 2K/4K packed; 5 Boote (Ruder-, Transport-, Fischer-, Segelboot) | [S] |
| Medieval Fishing Boats Pack Vol. 2 | derselbe Seller | https://www.fab.com/listings/2f11c3b8-48fe-470b-bccc-6cf8781daa31 | [?] | Netze, Reusen, Dock-Props | [S] |
| Boatyard VOL.2 – Old Boats (Nanite) / VOL.3 Fishing Ship | Dekogon | https://www.fab.com/listings/703383ba-1cf5-42b0-bf13-b4756bb30023 | ~39,99 $ (VOL.1/4 Preis) | Nanite + Low-Poly-Versionen, 4K – eher neuzeitlich, Vol.2 „alte Boote" passt | [S] |
| [Nanite] Medieval Harbor Kit | wie War Camp Kit | https://www.fab.com/listings/eac56686-c7c5-47a6-8a98-9bc8ad321643 | [?] (~29,99 $ Serie) | 29 Nanite-Meshes, 4K, Docks/Hafenprops | [S] |

## 11. Randnotiz: SFX und UI/Icons

- **Medieval RPG Toolkit – Foley FX** (Big Red Studio) – kostenloses Sample: 38 Schritte, 12 Türen, 25 Item-Layer, 25 UI-FX. [S]
- Medieval Fantasy RPG Sound Effects Pack 1 (Gravity Sound, itch) 14,99 $; FANTASY & MEDIEVAL BUNDLE (Fab fdee38b2…, 200 + 250 SFX) [?]; Ultimate Medieval Fantasy UI SFX (Cyberwave Orchestra, Fab c7c477a6…) [?]. [S]
- Icons: Fantasy RPG Icons (500+) auf Fab [?]; kostenlos: „50 Free Fantasy Items & Loot Icons" (AssetSmithy, itch), „Ultimate Fantasy RPG Icon Pack 50+" (CC0, itch), „180 Medieval/Fantasy RPG UI Kit" (Vektor-Quellen, Fab). [S]

---

## Priorisierte Einkaufsliste (Budgetvorschlag)

1. **Sofort, 0 $**: Paladin RPG Set (bis 06.10.), Global Search Pro, Free Dark Fantasy Stone Statue, Ancient Ruins Free Pack, Stone Bridge + Hebe Fountain (UE 5.8), Medieval RPG Toolkit Foley FX, alle Quixel Megaplants.
2. **Kern (~110–150 $)**: Modular Wooden Buildings (49,99), [Nanite] Medieval War Camp Kit (29,99), GameDevHero Sword&Shield Bundle (~18), Realistic Medieval Weapons & Shields Kit (~15–25, prüfen), Runestone Pack (~8).
3. **Zweite Welle (~100–150 $)**: Forest Animals Pack (Protofactor), Wild Harvest Berries + Mushrooms, Medieval Cloth 03 oder Medieval Bandit MetaHuman, Undead Pack oder Ghoul.
4. **Später/optional**: Medieval Boats Vol. 1, Medieval War Camp Megapack (79,99) nur wenn Kit nicht reicht.
Gesamt realistisch 250–350 $ → innerhalb 500 €. Vor jedem Kauf: Fab-Seite auf UE-5.8-Kompatibilität, Nanite-Flag, Texturgrößen und Personal-Preis prüfen; Sales (Fab Summer/Black Friday) abwarten wo möglich.

## Sources

- https://quixel.com/news/quixel-on-fab-new-megascans-and-megaplants
- https://quixel.com/license
- https://quixel.com/news/discover-the-latest-quixel-megascans-and-free-megaplants
- https://80.lv/articles/create-lush-nanite-foliage-ready-forests-with-this-free-quixel-asset-pack
- https://gamefromscratch.com/get-18000-quixel-megascans-assets-free-again/
- https://www.cgchannel.com/2024/10/epic-games-has-made-megascans-free-to-all-but-only-until-the-end-of-2024/
- https://dev.epicgames.com/documentation/en-us/fab/licenses-and-pricing-in-fab
- https://support.fab.com/s/article/Fab-Transition-FAQs?language=en_US
- https://www.fab.com/megascans-free
- https://www.fab.com/limited-time-free
- https://www.unrealengine.com/fabfreecontent
- https://zerotobeast.com/fab-free-assets-september-22-october-6-2026/
- https://gamefromscratch.com/september-free-gamedev-assets-round-up-2/
- https://www.cgchannel.com/2025/12/get-400-free-assets-for-building-a-medieval-village-in-unreal-engine/
- https://digitalproduction.com/2026/01/08/epic-drops-80-free-temple-assets-on-fab/
- https://www.cgchannel.com/2026/01/get-80-free-modular-assets-for-creating-a-temple-environment/
- https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7
- https://www.fab.com/listings/2e11a225-a6ea-4781-a3e1-fe975b461894
- https://www.fab.com/listings/345fe1f2-b61c-4e31-b737-dca2c63e043f
- https://www.fab.com/listings/9169dd2d-34e6-49dc-8214-7ccf9f235cb5
- https://www.fab.com/listings/a6ebdc2b-3a45-4e35-9dc1-1b99c37e08ba
- https://forums.unrealengine.com/t/roginich-medieval-weapons-shields-bundle/2468882
- https://www.fab.com/listings/75b2c70e-d8d3-4840-96a2-32ed39d86745
- https://forums.unrealengine.com/t/gamedevhero-sword-and-shield-animations-v1/2725110
- https://gamedev-hero.itch.io/sword-and-shield-animation-bundle-uefbx
- https://www.fab.com/listings/21ab233f-4dc3-4007-912c-1d6ccabd2e15
- https://www.fab.com/listings/9c8bc427-0584-45ee-950c-e1626ee83ee2
- https://www.unrealengine.com/marketplace/en-US/product/sword-shield-animset-pro
- https://www.fab.com/listings/ad386b69-b2af-4d62-93a6-c7e61e4b7ed5
- https://www.fab.com/listings/3bc06c64-1cd3-4928-9f63-a58e7af0ebfb
- https://www.fab.com/listings/59fb644c-2d7f-401f-ab48-4cf02dce7392
- https://www.fab.com/listings/5ea65a61-dd50-407f-9787-b11f7f494f00
- https://www.fab.com/listings/dd6412d0-5b1a-46e9-a410-a6408ea95d00
- https://forums.unrealengine.com/t/mesh-chords-medieval-outfit-metahuman-parametric-tunic-jacket-peasant-robe/2725367
- https://forums.unrealengine.com/t/polywear-rigged-medieval-metahuman-clothes/2620966
- https://www.fab.com/listings/4eb02787-c32d-4a10-b36b-bb237cffd738
- https://www.fab.com/listings/9aceb3ef-8c74-432b-b83a-4edfa957926f
- https://forums.unrealengine.com/t/fable-x-ancient-ruins-free-asset-pack-26-pieces-custom-rematerials/2431144
- https://forums.unrealengine.com/t/free-old-european-medieval-series-for-ue-5-8-stone-bridge-hebe-fountain-nanite-hand-authored-collision-demo-maps/2736923
- https://www.fab.com/listings/9c0a79f4-a19a-41c3-87c6-1b5e68d5d5ad
- https://www.fab.com/listings/615ff111-13a1-45ad-b60a-2e3a6a38351b
- https://www.unrealengine.com/marketplace/en-US/product/glowing-runestones
- https://www.fab.com/listings/67f8b859-6c75-4b40-adf6-d53df6defafd
- https://www.fab.com/listings/0960c079-ccc0-4b67-b833-42ad36d3e18b
- https://www.unrealengine.com/marketplace/en-US/product/dark-fantasy-statues-low-high-for-nanite
- https://www.fab.com/listings/3cc08b13-9cb1-46a5-9bd2-47d743ee82b9
- https://www.unrealengine.com/marketplace/en-US/product/medieval-camp-environment-prop-pack
- https://www.fab.com/listings/17efc872-56e4-46b2-a084-135d2a97a39a
- https://www.fab.com/listings/b95f77f7-00d8-4264-b8b1-27aa945b6055
- https://gamedevwishlist.com/asset/105519
- https://www.unrealengine.com/marketplace/en-US/product/forest-animals-pack
- https://www.fab.com/listings/d2c4b03a-f38d-4366-a233-02a1d49796d5
- https://www.unrealengine.com/marketplace/en-US/product/animals-vol-01-forest-animals
- https://www.gameassetdeals.com/asset/191818/animalia-gray-wolf-pack
- https://www.fab.com/listings/761b172e-7224-40a9-920f-59cc1afcaf10
- https://www.fab.com/listings/fa42c93f-b12f-4384-8826-b50c00be11b8
- https://www.fab.com/listings/0abdd481-4921-4063-bf22-a3fc8e67ab53
- https://www.fab.com/listings/a18a3b9a-2b97-4f65-82d9-38d296b61439
- https://www.fab.com/listings/dc8cb28c-6f61-47bf-b1fb-a4cdfdda1f43
- https://www.fab.com/listings/da4eef5a-f6b1-4ae3-8258-34fc51915e27
- https://www.unrealengine.com/marketplace/en-US/product/modular-medieval-buildings
- https://www.fab.com/listings/ccfd9cee-0f1c-4e48-b51f-8c3282026e13
- https://www.fab.com/listings/277b975e-2158-41ef-908a-ef08bc26a409
- https://www.fab.com/listings/fa10b35f-4793-4aa3-8c5b-6fc282ca2677
- https://www.fab.com/listings/91a2fea5-12fc-4eef-bb89-0b1bb90a18a3
- https://forums.unrealengine.com/t/nv3d-wild-harvest-berries/2613609
- https://www.fab.com/listings/660eb816-b257-4207-9dfa-b8c35f774c8c
- https://www.fab.com/listings/725f78c6-bd43-4881-a28d-10cd5ccbef08
- https://www.fab.com/listings/703383ba-1cf5-42b0-bf13-b4756bb30023
- https://www.fab.com/listings/eac56686-c7c5-47a6-8a98-9bc8ad321643
- https://www.unrealengine.com/marketplace/en-US/product/medieval-rpg-toolkit-foley-fx
- https://www.fab.com/listings/fdee38b2-fe6c-44d5-ad49-6a16699c4f57
- https://www.unrealengine.com/marketplace/en-US/product/fantasy-rpg-icons-500
- https://assetsmithy.itch.io/50-free-fantasy-items-loot-icons-rpg-inventory-pack-sampler
