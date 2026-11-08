# Entwurf: Roadmap zum spielbaren Stand auf UMPS

Datum: 2026-11-05 · **Fassung 4 (Endfassung)**: Fassung 1 Hauptagent, Fassung 2 unabhängige Gegenprüfung, Fassung 3 gemeinsam abgestimmt, Fassung 4 nach strenger Schlusskritik (17 Befunde, alle eingearbeitet, siehe „Prüfverlauf“), danach angepasst an S7evens Vorgabe „Freund erst beim Gleichstand“ · Bezug: [Entscheidung 0010](../../decisions/0010-arbeitsweise-kapitel.md), [0011](../../decisions/0011-umps-als-grundlage.md), [Entwurf Umzug](2026-11-04-umps-umzug-design.md), [Entwurf Testkarte und Tester-Karte](2026-11-05-testkarte-und-testerkarte-design.md), [Plan U3](../plans/2026-11-05-u3-umrechnung.md), [U3b-Schritte](../plans/2026-11-05-u3b-bauen-schritte.md), [Plan U4](../plans/2026-11-05-u4-fenster.md), [U4a-Schritte](../plans/2026-11-05-u4a-schritte.md), [U4b-Schritte](../plans/2026-11-05-u4b-schritte.md), [Plan U5](../plans/2026-11-05-u5-figur.md), [Plan U6](../plans/2026-11-05-u6-ash-eigenes.md), [U6a-Schritte](../plans/2026-11-05-u6a-schritte.md), [Plan Tester-Build](../plans/2026-11-05-tester-build.md), [Entwurf Schaden](2026-11-02-schaden-eine-stelle-design.md), [STAND-Sichtung](../../analysis/2026-11-05-stand-sichtung-umzug.md), [Rohstoff-Vergleich](../../analysis/2026-11-05-u3a-rohstoffe-vergleich.md), [Bericht U3a](../../analysis/2026-11-05-umps-u3a-bericht.md), [Slice-Entwurf v2](2026-09-28-ash-slice-v2-design.md)

Begriffe: **U1 bis U6** = Umzugs-Kapitel (U3a Gegenstände, U3b Bauen, U4a Spiel-Fenster, U4b Menüs, U5 Figur, U6a Welt und Tiere, U6b Fortschritt und Waffen). **Arbeitstag (T)** = 8 Stunden Bauzeit, wie im Plan U6. **Kalendertag** = mit Handtests und Terminen. **Tester-Karte** = `L_AshWorld` (dort wird gespielt). **Testkarte** = `L_AshTests` (seit f18cc83 eine leere 2-km-Insel mit Prüfplätzen).

## Ziel
So schnell wie möglich ein **spielbarer Stand** in `H:\ASH`, zuerst intern (zwei Fenster, Paket allein), dann die volle Ash-Spielschleife, dann Gleichstand mit dem Tester-Build vom 03.11., danach weiter zum Slice.

## Vorgaben von S7even
- Wenige Baustellen, jedes Kapitel ganz fertig (0010, Entwurf Umzug).
- Wenig Arbeit, viel Nutzen: Was UMPS gut genug kann, bleibt.
- UMPS liefert Technik, Ash das Aussehen. Keine Paketspuren im Projekt (0011).
- Tester bleiben bis zum Gleichstand auf dem Build vom 03.11.
- **Mit dem Freund wird erst getestet, wenn der Gleichstand mit dem alten Ash erreicht ist (S7even 05.11. nachmittags).** M0 und M1 sind deshalb innere Meilensteine ohne Freund und ohne Weitergabe. Diese Vorgabe geht allen Stellen weiter unten vor, die noch einen Freundestest vor M2 nennen.
- Kein Geld für Steam: Spacewar (Test-App 480), Weitergabe über Download-Link (05.11.).
- Der Ash-Nahkampf kommt in U6, vor dem Gleichstand (entschieden 05.11.).
- Gegner und Tiere erscheinen nur in Spielernähe (CLAUDE.md).

## Lösung

