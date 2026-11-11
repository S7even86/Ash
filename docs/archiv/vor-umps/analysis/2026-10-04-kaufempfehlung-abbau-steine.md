# Kaufempfehlung Abbau-Steine (04.10.2026)

Auftrag S7even 04.10.: „Wir brauchen bessere Steine-Ressourcen. Such mal in Fab etc. danach.“

## Ausgangslage

- **Heute im Tal:** Stein-, Kupfer- und Eisen-Felsen sind ESRPG-Abbau-BPs (`BP_AshMine_*`, Kind von `BP_Mine_Iron`) mit realistischen Megascans-/Brushify-Meshes.
  - Kupfer und Eisen erkennt man nur an einer Farbtönung (`MI_Ash_Fels_Kupfer`, `MI_Ash_Fels_Eisen`).
  - Seit heute gibt es keine Low-Poly-Splitter beim Abbau mehr.
- **Schwäche:** Erz sieht aus wie eingefärbter Stein. Es gibt keine Erzadern, und beim Abbauen sieht man keinen stückweisen Fortschritt.
- **Frühere Analyse vom 01.10.** (Workflow wf_55b333ff): Fertige Abbau-Systeme bringen eigene Logik mit (eigenes Werkzeug, Chaos-Bruch nur auf dem Server, kein Speichern). Im Koop sieht dann oft nur der Host den Abbau-Fortschritt. Empfehlung war damals: Abbau-Stufen selbst auf ESRPG bauen und nur Meshes und Materialien kaufen.

## Optionen

| # | Paket | Preis (Fab, Persönlich bis Profi) | Gut | Schlecht | Passung ESRPG + Koop |
|---|---|---|---|---|---|
| 1 | **Everflame Studio – Mineable Rocks** ([Fab](https://www.fab.com/listings/101038e2-d130-48c1-b89d-40f4650d3706)) | ca. 39–129 € (Stand Recherche 04.10. vormittags, vor Kauf prüfen) | Einstellbares **Erzadern-Material** mit Mineral-Datentabelle, legt sich auch über eigene Felsen. 5 Felsen mit eigenen Texturen, Niagara-FX. | Nur 5 Meshes. Eigene Abbau-Logik und Spitzhacken brauchen wir nicht. | **Gut**, wenn wir nur das Material nutzen: auf unsere Megascans-Felsen legen, Logik bleibt ESRPG. Koop unkritisch, weil es nur Material ist. |
| 2 | **NV3D – Shatter Stone: Metal Ores Resource Pack** ([Fab](https://www.fab.com/listings/4decbbb9-12ea-4d40-be51-410440b93ad1)) | 26,41–79,28 € | Fertige Erz-Felsen in mehreren Sorten, Symbole, Geräusche, Respawn. 5,0 Sterne, Update Februar 2026, UE 5.4+. | Bruch über Chaos-Physik (Splitter, Server-Last). Die Reihe gibt es auch als „Low Poly“: **nur die realistische Variante** kommt infrage, vor dem Kauf Bilder und Polygonzahl prüfen. | **Mittel:** Meshes in unsere `BP_AshMine_*` setzen (wie heute), Chaos-Bruch nicht benutzen. |
| 3 | **Games by Hyper – Mineable Rocks v4** ([Hyper](https://gamesbyhyper.com/product/mineable-rocks/)) | eigener Shop | Sichtbarer stückweiser Abbau (hat S7even am 01.10. gefallen). | Laut Analyse vom 01.10.: Fortschritt im Koop nur beim Host, kein Speichern, eigenes Equipment und eigene Kollision. | **Schlecht** ohne Umbau. |
| 0 | **Ohne Kauf:** eigene Megascans (Quarry-, Iceland-, Nordic- und Moab-Sammlungen in der Fab-Bibliothek) + selbst gebautes Erzadern-Material | 0 € | Beliebig viele realistische Felsformen. Das Erzadern-Material ist eine Maske mit Metall-Glanz, etwa 1 Tag Arbeit. | Arbeitszeit, kein fertiger Look. | **Sehr gut**, alles bleibt ESRPG. |

## Empfehlung

1. **Zuerst ohne Kauf (Option 0):** Erzadern-Material für Kupfer und Eisen selbst bauen und auf die vorhandenen Felsen legen. Das ist der größte sichtbare Gewinn und kostet nichts.
2. **Wenn du kaufen willst: Everflame Mineable Rocks**, Persönliche Lizenz. Davon nutzen wir nur das Erzadern-Material und die 5 Felsen, nicht die Logik. Es spart den Material-Bau und sieht sofort nach Erz aus.
3. **Shatter Stone Metal Ores** nur, wenn wir mehr fertige Erz-Felsformen brauchen. Vorher die Realistisch-Variante in den Bildern prüfen.
4. **Hyper Mineable Rocks nicht kaufen** (Koop-Probleme, siehe 01.10.).

Stückweiser Abbau-Fortschritt (Felsen bröckeln in 4–6 Schritten) bauen wir selbst auf ESRPG (`HitMine`/`DestructMineStage`). Das gilt unabhängig vom Kauf.

**Vor jedem Kauf:** Lizenz für kommerzielle Nutzung prüfen, UE-5.8-Kompatibilität prüfen (Projekt erst in AshLager testen), danach in `docs/archiv/esrpg/esrpg-changes.md` und im Asset-Verzeichnis eintragen.
