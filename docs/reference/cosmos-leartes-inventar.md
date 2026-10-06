# Cosmos (Leartes): S7evens Inventar und was davon für Ash taugt

Stand: 05.10.2026, gelesen unter https://cosmos.leartesstudios.com/inventory mit S7evens eigenem Login. **Nachgeprüft 06.10.2026:** unverändert 24 Einträge, nichts nach Fab eingelöst; Galerien der 9 Umgebungen in `galerie-basics/cosmos_01..03.jpg` (siehe `asset-galerie-basics.md` §9).

**Inventar:**
- 24 Einträge. 23 davon sind „Owned“, alle mit **Studio License**.
- Der 24. Eintrag ist das Bündel „Best Core Game Dev Assets & Tools Megabundle Tier 3“, über das der Rest gekauft wurde.
- **Noch nichts davon liegt auf den Platten.** Einzige Ausnahme sind alte, nicht lizenzierte Hyper-**v2**-Kopien unter `F:\UnrealAssets\Templates\Hyper`. Die bleiben gesperrt, siehe [hyper-pakete.md](hyper-pakete.md).

**Holen:** Jede Produktseite hat den Knopf „Get Redeem Code for FAB“. Damit landet das Paket in der Fab-Bibliothek und lässt sich wie gewohnt über das Lager (`G:\AshLager`) holen. Vor dem ersten Einlösen die Lizenzbedingungen der Studio License in [lager-lizenzen.md](lager-lizenzen.md) eintragen.

## 1. Für Ash interessant

| Paket | Was es ist | UE | Wofür in Ash | Wann |
|---|---|---|---|---|
| **Modular Save** (Leartes Tools) | Speicher-Framework: Slots, Mehrspieler (PlayerIndex), Steam Cloud, AutoSave, Checkpoints, speichert Actor-Lage und BP-Variablen, fertige UI. 15 C++-Klassen. Braucht OnlineSubsystem/Steam | 5.0–5.8 | Kandidat für Paket 8. Das ESRPG-Speichern ist laut Community nicht World-Partition-fest (`1403790186202009741`). **Zu World Partition sagt die Seite nichts**, deshalb erst im Lager gegen ESRPG-Speichern und Easy Multi Save testen | Paket 8, Spike |
| **Project Optimization Tool (POT 1.2)** | Editor-Werkzeug: Gesundheitswert des Projekts, Textur- und Mesh-Prüfung, Duplikate, ungenutzte Assets, kaputte Referenzen, Abhängigkeits-Ansicht, Ein-Klick-Korrekturen (Nanite, LOD, Mipmaps, Kollision, Redirectors), rückgängig machbar | 5.0–5.8 | Leistung und Aufräumen (Abgleich Teil 2, §7). **Erst im Lager probieren.** In Ash die Ein-Klick-Korrekturen nicht auf Vendor-Ordner anwenden: Die liegen nicht in git, also vorher sichern | jetzt nutzbar |
| **Underwater Sunken Ship** | 161 Meshes: Wrack, Kanonen, Unterwasser-Props, Fische | 5.0–5.8 | Tauchen (45 s, Entscheidung 04.10.): Wrackteile, Fässer und Kisten im See oder später im Meer; Unterwasser-Erkundung laut Konzept | P1 (Tauch-Inhalte) |
| **Dwarven Citadel Megapack** | Unterirdische Zwergenhallen, Statuen, Brücken über Feuerschluchten, Grabkammer mit Skeletten und Münzen, Tränke, Grimoire. Lumen-Szene | 5.x | Dungeons und Höhlen-Innenräume, Schatzkammer, Requisiten (Tränke, Bücher, Skelette). Passt zur offenen Brainstorm-Frage „weitere Völker“ (Zwerge) | P1 |
| **Frozen Norse** | 102 Meshes: verschneite nordische Ruinen, Bögen, Statuen, Brücke, Felsen, Schneehaufen | 5.0–5.8 | Winter- und Bergregion, Ruinen an kalten Orten; Schnee-Props für das Wetter | P1 / Weltausbau |
| **Ancient Tech Sanctuary in a Mythical Forest** | 105 Meshes: alte Ruinen, Türme, leuchtende Glyphen, schwebende Inseln, 13 Master-Materialien, 5 Niagara | 5.2–5.8 | Mystische Orte für die Lore (uraltes Wesen, Visionen). Stil eher „High-Tech-Fantasy“, nur einzelne Teile nehmen | später, Stil prüfen |
| **Hyper Farming System v4** | Anbau in Stufen, Nachwachsen, Ernte, Qualität, Verfall, **Jahreszeit-Bedingungen**, Tabellen | **nur 5.7** | Ackerbau (Konzept), passt zu unseren Jahreszeiten. Wie alle Hyper-Pakete bringt es einen zweiten Unterbau mit (siehe hyper-pakete.md) → **Logik als Vorlage**, nicht einbauen | P1 |
| **Hyper Cave Building Toolkit v4** | Höhlenbau-Werkzeug | 5.7 | Höhlen (Konzept: Höhlen, Ruinen, Ressourcen) | P1 |
| **Hyper Lock and Lockpicking v4** | Schlösser und Schlossknacken | 5.7 | Truhen- und Türschlösser, Schleichen | P1 |
| **Pivot Manager Tool** | Editor-Werkzeug: Pivots von Meshes setzen | – | Falsche Pivots bei Drop-Meshes und Waffen (Tutorial `LFnDljqNgSA`: falscher Pivot → Waffe sitzt schief) | bei Bedarf |
| **Batch Rename Tool** | Editor-Werkzeug: viele Assets umbenennen | – | Lager-Sortierung (`Ash_*`-Namen) | bei Bedarf |