### 1. Drei Meilensteine statt einem
| Meilenstein | Heißt | Messlatte (Prüfliste mit festem Ablauf, Protokolle beider Rechner sammeln) |
|---|---|---|
| **M0 „Koop spielbar“** (intern) | UMPS-Schleife mit Ash-Gegenständen auf der Tester-Karte; Steam eingerichtet, Paket gebaut | Koop mit zwei Fenstern im Editor und Prüfung im Paket allein; Steam-Beitritt nur, falls ein zweiter Rechner mit zweitem Konto da ist. Fester Ablauf je 20 Minuten: Bäume fällen, Steine sammeln, an der Werkbank ein Werkzeug herstellen, Timber Wall setzen, essen und trinken, gegen Wildschwein kämpfen, speichern, beenden, laden. Kein Absturz, Bildrate bei beiden mindestens 30, keine Paketspuren auf dem Bildschirm. |
| **M1 „Ash-Schleife“** (intern) | wie M0, dazu Ash-Spiel-Fenster (U4a), Ash-Menüs (U4b), Ash-Bauen und Ash-Quellen | Handtest mit zwei Fenstern im Editor, kein neues Paket. Wie M0, dazu: Haus aus Ash-Einzelteilen mit Fahne; jeder Gegenstand im Spiel und auf den Karten hat Quelle und Nutzen (`sinn_pruefung.py`, Ausnahmen ausdrücklich gelistet, Abschnitt 9); Gegner erscheinen nur in Spielernähe und verschwinden wieder. |
| **M2 „Gleichstand“** | erster Test mit dem Freund über Steam, danach Tester-Build für alle | Tester-Prüfliste aus dem Plan Tester-Build. Ash-Fenster, Ash-Figur, Ash-Nahkampf. |

**Folge der Vorgabe „Freund erst beim Gleichstand“:** Der echte Steam-Beitritt bleibt bis M2 ungeprüft, außer es gibt einen zweiten Rechner mit zweitem Steam-Konto. Darum bleibt die Steam-Einrichtung trotzdem in M0: Sie wird ohnehin für U4b gebraucht, Kochfehler zeigen sich früh, und beim Gleichstand liegt nur noch der Beitritt selbst als Risiko offen. Scheitert er bei M2, gilt der Rückfall in Abschnitt 8. Gespart werden zwei Freundestermine, ein Paket bei M1 (rund 1 T) und das Herunterladen für den Freund.

UMPS-Spiel-Fenster sind nur in M0 **erlaubt**, ab U4a (direkt nach M0, S7even 05.11.) gelten die Ash-Spiel-Fenster. UMPS-Menüs sind nur in M0 **erlaubt**, ab U4b (direkt nach U4a, S7even 05.11.) gelten die Ash-Menüs. UMPS-Figur und UMPS-Nahkampf sind in M0 und M1 **erlaubt**. UMPS-Temperatur darf laufen; UMPS-Giftzone und Sicherheitszone kommen beim Aufräumen der Tester-Karte raus.

