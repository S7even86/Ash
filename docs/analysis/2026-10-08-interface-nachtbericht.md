# Interface-Kapitel (Paket 13) – Nachtbericht 08.10.2026

Für S7even, zum Lesen am Morgen. Stand 04:40, Arbeit beendet vor der Grenze 05:25. Auftrag vom Abend: das ganze Kapitel ohne Rückfragen zu Ende bauen, die Bilder (Hauptmenü,
Ladebilder, HUD-Siegel) einbauen, Abstürze selbst abfangen, spätestens nach fünf Stunden Echtzeit aufhören (Grenze 05:25).
Alles ist auf `phase0-fundament` committet, **nichts gepusht**, kein Tag gesetzt (beides machst du nach dem Ansehen).

## Ergebnis

| Task | Inhalt | Stand |
|---|---|---|
| 1 | Stil-Grundlage (Schriften, Farben, Pinsel, Symbole) | fertig (e9a5a3f92) |
| 2 | HUD-Gerüst, Umbauweg 0008 (Weg A), Tasten | fertig (84d5373db … 88eb44e33) |
| 3 | HUD „Hexer-Grundriss“ | fertig (40ad5c63c, c1d25bc88), dein Handtest hu1–hu14 ohne Anmerkungen |
| Bilder | HUD-Siegel A ersetzt das Medaillon; Siegel-Hauptmenübild + drei Ladebilder als Texturen | fertig (8e828a45e) |
| 4 | Inventar, Tagebuch, Karte, Herstellen | **fertig** (8bc716689, 639322907; Fix-Runden d67f8794b, 81f1b3e8e, eb74e3c40): 2-Spieler-Lauf und Englisch-Lauf bestanden, Review + Nachprüfung durch |
| 5 | Fertigkeiten, Dialog/Abstimmung, Handel, Setz-Hinweis, Hammer-Menü, Beute, Tod, Zauberbuch, Schlafen, Vision | **gebaut, teilweise verdrahtet** (8c7146586, 3a12211f5, 3d557e8b0; Fix-Runde 6189f2f66, b5558243c): alle 13 Fenster-Widgets stehen und sind geprüft (1 Spieler); K öffnet Fertigkeiten, Setz-Hinweis/Am-Boden/Hammer hängen im HUD; der Zauberbuch-Reiter im Inventar ist **nicht nachgewiesen** (letzter Prüflauf 04:32 scheitert genau dort), Dialog und Handel/Kiste nicht verdrahtet – Rest siehe „Offen“ |
| 6 | Hauptmenü mit Siegelbild, Figurwahl, Ladebildschirm, Pause, Einstellungen, Koop, Slice-Ende | **fertig mit Resten** (c638da626, f1c5b04aa, Fix-Runde f1735523b): 2-Spieler-Lauf der Widgets bestanden (56 Punkte), Tasten, Fehlerkasten, Figurwahl; Kartenstart siehe unten |

- **Handtest-Seite** (bitte durchklicken): https://claude.ai/artifact/Xxy1ikHe6T7MgbFBzULCLX – „Ash Testlauf Interface“, 62 Punkte
  in vier Abschnitten (HUD hu1–hu14, Fenster 1 fe1–fe16, Menüs me1–me14, Fenster 2 fz1–fz18). Quelle `docs/tests/week-13-interface-checkliste.md`.
- **Bilder** (1920×1080) in `docs/tests/bilder/interface/`: inventar, tagebuch, karte, herstellen-figur, herstellen-werkbank,
  fertigkeiten, zauberbuch, gefallen, handel, truhe, grab, dialog, dialog-abstimmung, vision, hammer-menue, hauptmenue, figurwahl,
  ladebildschirm, pause-host, einstellungen-spiel, koop, welt-eroeffnen, fehler, slice-ende (dazu die HUD-Bilder von gestern).
- **Gesamtreview** über alle 17 Interface-Commits: keine kritischen, sechs wichtige Befunde, alle entweder behoben oder unten geparkt
  (`.superpowers/sdd/2026-10-07-ash-interface-paket13/final-review.md`, mit Vertragstabelle für die Pakete 7e/8/9/10/12 und drei
  Prüfungen für den Freundes-Test).
