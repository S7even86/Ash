# Nachtbericht 10.10.2026

## Kurz

- **Der PC ist um 04:33 abgestürzt** (Windows-Bluescreen, Fehlercode 0x18, kurz davor fiel der Grafiktreiber aus: „Failed to initialize
  NVML“). Neustart erst um 10:12. Ab 04:33 lief nichts mehr.
- Davor war der Unreal-Editor dreimal mit „Out of video memory“ beendet worden (Grafikspeicher konnte nicht angelegt werden), jeweils
  nach 6–8 Play-Läufen. Die Prüfrunde hat ihn jedes Mal selbst neu gestartet.
- Wahrscheinliche Ursache: viele Play-Läufe hintereinander **bei ausgeschaltetem Bildschirm und gesperrtem PC**; Editor-Neustarts per
  Prozess-Ende verschärfen das. Das Abbild liegt in `C:\WINDOWS\Minidump\101026-74765-01.dmp`.
- **Lehre:** keine langen unbeaufsichtigten Play-Ketten mehr bei ausgeschaltetem Bildschirm. Prüfrunden nur, wenn der Bildschirm an ist
  (oder in kleinen Häppchen mit Pausen).

## Was fertig ist (alles hochgeladen)

- Fragerunde Kern-Schleife zum Anklicken: https://claude.ai/artifact/LFAQdMtmnuSARpzFLST3y9 (18 Fragen zu Waffen/Pfeil, Wolf,
  Tod/Grab, Bauen/Speichern, Reihenfolge).
- Bauplan-Entwurf ESRPG ablösen Stufe 1+2: `docs/archiv/vor-umps/superpowers/plans/2026-10-10-esrpg-abloesen-stufe1-2.md`.
- Wochen-Checklisten 6/7/8/9/13 und die Fassung-2-Warteschlange mit Abschluss-Vermerk.
- Prüfrunden-Werkzeuge: `Tools/archiv-altes-ash/pruefrunde.sh` (alle Testgelände-Prüfungen, Fortsetzen mit `AB=`), `Tools/archiv-altes-ash/pruefrunde_kurz.py`
  (Zusammenfassung), `Tools/archiv-altes-ash/editor_neustart.ps1`, `Tools/load_testgelaende.py`, `Tools/archiv-altes-ash/anzeige_wach.ps1`.
- Neue Prüfungen (noch nicht gelaufen): `check_hammer_klick.py` (Hammer-Menü per Klick), `check_kiste_folge.py` (Kiste nach Werkbank,
  Lagerfeuer, Herstellen von Hand, Ring).

## Prüfrunde bis 04:33 (21 grün, 6 rot/ohne Urteil)

**Grün:** Fenster Teil 2, Menüs mit Karte, Zuklappen, Gegenstände bei beiden Spielern gleich, zweimal sterben, Berufe-Test, Crafting
(mischen, mischen_zuwenig, mehrstufig, nachlernen_tod, koop_merkliste, anzeige, behaelter_rezepte, reparatur_knopf_host,
reparatur_einzeln, reparatur_inv, reparatur, qualitaet, bauplan, auto, figur, station_xp).

**Rot – vermutlich Umgebung, nicht Spiel:**
- `check_windows` (Bildschirm-Koordinate „NaN“) und `check_menus` (Siegelbild 0 × 0, Zeitschritte): beide am Vorabend grün; bei
  ausgeschaltetem Bildschirm berechnet der Editor keine Fenster-Geometrie. → bei eingeschaltetem Bildschirm wiederholen.
- `check_crafting` reparatur_knopf, abbrechen: Editor-Absturz (Grafikspeicher) während der Prüfung. → wiederholen.

**Rot – Prüfung veraltet:** `check_test_tisch` findet den Beispieltisch nicht mehr unter seinem Namen (Testgelände umgebaut) →
Prüfung an den neuen Tisch anpassen.