### 2. Die tragenden Befunde
1. **UMPS ist schon spielbar.** Bewegung, Kampf, Fällen, Koop im Editor, Speichern, Farming laufen (0011). U3a hat die UMPS-Rohstoffe auf Ash-Namen umgestellt (STAND, Eintrag U3a). Darum ist M0 ohne U3b und U6a erreichbar.
2. **Die Herstell-Kette hat Lücken.** Die Liste „ohne UMPS-Gegenstück“ hat 43 Zeilen. 13 lassen sich herstellen, rund 18 bekommen in U6a (ohne Ställe) eine Quelle, 7 braucht kein Rezept. Ohne Quelle bleiben: blaue Blumen, rote Blumen, Sand, **Wolle** (nur vom Schaf, das zu den Ställen gehört, `Tools/ash_tables/u6a_welt.csv:207`, `:217`) und **Ei** (Huhn-Beute ohne Ei, `u6a_welt.csv:69`). Für M1 müssen diese fünf eine Quelle bekommen oder als Ausnahme gelistet sein.
3. **Steam-Koop lief noch nie, weder mit UMPS noch im alten Ash mit dem Freund.** In `H:\ASH` fehlen Steam-Plugin, Netztreiber, und die Spiel-Instanz nimmt keine Einladungen an. Die Einrichtung hatte bisher keinen Besitzer (Plan U6 → U5, Plan U5 → Build). M0 übernimmt sie.
4. **Die Steam-Probe ist schon der schnellste spielbare Stand.** Der Entwurf Testkarte empfiehlt das Gerüst der Tester-Karte ohnehin „jetzt“ (rund 4,5 h, Frage 2 dort). Probe und Gerüst zusammen ergeben M0. Ein eigener Probe-Build entfällt.
5. **U4 (Fenster) und U5 (Figur) sind Aussehen.** Für den Gleichstand nötig, für M0 und M1 nicht. **S7even 05.11. abends: U4a trotzdem direkt nach M0.** Der Freund testet erst bei M2, M1 muss also nicht früh kommen; jeder Handtest läuft ab dann im Ash-Aussehen, und fehlende Datenfelder für die Fenster fallen auf, bevor U3b und U6a Hunderte Zeilen anlegen. Preis: M1 rund 4,5 T später, M2 unverändert.
6. **U6b ist mit rund 74 h das größte Stück** (davon 28 h Ash-Nahkampf). Nichts davon braucht M0 oder M1.
7. **Engpass sind die Handtests, nicht das Bauen.** U1 war auf 2–3 T geschätzt und dauerte rund 4 Stunden. Offen sind heute noch der U3a-Handtest, 10 Morgenfragen und 99 Urteile auf der Vergleichsseite. Darum stehen unten Bau- und Kalendertage getrennt.
8. **Ein Teil der Build-Arbeit ist getan:** Startkarte, Kartenwahl, Ladebilder, geleerte Paket-Texte in 7 Fenstern, Startbild, Programmsymbol (H:\ASH 1875013, 6ebe5dc, eaffe8c, 817ce68).

### 3. Abhängigkeiten (Weg E)
```
U3a abgeschlossen
   │
   ▼
M0: Tester-Karte Gerüst (Landschaftsdaten → aufräumen → eintragen) + Steam + Paket (Prüfung allein, kein Freund)
   │
   ▼
U4a Spiel-Fenster (S7even 05.11.: direkt nach M0)
   │
   ▼
U4b Menüs (S7even 05.11.: direkt nach U4a)
   │
   ├──► U3b Teil 1 (Hausteile mit Gegenstück, Fahne, Platzierbares)
   │        │
   ├──► U6a ohne Ställe (Quellen, Brennstoff, Werkzeug-Anpassungen)      [U3b Teil 1 und U6a fachlich unabhängig,
   │        │                                                            im Editor nacheinander]
   │        ▼
   └──► Tester-Karte füllen + Erscheinen in Spielernähe ──► M1
                                                           │
U3b Teil 2 (Sonderformen) ◄────────────────────────────────┘
   ▼
U4b (braucht U4a und Steam aus M0) ──► U5
U3b + U4a ──► Ställe (Zäune, Kisten, Kisten-Fenster) in U6b
U4a ──► Verderben, Baupläne (Anzeige, graue Rezepte) in U6b
Schadens-Tabelle ──► Ash-Nahkampf ──► Waffenwerte und Schleifstein
U5 + U6b + Nahkampf ──► M2
```

### 4. Wege mit Für und Wider
**Weg A – Gleichstand zuerst (bisheriger Plan):** U3b → U4a → U4b → U5 → U6a → U6b → Build.
- Für: ein Build, keine Zwischenstände.
- Wider: Steam erst in U4b (rund Tag 11–14) nebenbei geprüft; spielbar über Steam erst nach rund 31 T. Herstell-Kette bleibt wochenlang offen.

**Weg B – Spielschleife zuerst:** Steam-Probe → U3b → U6a → Tester-Karte → M1 → U4 → U5 → U6b → M2.
- Für: Ash-Schleife nach rund 10 T. Wider: Probe und M1 sind zwei Builds und zwei Freundestermine; spielbar erst bei M1.