## 2. Hyper v4, jetzt lizenziert

Folgende Pakete besitzt S7even jetzt mit Studio License:

- Combat Framework, Attribute Manager, Building System, Actor Health System
- Character Previewer, Object Pooler
- Farming, Cave Building Toolkit, Lock and Lockpicking

**Was sich ändert:**
- Die Bewertung in [hyper-pakete.md](hyper-pakete.md) (Stand v2, „0 € kaufen“) hatte die **Lizenz** als Hindernis. Das fällt jetzt weg.
- Die **Architektur-Gründe** bleiben: Hyper bringt eigenes Inventar, eigene Attribute, eigene Bewegung und eigene Trace-Kanäle mit (Hyper braucht 1, 2 und 6–18, Ash belegt 1–9). Also **nicht** komplett einbauen.

**Was wir jetzt dürfen:**
- Logik nachlesen und als Vorlage nehmen.
- Einzelne Animationen, Meshes, Icons und Sounds übernehmen, über das Lager und mit Lizenz-Eintrag.

**Zu beachten:**
- Die Pakete laufen **nur unter 5.7**. Für 5.8 also im Lager öffnen und nur einzelne Assets migrieren.
- Auf den Produktseiten steht teils „Network Replicated: No“, während die Beschreibung von Replikation spricht. Deshalb vor jeder Übernahme selbst prüfen.
- Lohnende Ideen aus v2, siehe hyper-pakete.md: Stufen-Abbau bei Felsen, Baum fällt um, Fundament-Stelzen am Hang.
- **Object Pooler:** wiederverwendbare Actors statt ständigem Neu-Spawnen, zum Beispiel für Pfeile, Treffer-Effekte und Regen-Spritzer. Das ist eine Leistungs-Idee für Paket 7c (Bogen).

## 3. Für Ash nicht passend

| Paket | Grund |
|---|---|
| Asian Spirit Tree Temple, Feudal Japanese Village | anderer Stil (Asien); höchstens einzelne Natur-Teile |
| 1900s Industrial, Cold War Underground Bunker, Sci-fi Space Cargo Ship | falsche Epoche |
| Hyper Character Previewer v4 | ESRPG hat eine Charakter-Vorschau |
| Nwiro Integration Kit | gehört zu Leartes' KI-Umgebungswerkzeug Nwiro, nicht im Einsatz |

## 4. Nächste Schritte (Vorschlag)

1. ~~Lizenz „Studio License“ von Cosmos in `lager-lizenzen.md` eintragen~~ **Erledigt 06.10.** (Nachtrag am Ende von `lager-lizenzen.md`).
2. Den **Project Optimization Tool** im Lager installieren und auf eine Kopie loslassen. Danach die Leistungs-Liste aus Abgleich Teil 2 (§7) damit abarbeiten.
3. **Modular Save** in Paket 8 als Spike gegen ESRPG-Speichern testen, mit Schwerpunkt World Partition und gefällten Bäumen.
4. Sunken Ship, Dwarven Citadel und Frozen Norse erst einlösen, wenn ihr P1-Thema dran ist (Plattenplatz).
