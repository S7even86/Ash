# Vergleich Auto-Landschaftsmaterial (03.10.2026)

Quelle: Websuche vom 03.10. Fab-Seiten waren nicht abrufbar (HTTP 403), Preise stammen aus Suchtreffern und Hersteller-Seiten. **Vor jedem Kauf auf der Fab-Seite gegenprüfen.** UE-5.8-Tauglichkeit ist bei keinem Produkt belegt.

| Option | Preis | Layer | Auto-Mischung | Technik | Passt zu Acker/Feldweg | UE 5.8 | Lizenz |
|---|---|---|---|---|---|---|---|
| Eigenbau auf MGE (`M_AshLandscape_Auto`) | 0 € (Arbeitszeit) | 8 MGE-Layer + `Auto` | Neigung, Höhe, Rauschen nach Wunsch | RVT, Pfützen, Wetter schon drin | ja (PlowedSoil, Fields, Dirt, Mud) | läuft im Projekt | Fab-Lizenz MGE „Medieval Village Megascans Sample“ |
| MW Landscape Auto Material (MAWI United) | im Besitz (laut Suche auf Fab gratis) | 5 prozedurale Layer | ja, inkl. Wolken/Wasser/Schnee, Bake in Splatmaps | 4K, Nanite nicht belegt | nur mit eigenen Texturen | ungeprüft | Standard, im Besitz |
| Procedural Biomes (Mythra Tech) | im Besitz; Marketplace-Preis 119,99 $ | 6 Layer je Biom, 10 Gräser | Neigung/Höhe, Schnee | RVT, Wind, Regen/Schnee-FX | nein (Wald/Fels) | Marketplace nennt nur 4.26–5.1, Fab-CSV nennt 5.8 | im Besitz |
| Brushify Environment Shaders Pack | 19,99 $ (Suchtreffer) | 11 Layer (Gras, Wüste, Wald, Schnee, Strand, Dünen, Matsch, Krater …) | ja, plus Procedural Grass/Rocks | RVT, POM, Triplanar, Tessellation, Lumen/Nanite laut Anleitung; Nanite-Displacement nur per ini | nein (kein Acker/Weg-Layer) | Anleitung für 5.5; 5.8 offen | **nicht in deiner Bibliothek**, Lizenz neu klären |
| World Forge | ab 29,99 £ (Gumroad) | über 150 Texturen, mehrere Layer | ja | Nanite-Displacement, Nanite-Foliage, RVT, Schneelayer, Wind | nach Anpassung | nur 5.3–5.5 genannt | Gumroad/Fab, nicht im Besitz |
| Unreal Sensei AutoLandscape | 25 $ (Gutschein UNREAL5 = 0 $; separat freie Version) | Megascans-ausgelegt | ja, Texture-Repeat-Removal, Triplanar, Auto-Foliage | Nanite-Displacement | nach Anpassung | UE5, Version offen | Gumroad |
| Landscape Pro 2.0 (STF3d) | im Besitz | 7 Layer | ja, Tessellation | Tessellation (veraltet) | nein | gilt als UE4-alt | im Besitz |

## Bewertung

- **Technik:** Brushify und World Forge sind am weitesten (Nanite/POM/Displacement, viele Biome). Für ein mittelalterliches Tal sind Biome wie Wüste, Strand und Krater unnötig. Es fehlen Acker und Feldweg, die für das Spiel nötig sind.
- **Preis:** Eigenbau 0 €, MW Auto Material 0 € (im Besitz), Brushify ca. 20 $, World Forge ca. 35–40 €, Unreal Sensei 0–25 $.
- **Nutzen für Ash:** Der Eigenbau liefert genau die vier Pflicht-Layer mit RVT, Pfützen, Nässe und Wetter. Alle anderen Optionen müssten Acker und Feldweg nachgerüstet bekommen und das Wetter-Tool (`setup_weather_ground.py`) durchlaufen.
- **Risiken:** Brushify-Lizenz ungeklärt (keine Datei in der Bibliothek). RVT-Bug „Landscape flach“ in Brushify unter 5.5 gemeldet. World Forge nur bis 5.5 genannt.

## Empfehlung

1. Eigenbau als Hauptweg.
2. Gratis nebenbei: im Fab-Vault prüfen, ob MW Landscape Auto Material unter 5.8 öffnet; als Slope-/Höhen-Vorlage nutzbar.
3. Kein Kauf, bevor der Eigenbau auf der Testlandschaft gesehen wurde. Falls das Ergebnis nicht reicht, wäre Brushify (20 $) die günstigste Kaufoption, mit Lizenzprüfung und Zusatz-Layern für Acker/Weg.

## Quellen

- https://www.fab.com/listings/717e28ab-c620-4235-b78d-b24ad6685e43 (Brushify Environment Shaders Pack)
- https://www.versluis.com/2025/07/creating-a-new-landscape-with-brushify-in-unreal-engine-5-5/
- https://www.unrealengine.com/marketplace/en-US/product/procedural-biomes
- https://www2.unrealengine.com/marketplace/en-US/product/mw-auto-material/questions
- https://arghanion.gumroad.com/l/tapagm (World Forge)
- https://gumroad.com/l/gubEb (Unreal Sensei)
- https://fab.com/s/fc6cfcc1cf56 (Landscape Pro 2.0)