**Weg C – Aussehen zuerst:** U4/U5 vor U3b/U6a. Fenster ohne Inhalte schlecht prüfbar, kein Spielen. Verworfen.

**Weg D – wie B, U3b geteilt:** Sonderformen (61 Teile) nach M1. Ein Handtest mehr, Häuser in M1 schlichter.

**Weg E – D mit M0 (Empfehlung):** Steam-Probe und Gerüst der Tester-Karte werden M0.
- Für: intern spielbar nach rund 3 T, Paket und Steam-Einrichtung früh geprüft. Ein Build weniger als B/D, der Freund testet erst beim Gleichstand (Vorgabe S7even). Steam hat einen Besitzer, bevor U4b ihn braucht. Jedes spätere Kapitel wird im echten Spiel geprüft.
- Wider: M0 ist noch UMPS-Inhalt mit Ash-Namen; Häuser nur aus der Timber Wall. Ohne zweiten Rechner bleibt der Steam-Beitritt bis M2 ungeprüft.
- **Änderung S7even 05.11. abends:** U4a Spiel-Fenster kommt direkt nach M0, vor U3b Teil 1 (Begründung Befund 5). Danach sofort U4b Menüs (S7even 05.11. nachts: „nach den Spielfenstern Menü“).

### 5. Reihenfolge (Weg E)
| Schritt | Inhalt | Bau | Ende / Prüfung |
|---|---|---|---|
| 0 | **U3a abschließen:** Handtest-Reste, Nachprüfungen, Urteile Vergleichsseite | 0,5 T | U3a-Handtest bestanden |
| 1 | **M0 Koop spielbar:** Testkarten-Aufgaben t2 Landschaftsdaten aus dem Paketordner verschieben (1 h), t4 Tester-Karte aufräumen, Giftzone und Sicherheitszone raus, vier Startpunkte, Startkiste (2 h), t5 Tester-Karte eintragen in Kartenliste, Startkarte und 7 Blueprints (1 h); Plan Tester-Build t1 Kartenliste (0,5 h), t2 Paketspuren vollständig (4 h), t3 Steam und Koop (4 h), Development-Einstellung (1,5 h), Packen (3 h), Prüfung im Paket allein (1,5 h); Testkarten-Aufgabe t7 Handtest beider Karten (1 h); Sinn-Regel: Spawner, Händler und Rezepte auf Ash-Gegenstände beschränken, Testkarte und Tester-Karte nur mit „ok“-Gegenständen (3 h, Abschnitt 9). Kein Freundestest. | 3 T (≈ 22,5 h) | Prüfliste M0 mit zwei Fenstern im Editor und Prüfung im Paket allein (`-nosteam`, beweist Paket, Kochen und Spuren). Steam-Beitritt nur, wenn ein zweiter Rechner mit zweitem Konto da ist; sonst bleibt er bis M2 offen. |
| 2 | **U4a Spiel-Fenster** (S7even 05.11.: direkt nach M0; Lebensanzeige nach HUD-Vorgabe §1a) | 4–5 T (+1 T bei „neuen Klassen“) | Handtest |
| 3 | **U4b Menüs** (S7even 05.11.: direkt nach U4a; Steam aus M0 eingerichtet) | 2–3 T | Handtest; Steam-Beitritt nur mit zweitem Rechner, sonst in M2 |
| 4 | **U3b Teil 1 Bauen:** Schritte 1–6, 8, 9 (Hausteile mit UMPS-Gegenstück, Aufwerten, Rückgabe, 74 Platzierbare samt Fahne und Stationsmodellen). House Forge vorher frisch nach `H:/ASH_Sicherung`. | 2–2,5 T (vorläufig, aus den Schrittzeiten nachrechnen) | Handtest mit zwei Spielern |
| 5 | **U6a ohne Ställe:** Holzgruppen, Stein-, Kupfer- und Eisenfels, Tierbeute mit Ei beim Huhn, Sammelpflanzen, Quellen für blaue und rote Blumen und Sand; Ash-Hölzer, Holzkohle, Stroh als Brennstoff; die drei Werkzeug-Anpassungen (aus U5 hierher verschoben). Wolle: siehe Frage 4. | 2,5 T (≈ 20 h) | Skript-Prüfung Quellen; Handtest mit zwei Spielern |
| 6 | **Tester-Karte füllen:** t6 Ash-Beute, Pflanzen, Tiere, Gegner-Spawner (3 h). Neu: Erscheinen und Verschwinden in Spielernähe für UMPS-Tiere und -Gegner (UMPS-Tiere verschwinden nie, `u6a-schritte.md:281`; Aufwand unbelegt, 2–4 h, im Editor messen) | 1 T | Handtest der Tester-Karte |
| 7 | **M1 Ash-Schleife (intern):** Prüfliste M1 mit zwei Fenstern im Editor auf der Tester-Karte, kein neues Paket | 0,25 T | Prüfliste M1 |
| 8 | **U3b Teil 2 Sonderformen** (Schritt 7, 61 Teile) | 1–1,5 T | eigener Handtest |
| 9 | **U5 Figur** (Ich-Sicht zurückgestellt, Werkzeug-Anpassungen schon in Schritt 5) | 3 T (≈ 24 h) | Handtest mit Nahbild |
| 10 | **U6b Tiefe:** Verderben, Baupläne, Stationsstufen, Pfeilarten, Ställe mit Holzstall, Trog und Schaf; vollständige Testkarte | 5,5 T | Handtest |
| 11 | **Schaden, Ash-Nahkampf, Waffenwerte:** zuerst die eine Schadens-Tabelle nach Entwurf Schaden (auf UMPS-Schaden umgerechnet), dann Kombo, Block, Parade, Taumeln mit Kamerastoß, Lauf- und Schleich-Angriff, Hinrichtung, dann Waffenwerte in diese Tabelle und Schleifstein | 5–5,5 T | eigener Handtest |
| 12 | **M2 Gleichstand-Build:** Spuren-Suche, Packen, Prüfung allein, **erster Test mit dem Freund über Steam**, danach Weitergabe an alle Tester | 1,5–2 T | Freundestest nach Prüfliste M0/M1, dann Tester-Prüfliste. Scheitert Steam: Abschnitt 8 |