- **Werkzeuge neu:** `Tools/archiv-altes-ash/README-ui-skripte.md` (Reihenfolge der Skripte, ONLYFN-Regel), `Tools/editor_restart.sh`,
  Play-Schloss in `run_check.sh`/`ui_shot.py`, `Tools/build_interface_testpage.py`, `Tools/archiv-altes-ash/unlazy_check_paket13.mjs`.
- **Nicht gefahren:** `check_menus.py --karte` (Start über `L_AshMainMenu`): der Kartenwechsel hätte bei ungespeicherten Paketen den „Save Content“-Dialog geöffnet und den Editor unbeaufsichtigt blockiert – siehe „Morgen zuerst“.
- **Editor:** lief die ganze Nacht ohne Absturz (ein Editor, bis 12 GB Grafikspeicher, drei Bauer gleichzeitig). Vier HUD-Siegel-/
  Menü-Texturen und alle Blueprints sind gespeichert; `DefaultEngine.ini` (Spielinstanz `BP_AshGameInstance`, Startkarte
  `L_AshMainMenu`) wirkt erst nach einem Editor-Neustart.

## Rulings

Entscheidungen, die ich ohne dich getroffen habe (alle mit Begründung im Ledger `.superpowers/sdd/2026-10-07-ash-interface-paket13/progress.md`):

1. **Kein eigener Git-Worktree** – der Editor hängt an G:\Game\Ash; Arbeit im geteilten Checkout, Commit je Task.
2. **Weg A für alle ESRPG-Fenster** (Entscheidung 0008): Kind-Klassen plus Umbau zur Laufzeit; kein ESRPG-Asset wurde geändert –
   selbst `MainMenuLevel` und `PlayerCharacterClasses` sitzen in der Kind-Klasse `BP_AshGameInstance` (nur die Config-Zeile steht in `docs/reference/esrpg-lehren.md`).
3. **Play-Regeln nach zwei Abstürzen:** höchstens 3 Play-Starts zu 2 Spielern je Editor-Sitzung und Task (Task 6 bekam einen vierten),
   Lumen während Prüfungen aus, nur ein Editor, keine Python-Geometrie-Aufrufe auf Welt-Widgets.
4. **Kompass-Quellen über Actor-Tags** (`AshFlag`, `AshGrave`/`AshGraveOf:<Name>`, `AshQuestTarget`) – Paket 7e/8/12 setzen nur die
   Tags (auch auf dem Client, Tags replizieren nicht).
5. **Dichte „Aus“ ohne eigene Taste** im Slice; Schnelltaste H bleibt ein Vorschlag an dich.
6. **Zustände vertikal** (ESRPG-Liste) bis Paket 14; XP-Meldung über die ESRPG-Ereignisliste.
7. **HUD-Siegel = Inhaltstausch** der Textur `T_AshUI_Medallion` (Konzept-Siegel A, auf den sichtbaren Kreis beschnitten, 216 px) –
   kein Blueprint-Umbau, jedes Fenster zeigt es automatisch.
8. **Hauptmenü-Hintergrund = Siegelbild** (dein Wort „das Siegelbild ersetzt das Talbild“) – kein Standbild vom Hang, keine Kamera.
9. **Editor-Neustart ohne Rückfrage** über `Tools/editor_restart.sh` (wurde nicht gebraucht).
10. **Tasks 5 und 6 parallel zu Task 4 im selben Editor** – sonst wäre Task 6 (Hauptmenü, Ladebilder) vor 05:25 nicht erreichbar gewesen.
    Schutz: Play-Schloss `Ash/Saved/ash_pie.lock`, feste Datei-Eigentümer je Task (`parallel-regeln.md`), gemeinsame Textdateien nur anhängen.
11. **Task 5 in zwei Phasen:** eigenständige Widgets sofort, Verdrahtung ins HUD erst nach dem Task-4-Commit.
12. **Task 4:** `DT_AshQuestInfo`-Soft-Prüfung geparkt mit Spaltenvertrag (Pfad `/Game/Ash/Quests/DT_AshQuestInfo`, Spalten `Gruppe`
    Hauptquest/Siedlung/Nebenquest, `Belohnung`, `Kennzeile`, Zeilenname = ESRPG-Quest-ID) → Paket 12 baut danach.
