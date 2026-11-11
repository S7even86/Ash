# Brainstorming Wasser (04.10.2026) – Entscheidungen von S7even

Einstufung: architektonisch (Spec folgt unter `docs/superpowers/specs/`). Fluss-Optik gehört Session „Mapbau“, Spielwasser dieser Session.

| Thema | Entscheidung |
|---|---|
| Umfang im Slice | Schwimmen/Tauchen/Ertrinken · Trinken + Gefäß füllen · Kälte + Nässe · Angeln (alle vier) |
| Nässe-Wert | Jetzt im Wasser-System bauen (im Wasser sofort 100 % nass, trocknet am Feuer und mit der Zeit). Regen hängt sich später (Wetter Schritt 4) an denselben Wert |
| Trinkwasser | Im Slice alles sicher. Die Wasserquelle merkt sich aber schon ihre Qualität, damit „verdorbenes Wasser“ später andocken kann |
| Krug | Einzeln füllen (eine Aktion = ein Krug, kurze Animation), leerer Krug kommt nach dem Trinken zurück. Items: `Component_Jar` → `Usable_WaterJar` |
| Schwimmen | Ausdauer zählt: Schwimmen kostet langsam Ausdauer, schnelles Schwimmen mehr; bei 0 sinkt man und verliert Luft. Tauchen = ESRPG-Sauerstoff |
| Strömung | Keine |
| Kälte/Nässe-Stärke | Spürbar, aber fair: im Wasser kühlt man deutlich schneller aus (Sommer harmlos, Winter nach 1–2 min gefährlich); danach einige Minuten nass; Feuer trocknet schnell |
| Angeln | ESRPG-Angeln an 3–4 festen Plätzen (Fluss + Teich), Ringe auf dem Wasser, vorhandene Beutelisten |
| Spielwasser-Technik | **Blueprint als Volume** (`BP_AshWaterVolume`, Physics Volume mit Water Volume + Daten Typ/Qualität/trinkbar) – fest. Fluss: Ansatz C (viele kleine Volumes per Werkzeug entlang der Flusslinie), **erst nach Freigabe durch Prüf-Agent**, dann Teststrecke 100 m mit Kurve; Rückfall A (von Hand). Teich: ein Volume von Hand |

Offen: Gutachten zu Ansatz C (läuft), Entwarnung P6 für Schreibläufe in Ash, Design-Abschnitte und Spec.

## Design-Teile 1–3: von S7even bestätigt (04.10.)
Bausteine (Volume, Schwimm-Ausdauer, Trinken/Füllen, Nässe, Angelplätze), Startwerte (Trinken 2 s / Durst −25 %, Füllen 1 Krug je 2 s, Nässe Waten 50 % / Schwimmen 100 %, Trocknen 6 min bzw. 1 min am Feuer, nass = Isolation bis −50 %, Wasser 16 °C Sommer / 3 °C Winter mit 3-fachem Austausch, Schwimmen −2 Ausdauer/s, schnell −6/s, bei 0 sinken + Luftverlust), Ordner `Ash/Systems/Water`, Reihenfolge Teich → Teststrecke → Fluss → Trinken → Nässe → Ausdauer → Angeln.

## Gutachten Ansatz C (Prüf-Agent, 04.10.): FREIGABE MIT AUFLAGEN
1. **Ein Blueprint kann nicht von PhysicsVolume erben** (`ABrush` ist NotBlueprintable, Projekt hat kein C++-Modul; auch ESRPG nutzt ein natives PhysicsVolume). Varianten: **C1** natives PhysicsVolume + Daten als Tags; **C2** `BP_AshWaterVolume` als Actor-BP mit Box (Daten, Trinken, Wasserfläche) plus je ein natives PhysicsVolume, vom Werkzeug gepaart und vom Prüfskript 1:1 erzwungen. Entscheidung S7even offen.
2. Volumes nur im Editor per `spawn_actor_from_class(unreal.PhysicsVolume)` + Scale erzeugen (Muster `Tools/archiv-altes-ash/setup_new_valley_basics.py:42-45`), nicht zur Laufzeit.
3. Flusslinie aus der sichtbaren Spline lesen (`get_water_spline()`, `get_river_width_at_spline_input_key`; Muster `Tools/archiv-altes-ash/place_reeds.py:110-116`, `setup_valley_river.py`), nicht aus `river_points.json` (bis 6 m Abweichung).
4. Geometrie: Segmente ≤ 20 m, ≥ 3 m Überlappung, Breite ≤ sichtbare Wasserbreite (20 m), Boxen ums Gefälle neigen, gleiche Priority; Lücken schalten auf Falling. Schwimmen beginnt bei ca. 0,9 m Wassertiefe (Kapselmitte im Volume).
5. ESRPG braucht zusätzlich eine **Fläche vom Objekttyp „Water“** (Sauerstoff/BreathPoint-Trace, Splash, Wasser-Schritte); das Volume allein liefert nur Schwimmen. Teich `Ash_Teich` ist schon `BP_WaterPlane`, am Fluss fehlt die Fläche. Unterwasser-Optik = eigenes PostProcessVolume.
6. World Partition: `is_spatially_loaded=False`. Fluss 2.923 m → ca. 150 Volumes bei 20 m. Kosten gering, Volumes replizieren nicht.
7. Water-Plugin direkt ist kein Ersatz (kein bWaterVolume). Alternative A scheitert am Fluss (8,5 m Gefälle + S-Kurve), bleibt nur für den Teich.
Risiken Teststrecke: Sauerstoff/Splash ohne Water-Fläche (hoch); Fläche mit Visibility=Block stört Boden-Traces/Interaktion (mittel); Bausystem wertet Volume als Hindernis (mittel); Banditen-KI im Wasser (mittel); Ufer-Umschalttiefe (mittel); Unterwasser-Kamera (mittel); Nähte, Mehrspieler, Laden im Wasser (niedrig).
Ungeprüft: ESRPG-Graphen nur über Strings gelesen; Python-Name von bWaterVolume; Reaktion von Bausystem/Projektilen/KI.