**Bautage:** M0 nach **rund 3,5 T**, M1 nach **rund 16,5 T** (seit U4a und U4b vor M1; vorher 14 T, davor 9,5 T), M2 nach **rund 31,5–36,5 T**. (Entwurf Umzug schätzte 16–24 T; seither sind die Pläne genauer, Nahkampf und Schaden kamen dazu. Gemessen an U1 und U3a kann es deutlich schneller gehen.)

**Kalendertage (grob, nur gültig mit Handtest am selben oder nächsten Tag):** M0 in rund 1 Woche, M1 in rund 3 Wochen, M2 in rund 8–10 Wochen. Jeder Handtest, der länger als einen Tag liegt, schiebt alles um diese Zeit (0010: kein Bau-Kapitel ohne Handtest des vorigen).

### 6. Nach dem Gleichstand (Phase 2 neu sortiert)
Von den 177 STAND-Punkten sind 74 hinfällig, 54 ziehen in U-Kapitel, 34 werden eigene Kapitel, 4 bleiben Tester-Fehler im alten Ash, 11 sind unsicher (STAND-Sichtung). Danach nach Abhängigkeit des Slice (Schaden ist schon in Schritt 11):
1. **Gegner und Wildtiere:** Banditen (3 Arten) und Wolf auf UMPS-KI (`BP_AIBase`), Bär, Hirsch.
2. **Zustände:** Temperatur aus Kleidung, Wetter und Feuer, Ausdauer und Müdigkeit (Slice-Paket 6).
3. **Fertigkeiten durch Nutzung** (Paket 9) aus dem UMPS-Fertigkeitsbaum umgebaut.
4. **Weltzustand, Siegel, Mana** (Paket 10).
5. **Ruine, Skelett-Wache, General** (Paket 11).
6. **Questkette, Dialoge, NPCs** (Paket 12) aus UMPS-Missionen und -Dialogen umgebaut.
7. **Tal**, **Wetter-Feinschliff**, **Politur** (Bildrate 60), **Freundes-Test** (Pakete 14–15).
Werkzeuge Teil 2, Wasser, Schild, Kirschholz: nach Bedarf, nicht auf dem Weg zum Slice. **Klettern und Überspringen** gehört seit 08.11. auf den Weg zum Slice (S7even), nach den Zuständen und vor Ruine und Tal (ROADMAP S3).

