# Kaufempfehlung Dorf, Material, Lager (03.10.2026)

Grundlage: Lore `docs/konzept/2026-09-28-ash-konzept-v1.md`, Slice-Spec v2, Fab-Bibliothek `docs/fab-library/fab_library_2026-10-02.csv`, `docs/reference/mesh-quellen-fab.md`, `lager-lizenzen.md`, Fab-Seiten der Brushify-Packs (am 03.10. im Browser gelesen, Preise inkl. Steuern, Standard-Lizenz „ab“).

## Was Lore und Slice verlangen
- Lebendiges Bauerndorf (Bauern, Handwerker, Händler) mit Taverne (Wirt), Laden (Händler), Heilerhaus, Schmiede, Wegstein, Höfe und Felder; Slice-NPCs: Händler, Wirt, Heiler, Auftraggeber an festen Plätzen.
- Verlassene Siedlung „alte Mauern im Wald“, überwucherte Ruine mit Siegel, Banditenlager.
- Stil: „realistisch, düster, leicht stilisiert“, kein Low-Poly.
- P1: Häuser kaufen (Innenräume), Burgen, Städte, Ordensruine, Gutshof. Kirchen kommen in der Lore nicht vor.

## Was S7even schon besitzt (nur herunterladen, 0 €)
| Pack | Wofür | Engine |
|---|---|---|
| Medieval Village (Rossi), 496 Nanite-Meshes | Hauptdorf in MGE-Qualität | in Fab prüfen |
| Countryside: Windmills & Barns | Höfe, Scheunen, Windmühlen, Zäune, Roggenfelder | 5.8 |
| Watermills / Nature Environment | Wassermühle am Fluss | 5.8 |
| Slavic Village (244 Meshes) | Holzdorf, Alternative/Ergänzung | 5.8 |
| Medieval Houses Modular Vol 2 | Fachwerk/Stein-Module, 16 Fertighäuser | 5.8 |
| Modular Medieval Town with Interior | Innenräume für Taverne, Laden, Heiler | 5.8 |
| Fantasy Interior Environment (im Projekt) | Möbel | 5.8 |
| Modular Lost Ruins Kit (im Projekt), RuinedCrypt (Lager) | Ruine, verlassene Siedlung | – |

## Was wirklich fehlt
1. Auto-Landschaftsmaterial (Entscheidung: Brushify).
2. Feldwege als Spline (Erde, Matsch, Kies).
3. Zelte und hölzerne Palisade in guter Qualität (Banditenlager).
4. Heu (klein).

## Brushify-Packs im Vergleich
| Pack | Preis ab | Für Ash nützlich |
|---|---|---|
| Environment Shaders | 21,12 € | nur Auto-Material |
| **Natural Roads** | 26,40 € | Auto-Material + 12 Weg-Materialien (Kies, Erde, Matsch) für Splines + Holzzäune, Steinmauern, Wegweiser, Holzsteg |
| Grasslands | 26,40 € | Auto-Material + 8K-Wiesentexturen, Felsen, Hintergrundberge |
| **Fantasy** | 84,54 € | Auto-Material + Holzdorf mit Innenräumen, Forts, **Zelte, Palisade**, Windmühle, 88 Props, Feldfrüchte |
| Medieval Buildings | 52,83 € | Steinstadt, Burg, Kirche – überschneidet sich mit Besitz, meist P1 |
| Forest / Moorlands | je 52,83 € | Zeder/Birke/Ahorn bzw. Heide – passt nicht zum Fichten-Tal |