**Nicht mehr gelaufen:** Crafting lernen/beruf/aufstieg, Wasser (17 Teile), Kampf, Bauen, Wetter, HUD, Temperatur, Banditen.

## Vorbereitet, noch nicht eingebaut (Code liegt bereit, nicht eingecheckt)

- Pausemenü „Gruppe · n von m“ mit der echten Spielerzahl der Welt (`add_menus.mjs`, `setup_menus.py`, `ash_ui_strings.csv`,
  `add_windows.mjs` AshBuild).
- Herstellen: keine Fehlermeldung „Accessed None“ beim Ändern der Menge ohne Station (`add_windows.mjs` CraftAmount).
- Tooltips/Rückfragen nicht mehr im 0,25-s-Takt umfärben (`add_windows.mjs` Sweep).

## Nicht gemacht

- Vorab-Test Gegenstands-BPs (Schritt D), Suche nach alter Schrift, HUD-Entlastung messen – der Absturz kam vorher.

## Vorschlag für heute

1. Bei eingeschaltetem Bildschirm (du am PC oder nur Bildschirm an): die drei vorbereiteten Änderungen einbauen und prüfen (~45 min),
   danach die neue Hammer- und Kisten-Prüfung (~20 min).
2. Rest der Prüfrunde in Häppchen (Wasser, Kampf, Bauen …), nicht in einem Zug.
3. Optional: das Bluescreen-Abbild mit einem Windows-Werkzeug auswerten lassen, falls der Absturz wieder auftritt (Grafiktreiber
   aktualisieren wäre dann der nächste Schritt – das entscheidest du).

## Nachtrag Vormittag (10:20–11:30, Bildschirm an)

- Vorbereitete Änderungen eingebaut und geprüft (`2de0aa410`): Pausemenü mit echter Spielerzahl, keine „Accessed None“ beim Mengen-Ändern
  ohne Station, Sweep ohne Tooltip-Umfärben. Unterwegs hat ein Teil-Lauf die Ladebildschirm-Funktion geleert (ESRPG-Ladebild kurz
  zurück) – sofort gefunden, behoben, Bauskript abgesichert.
- Neue Prüfungen grün: Hammer-Menü per Klick, Kiste nach Werkbank/Lagerfeuer/Hand/Ring (Kisten-Fehler nicht nachstellbar).
- Prüfrunde fertig (rund 90 Prüfungen bzw. Teile), mit Bildschirm an ohne einen einzigen Editor-Absturz:
  - **grün:** Fenster (2 Spieler), Menüs, Zuklappen, Gegenstände gleich, zweimal sterben, Berufe, Crafting 22/22, Wasser 17/17,
    Kampf-Ansicht/-Animationen/Rolle/Kampfecke/Übungsplatz, Bauen (Rückgabe, Bauteile), Lagerfeuer-Schaden, Lumen-Schalter,
    Meldungen, Schlafblende, Wetter (4), Ich-Sicht, Haltung, Haare, Temperatur, Banditen 18/19.
  - **schwankt (Zeitmessung):** `check_combat` (1 von 3 rot), Banditen-Ansturm (1 von 2 rot).
  - **Prüfung veraltet, Spiel in Ordnung:** Wasser Ausdauer/Nässe/Kälte (trockene Stelle lag nach dem Becken-Umbau im Wasser –
    korrigiert, jetzt grün), Banditen Verteilen (Testwand im Weg – Position verlegt, jetzt grün), Test-Tisch (Name), Überleben
    (alte Uhr-Anzeige), HUD-Hinweis (Objekt vor der Kiste), HUD-Gerüst (altes Inventar-Layout), Server-Testfunktion (entfernt).
  - **echter Befund:** Banditen-Bogenschütze schießt keinen Pfeil (0 in 14 s, auch an freier Stelle). Am 06.10. noch grün; seit 07.10.
    nutzen die Hand-Bögen die neue Klasse `BP_AshBow` – Verdacht, dass der KI-Bogen davon betroffen ist. Nächster Schritt: gezielt
    untersuchen.