### 7. Regeln, damit es schnell bleibt
- **Handtest am selben oder nächsten Tag**, höchstens 10 Punkte je Seite, Koop-Punkte mit zwei Spielern.
- **Freundestermin für M2 früh festlegen.** Vorher wird nicht mit dem Freund getestet. Zwei Fenster mit demselben Steam-Konto treten sich nicht bei.
- **Play-Prüfungen in kleinen Stücken**, nie bei ausgeschaltetem Bildschirm (Bluescreen 0x18 auf S7evens Rechner, der auch Wirt ist).
- **Vorbereitung parallel ohne Editor.** Als Erstes: Schrittliste U6a ohne Ställe und ohne U4/U5-Voraussetzung, Plan U5 ohne Werkzeug-Anpassungen und ohne Steam, Plan Tester-Build auf `L_AshWorld` statt `L_AshTests`, Entwurf Testkarte auf den Stand der leeren Insel (f18cc83).
- **Kein neues Thema vor M1.** Neue Wünsche nach `brainstorming/`.
- **Altes Ash eingefroren**, nur Fehler, die Testern im Weg sind.
- **Spielstände aus M0 und M1 sind Wegwerf-Stände.** Beim M2-Build erfährt der Freund die Download-Größe (8–13 GB) vorher.
- **Fremd-Ordner sichern:** Vendor-Ordner und `BaseAssets` liegen nicht im Git, jeder neue bekommt sofort eine frische Sicherung in `H:/ASH_Sicherung`. Git-LFS ist kein Engpass (s7games 1,18 GB bei 10 GiB, [LFS-Grenze](../../analysis/2026-11-05-lfs-grenze.md)).

### 8. Rückfall, wenn Steam-Koop scheitert
0011 kippt dadurch nicht: Steam-Koop war auch im alten Ash nie mit dem Freund geprüft. Der Netz-Weg in UMPS ist aber ein anderer (Lobby mit Sitzungsknoten der Engine, Spiel-Instanz nicht von `AdvancedFriendsGameInstance`). Reihenfolge:
1. Fehler an der UMPS-Lobby suchen: Präsenz an, nicht LAN, `?listen`.
2. Netztreiber für die Spiel-Verbindung von SteamSockets auf den IP-Treiber stellen, Sitzung weiter über Steam (Ausweichtreiber ist angelegt). Braucht übers Internet eine Portfreigabe beim Wirt.
3. Notweg ohne Portfreigabe: virtuelles Netz (zum Beispiel Tailscale oder Radmin VPN) und Beitritt über dessen Adresse. Installieren müssen S7even und der Freund selbst.

### 9. Sinn-Regel für Gegenstände (S7even 05.11.)
**Regel:** Ein Gegenstand kommt erst ins Spiel und auf eine Karte (auch die Testkarte), wenn er **eine Quelle** hat (man bekommt ihn: Welt, Tier, Rezept mit erreichbaren Zutaten, Händler, Start) **und einen Nutzen** (er wird für etwas gebraucht: Zutat, Werkzeug, Waffe, Kleidung, Essen, Bauteil, Brennstoff, Munition). Die Prüfung hängt immer am einzelnen Gegenstand oder Rezept: Wer einen Gegenstand oder ein Rezept anlegt, ändert oder verschiebt, lässt `python Tools/ash_tables/sinn_pruefung.py` laufen. Ein Kapitel ist erst fertig, wenn seine Gegenstände dort „ok“ sind. Was nicht „ok“ ist, wird nicht gestreut, nicht verkauft, nicht in Kisten oder auf Karten gelegt, bis das Kapitel kommt, das Quelle oder Nutzen bringt.