13. **Task 5:** Zauberbuch-Daten als String Table `ST_AshSpellInfo` (Schlüssel `<SpellID>.<Feld>`) statt Struktur-Tabelle – Python kann
    Struktur-Glieder nicht anlegen; Heilwerte aus den ESRPG-Tabellen (Mana 10, 5 s, 25 %).
14. **Task 6:** Zeile „Sprache“ fest auf Deutsch (kein Localization-Target; der Sprach-Setter kippte die Editor-Sprache und brach die
    Blueprint-DSL); Erklärtexte sagen ehrlich, welche Einstellung nur gespeichert wird; `L_AshMainMenu` ist eine Kopie von `Demo_Menu`,
    weil die ESRPG-Figurvorschau deren Kameras braucht; Einstellungsfenster eigenständig statt im Task-4-Rahmen (der Rahmen sendet ans
    HUD, das Hauptmenü hat keines).
15. **Gesamtreview Befund 1:** Netzrelevanz des Spielers `NetCullDistanceSquared` auf 5 km gesetzt, damit Mitspieler und Grab im
    Kompass/auf der Karte nicht ab 150 m verschwinden – **Nachweis mit zwei Spielern auf Distanz steht aus** (nicht im Freundes-Test
    überraschen lassen).
16. **Gesamtreview Befunde 2–4 geparkt:** Server→Client-Ereignisse (Vision, Abstimmung, Slice-Ende, Am-Boden) bekommen ihren Netzweg
    in Paket 7e/10/12 nach dem Muster `SleepFadeStart` (replizierter Wert + Serverzeit, HUD liest selbst); Overlay-Besitz
    (`SetCinematic` ein Bool) → Paket 14; Vertragstabelle aus `final-review.md` in Plan Teil 1/2 übernehmen → morgen.
17. **Gesamtreview startete vor den letzten Fix-Commits** (sonst nicht mehr vor 05:25 möglich); die Fix-Commits sind durch die
    Task-Nachprüfungen abgedeckt, Task 6 Fix-Runde und Task 5 Fix-Runde nur durch Bericht und Prüflauf.
18. **Kein Tag `week-13`** – setzt du nach dem Ansehen (oder ich morgen auf Zuruf).

## Offen

**Task 4 (Fenster 1)**
- `DT_AshQuestInfo`-Soft-Prüfung (Tagebuch-Gruppen, Kennzeile, Belohnung) → Paket 12 nach dem Spaltenvertrag.
- Weggelassen mit §20-Notizen: Kategoriereihe im Inventar (ESRPG hat keinen Filter), Sortieren/Wegwerfen (keine ESRPG-Funktion),
  linke Ausrüstungsplätze (ESRPG kennt sie nicht), Karten-Zoom per Rad nur von Hand prüfbar (fe9), eigene Marker, bekannte Orte nur zur
  Laufzeit (Speicherung mit dem Spieler-Spielstand nachziehen), Brennstoffleiste nur an/aus.
- Handtest: Ziehen Inventar → Truhe (fe16); Bilder Zauberbuch-Reiter/Lagerfeuer/Tooltip fehlen.
- Der Commit-Titel von 639322907 sagt „Prüfung PASSED“; richtig war: 2-Spieler-Hauptlauf bestanden, Englisch-Lauf nicht – seit Fix-Runde 1 beides bestanden.

**Task 5 (Fenster 2)**
- Verdrahtung, die noch fehlt (Details im Abschnitt „Fix-Runde 1“ von `task-5-report.md`): **Zauberbuch-Reiter im Inventar-Rahmen**
  (Prüfung findet die Liste nicht unter Reiter 2 – vermutlich entstehen die Rahmen erst beim ersten Öffnen des Inventars), Dialog-Restyle
  und Dialogkamera, ESRPG-Teile von Handel und Kiste in die Ash-Rahmen umhängen, Nachweis der Meldung „X schläft · 1 von n“ (gebaut, ungeprüft),
  2-Spieler-Lauf und echter K-Tastendruck.
- Review-Befunde, die noch offen sind: Entsättigung beim Tod wirkt nicht (Bild farbig; die Prüfung zählt jetzt nur den Aufbau),
  Aufwachpunkt über den eigenen `BPI_RespawnPoint` (Text „[Dorf]“ ist weg), Anzeigenamen aus `DT_Items` (Setz-Hinweis, `DescribeCondition`),
  Spalte `Ability` im Zauber-CSV („bekannt“ aus gelernter Fähigkeit), feste Prüfungen für `DescribeCondition`. Erledigt: Hammer-Menü nur
  Mausfelder, Vote merkt den Mauszeiger, Karte 520 px breit, Setz-Hinweis überschreibt äußere Werte nicht mehr.