## Empfehlung
1. **Kaufen: Brushify Natural Roads (26,40 €).** Bringt das Auto-Material und löst die Feldwege. Günstigster Weg zum Material mit echtem Mehrwert.
2. **Optional: Brushify Fantasy Pack (84,54 €)** nur, wenn das Banditenlager Zelte/Palisade/Fort bekommen soll und die Props gefallen. Günstigere Alternative für die Lücke: Medieval War Camp Kit (~30 $, stand schon auf der Wunschliste).
3. **Nicht kaufen:** Medieval Buildings, Forest, Moorlands, Studio Edition.
4. **Kostenlos zuerst laden (ins Lager):** Medieval Village (Rossi), Countryside Windmills & Barns, Watermills, Modular Medieval Town with Interior. Damit ist das „nur kaputte Hütten“-Problem gelöst, ohne Geld.
5. Brushify-Packs teilen Dateien („Overwrite files“) – nur im Lager zusammenführen.

## Folgearbeiten
- Spec v2 sagt noch „kein Brushify“ (Z. 175, 186) – nach dem Kauf anpassen (Lizenz dann über Fab belegt).
- Stil im Lager gegen MGE prüfen (Brushify-Gebäude haben 2K-Kacheltexturen).
- UE-5.8-Test im Lager vor jeder Migration.

## Korrektur nach Rückmeldung S7even (03.10. spät)
- **Keine Low-Poly-ESRPG-Modelle im Spiel.** Damit ist das Banditenlager (Palisade = ESRPG-Spike-Wall) und jedes sichtbare ESRPG-Mesh (Zelte, Lager-Props, Brücken, Brunnen, Baukasten) ein echter Ersatzbedarf. Das macht das **Fantasy Pack** wieder zur Hauptempfehlung: Palisade, Forts, Zelte, Lager- und Kochzeug, Waffen, Kisten, Fässer, Feldfrüchte, Jagdzeug, Windmühle, Holzdorf mit Innenräumen – plus Auto-Material.
- **Bäume: kein Fichtental vorgegeben, „normale Holz-Bäume“.** Forest/Moorlands wurden zu Unrecht wegen „Fichte“ ausgeschlossen. Trotzdem nicht Brushify Forest (1K-Blatt-Atlanten), sondern die bereits besessenen **Quixel Megaplants** (Nanite): English Oak, European Beech, Silver Birch, Norway Maple, European Hazel, European Aspen, Hornbeam, Black Poplar, Goat Willow, Elder – gratis, höchste Qualität; als erntbare Foliage-Types nach der 3-Asset-Regel umsetzen.

### Neue Empfehlung
1. Kaufen: **Brushify Fantasy Pack (84,54 €)** – Material + Ersatz für ESRPG-Lager-/Dorf-Optik.
2. Dazu: **Brushify Natural Roads (26,40 €)** – Feldwege als Spline; Packs lassen sich zusammenführen. Summe 110,94 €.
3. Gratis laden: Megaplants-Bäume, Medieval Village (Rossi), Countryside Windmills & Barns, Watermills, Modular Medieval Town with Interior.
4. Im Lager prüfen: Polycount/Optik des Fantasy Packs gegen MGE/Rossi, bevor etwas ins Tal kommt. Liste der im Spiel sichtbaren ESRPG-Meshes erstellen (Ersatzliste).

## ENTSCHEIDUNG (03.10.2026, S7even)
**Gekauft wird nur das Brushify Fantasy Pack (84,54 €).** Natural Roads erst später und nur, wenn Feldwege mit Material-Layer/Landscape-Spline/MGE-Weg nicht reichen (Material steckt in jedem Pack, kein Upgrade-Preis). Medieval Buildings nicht (Burg/Steinstadt = P1, Besitz deckt ab).
Nächste Schritte: Pack ins AshLager → Test UE 5.8, Polycount/Optik gegen MGE/Rossi, Auto-Material auf Test-Landschaft → Ersatzliste sichtbarer ESRPG-Meshes → Spec v2 („kein Brushify“, Z. 175/186) anpassen → Plan `docs/archiv/vor-umps/superpowers/plans/2026-10-03-flusstal-wasser-material.md` Task 1–2 auf Brushify umstellen. Gratis aus der Bibliothek ins Lager: Megaplants-Laubbäume, Medieval Village (Rossi, 5.8 prüfen), Countryside Windmills & Barns, Watermills, Modular Medieval Town with Interior.