**Prüfung heute (05.11., Soll-Stand U3a, [Liste](../../../Tools/ash_tables/sinn_pruefung.csv)):** 590 Zeilen in `DT_ItemData`, davon 152 noch UMPS-Zeilen.
| Urteil | Ash | UMPS-Rest | Was folgt |
|---|---|---|---|
| ok | 304 | 95 | UMPS-Reste mit Quelle (AK47, M4, Munition, Nachtsicht, Selbstschussanlage, Nägel, Schrott, Garagentore …) kommen über Spawner, Händler und Rezepte ins Spiel. **Neu in Schritt 1:** Spawner, Händler und Rezepte auf Ash-Gegenstände beschränken (rund 3 h). UMPS-Bauteile gehen mit U3b. Zeilen, die U3a als Vorlage braucht (z. B. `Apple`, `BlackJacket`), bleiben ohne Quelle stehen. |
| prüfen | 44 | 15 | Quelle nur geplant (U6a g1/g2, Ställe g8) oder nur aus einem Blueprint gelesen. Wird mit U6a „ok“, sonst bis dahin nicht streuen. |
| ohne Quelle | 61 | 36 | Ash: 46 Kleidungsstücke (Kette, Paladin, Schurke, Gold, Leder …), Fundwaffen (`Ash_Sword`, `_Legend`, `_Rapier`, `Ash_Bow_Legend`, Knochenkeulen, Knochenarmbrust), Kette Sand → Glas → Krug, Blumen, `Ash_Fish_Orange`. Bleiben aus dem Spiel, bis Gegner, Truhen (nach M2) oder ein Rezept die Quelle bringen. |
| ohne Nutzen | 18 | 5 | Pfeile Feuerstein, Eisen, Stahl (Pfeilarten U6b), fünf Ash-Samen und Gießkanne (Ash-Anbau hat kein Kapitel vor M2), Bienenwachs, Feder, Harz, Eisenhut, Schlüssel, Dietrich, Metallschloss, Reparatur-Set, Schlafrolle (setzt U3b). |
| weder noch | 11 | 1 | Altes Wissen, Buch des Wissens, Münzen, Dünger, Brennstoff, Gold-Barren, Gold-Platte, Palmblatt, Siegelkette, Schwefel, Wurmköder. Raus aus dem Spiel. |

Grenzen des Skripts: Stationen werden nicht mitgeprüft; Nennungen in Blueprints sind nur Hinweise (Spalte nennt die Dateien); Testkisten zählen nicht als Quelle. Zeilen löschen nur mit Ja von S7even, gesammelt am Schluss.

## Was nicht dazugehört
- Neue Funktionen, die es in Ash noch nicht gab (bis M2).
- In M0 und M1: Ash-Gegner, Wildtiere außer Huhn und Wildschwein, Ash-Kälte und Grab.
- Der Inhalt der Slice-Pakete 9–15 im Einzelnen.

## Offene Fragen
1. Welche UMPS-Gegner kommen auf die Tester-Karte (Zombies passen nicht zum Stil)?
2. **Entschieden 05.11.:** Kein zweiter Rechner. Der Steam-Beitritt bleibt bis zum Freundestest bei M2 ungeprüft. In M0 und U4b gilt nur die Prüfung im Paket allein.
3. Weg E so übernehmen (M0 und M1 intern, Freund erst bei M2, U3b geteilt, U6a vor U4/U5, Ställe nach U6b)? **Teil entschieden 05.11. abends:** U4a direkt nach M0, also vor U3b und U6a; nachts: U4b direkt nach U4a.
4. Wolle für M1: wildes Schaf aus den Ställen vorziehen (rund 2 h) oder Wollkleidung bis U6b als Ausnahme listen?
5. Regel „Testkarte mitziehen“ in CLAUDE.md auf `L_AshTests` und `L_AshWorld` umstellen (Testkarten-Aufgabe t8, nur mit Ja)? **Teil entschieden 05.11.:** Die Testkarte zeigt nur Gegenstände mit Quelle und Nutzen (steht in CLAUDE.md). Offen bleibt nur der Kartenname.