- Bilder `bauen-setzen`, `am-boden`, `schlafen` fehlen; „GEFALLEN“ ohne Sperrung.
- Platzhalter füllen sich erst mit Paket 7e (Am-Boden), 9 (Fertigkeiten), 10 (Zauber, Vision), 12 (Quests, Abstimmung, NPC-Dialog, Händler).

**Task 6 (Menüs)**
- `check_menus.py --karte` nicht gefahren (Kartenwechsel); Kartenstart, Listen-Server und Beitritt sind nur von Hand geprüft, wenn du es machst.
- Tageslänge/Wetter/Sturm aus „Welt eröffnen“ werden gemerkt, erreichen `BP_AshWeatherManager` aber nicht; Weltname, Spielstand-Liste,
  Passwort fehlen; Gast-Figurwahl beim Beitreten fehlt; Meldung „… hat die Welt verlassen“ fehlt (Paket 15).
- Einstellungen: Schadenszahlen, Autospeichern, Wetter-Effekte/Bildschirmtropfen, Textgröße, Kompass, Zahlen, Hinweise, Untertitel werden
  nur gespeichert (Texte sagen das); Seiten Anzeige/Ton/Steuerung zeigen nur einen Hinweis.
- Slice-Ende erreicht den Gast nicht (`SliceEndStart` kein Multicast, Flags nicht repliziert) → Paket 12.
- 3D-Figurvorschau in der Figurwahl (P1), ESRPG-Abfragekasten in ESRPG-Schrift („JA“ statt „OK“), Fall „ohne Spielstand“ unbelegt.
- Commit-Fußzeilen der Bauer nennen „Claude Opus 5.5“ (Sitzungsregel der Bauer), nicht Fable 5.1.

**Gesamt**
- Vertragstabelle (15 Punkte) aus `final-review.md` in Plan Teil 1/2 übernehmen; dort stehen noch alte Pfade/Namen für
  `WBP_AshDowned`, `WBP_AshSkillsWindow`, `WBP_AshVisionText`, `WBP_AshVote`, `DT_AshQuestInfo`, Grab (`LastGraveActor` vs. Tags), Slice-Ende-Flags.
- Englische ESRPG-Texte in den Fenstern („Required Items:“, „Craft“, Suchfeld, Item-Namen) – Paket 14.
- Aufräumen nach dem Editor-Schluss: sieben nur gelesene ESRPG-Dateien und `E_AshFontRole`/`E_AshRestyleScope` per `git checkout --`
  zurücksetzen (Liste im Ledger, Gate G14); die übrigen ~50 geänderten ESRPG-Dateien im Arbeitsbaum stammen nicht aus dieser Nacht.

## Morgen zuerst

1. **Editor neu starten** (die Nacht hat ihn ~10 Stunden mit drei Bauern benutzt; danach gilt `DefaultEngine.ini`). Beim Start kein
   „Restore Packages“.
2. **Hauptmenü ansehen:** `L_AshMainMenu` öffnen und Play (Siegelbild, Band, ↑↓/Enter/E/Esc, Figurwahl mit zwei Kacheln, „Welt eröffnen“
   → Figurwahl → „Ins Tal“). Alternativ erst `bash Tools/run_check.sh "Tools/check_menus.py --karte" ASH-MENUS` fahren (lädt die Karte
   und danach L_AshTests zurück).
3. **Handtest-Seite** durchklicken (Link oben), am besten mit 2 Spielern auf `L_AshTests`; bei Problemen kurz aufschreiben.
4. Entscheiden, was von „Offen“ vor dem Freundes-Test (Paket 15) sein muss – mein Vorschlag: Task-5-Verdrahtung Dialog/Handel erst mit
   Paket 12, Entsättigung und Tod-Text sofort, Welt-Werte → Wettermanager sofort, Einstellungen-Wirkung mit Paket 14.
5. `git checkout --` der sieben ESRPG-Dateien (Gate G14), dann pushen und Tag `week-13`, wenn es dir gefällt.