## Prüfverlauf
**Fassung 1 → 2 (unabhängiger Prüfer):** Nahkampf vor den Gleichstand (Entscheidung 05.11., `plans/2026-11-05-u6-ash-eigenes.md:106`, `:199`); U6a hing laut Schrittliste an U3a–U5 (`plans/2026-11-05-u6a-schritte.md:43-44`); 43 statt 42 Rohstoffe; Steam-Probe 2 T statt 1 (`plans/2026-11-05-tester-build.md:99-127`, `:150`); Steam ohne Besitzer (`u6:156`, `:188`, `u5-figur:117`, `u4b-schritte:152`); Tester-Karte fehlte; Messlatte „wie Paket 8“ zu groß (`slice-v2:214-216`); Brennstoff-Lücke (`u3a-bericht:38`, `:45`); Waffenwerte hinter Nahkampf (`u6:92`); Build doppelt gezählt; Weg D neu.

**Fassung 2 → 3 (Abstimmung):** Weg D wird Empfehlung; Tor = Steam-Beitritt mit zwei Konten (`tester-build.md:14`, `:122`); Rückfall „wie alter Build“ verworfen, Prüfer-Reihenfolge übernommen (`tester-build.md:21-22`, `:71`, `:75`, `:92`); LFS nur Randnotiz, dafür Sicherungsregel.

**Fassung 3 → 4 (Schlusskritik, 17 Befunde):**
| Nr. | Schwere | Befund | Umgesetzt |
|---|---|---|---|
| 1 | kritisch | Wolle und Ei ohne Quelle, wenn Ställe fehlen (`u6a_welt.csv:69`, `:207`, `:217`) | Befund 2, Schritt 3 (Ei), Frage 4 (Wolle) |
| 2 | kritisch | Testkarte ist seit f18cc83 leere Insel; Probe kochte die falsche Karte | Begriffe, Schritt 1 auf `L_AshWorld`, Vorbereitungsregel |
| 3 | kritisch | Summen ohne Handtest- und Freundeszeit | Kalendertage ergänzt |
| 4 | mittel | Summe bis M1 falsch (8,5 statt 9,5) | neu gerechnet |
| 5 | mittel | Testkarten-Aufgaben t2, t3, t7 fehlten, Spuren auf 1 h gekürzt | Schritt 1 vollständig, Spuren 4 h |
| 6 | mittel | Weg A/B verzerrt (U4b testet Steam schon um Tag 11–14) | Abschnitt 4 berichtigt |
| 7 | mittel | Ausnahme vom Tor ohne Ja; Schritt 4 ohne Handtest | Ja von S7even, Handtest ergänzt |
| 8 | mittel | Schaden doppelt gebaut | Schadens-Tabelle vor Nahkampf in Schritt 11 |
| 9 | mittel | UMPS-Tiere verschwinden nie (`u6a-schritte.md:281`) | eigene Aufgabe in Schritt 4 |
| 10 | mittel | Messlatte nicht messbar; Bildrate, Bluescreen, Download, Giftzone | Prüfliste mit festem Ablauf, Regeln |
| 11 | klein | Teilung U3b rechnerisch schief | 2–2,5 + 1–1,5 = Plan 3–4 T, Hinweis nachrechnen |
| 12 | klein | Werkzeug-Anpassungen doppelt gezählt | U5 auf 24 h |
| 13 | klein | Diagramm zeigte Weg B | neu gezeichnet |
| 14 | klein | Beleg `umzug-design:38` statt `:39` | berichtigt |
| 15 | klein | „Testkarte mitziehen“ nicht eingeplant | Frage 5 |
| 16 | klein | Rückfall 2 und 3 praktisch gleich | Stufe 3 = virtuelles Netz |
| 17 | – | Schnellerer Weg: Probe = Meilenstein | Weg E mit M0 |
