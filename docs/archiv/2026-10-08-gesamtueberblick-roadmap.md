> **Ersetzt durch [docs/STAND.md](../STAND.md) (17.10.2026).** Nur noch Verlauf, hier nichts mehr eintragen.

# Gesamt-Roadmap Ash (erstellt 08.10.2026, aktualisiert 10.10.2026 nachts)

**Status:** Reihenfolge A–I freigegeben von S7even am 08.10. (Testkarten-Umbau als Schritt B, Tal als Schritt H). Seitdem ergänzt um
Entscheidungen vom 09./10.10. (Himmel und Wetter nach dem Slice, ESRPG ablösen in Stufen). Einzelheiten zum Stand 10.10.:
`2026-10-10-stand.md`.

## 1. Wo wir stehen

| Block | Stand |
|---|---|
| Paket 1 (Content, Tal im Koop) | fertig, Tag `week-02` |
| Paket 2+3 (MetaHuman, Ich-Sicht) | fertig, Tag `week-03` |
| Paket 4 (Spikes) | fertig |
| Paket 5 (Überleben-Content) | fertig, Tag `week-05` |
| Paket 6 (Wetter 1, Temperatur, Müdigkeit, Schlaf, Himmel) | **abgenommen**, Tag `week-06` (09.10.); Himmel gefällt noch nicht → eigenes Kapitel nach dem Slice |
| Paket 7a/7b (Kampfbewegung, Banditen + Lager) | **abgenommen**, Tag `week-08` (09.10.); Rolle (Übergang, Kreis um Gegner) → Animations-Kapitel |
| Crafting Stufe 1 | **abgenommen**, Tag `week-09` (09.10.), inkl. Mischen von Fach + Inventar |
| Wasser | **abgenommen** (09.10.), noch ohne Tag; offen nur Bauen im Flachen (neues Tal) und Bandit am Fluss (später) |
| Asset-Leiter A+B, Fackel, Siegelkette | gebaut |
| Paket 13 Interface (vorgezogen) | gebaut und nachgebessert; Abnahme bis auf **Block 8** (4 Punkte) durch; Englisch später (keine Übersetzung) |
| Testgelände `L_AshTests` | fertig (Räume, Test-Tische), Prüfungen laufen dort |
| Paket 7c/7d/7e (Waffen/Pfeil, Wolf, Tod/Grab/Wiederbeleben) | 7c **gebaut** (Zweig paket-7c, Handtest Block „Waffen 7c“ offen); 7d **gebaut** (Zweig paket-7d, Handtest Block „Wolf (7d)“ offen); 7e nicht begonnen (Vorab Teil 1) |
| Paket 8 (Bauen mit Flagge, Speichern im Koop) → Tag `slice-loop` | **nicht begonnen** |
| Animations-Kapitel (GASP-Spike vorweg) | **begonnen 11.10.** (vor Paket 8, S7even): GASP-Probe gebaut (Zweig `spike-gasp`, Play-Prüfungen Drehung/Ich-Sicht/Koop offen), Bestandsaufnahme + Sichtungs-Karten im Lager, Sichtung läuft – Stand `docs/analysis/2026-10-11-animations-kapitel-stand.md` |
| Pakete 9–12 (Fertigkeiten, Weltzustand/Siegel, Ruine/General, Quests) | Plan Teil 2 ist Entwurf, nicht abgenommen |
| Gegenstands-BPs (ESRPG-Abbau Teil 1) | **gebaut 10.10.** auf Zweig `item-bps` (12 Hand-Gegenstände, 7 Stationen, alle Prüfungen grün); Handtest Block 9 offen, dann Übernahme in `main` |
| ESRPG ablösen (Widgets + Löschrunden) | Plan `2026-10-09-esrpg-widgets-abloesen.md` (Stufe 0–5); Zwischenschritt gebaut: ESRPG-Vorlagen fest in Ash-Optik |
| Himmel + Wetter | Fragerunde 10.10. ausgewertet (`2026-10-10-fragerunde-wetter-antworten.md`), Bau nach dem Slice |

## 2. Die vier großen Befunde (08.10.) – Stand heute

1. **Ungesicherte Arbeit:** erledigt bis auf wenige fremde/ungeklärte Dateien (Liste in `2026-10-10-stand.md` §5).
2. **Abnahme-Stau:** fast aufgelöst (siehe §1).
3. **Leistung im Koop:** unverändert offen, ruht bis zum Tal-Neubau (H). Messung Testgelände 09.10.: 1 Spieler 63 Bilder/s, Grafikkarte
   begrenzt über die Bildfläche; größter Hebel Render-Auflösung (Entwurf wartet auf Entscheidung).
4. **Kern-Schleife fehlt:** unverändert – das ist der nächste große Baustein (E), nach den Gegenstands-BPs (D).

## 3. Dringlichkeit

**Jetzt:**
- Abnahme Block 8, danach Tags Interface und Wasser.
- Kleine Fehler aus der Abnahme (Pause „von 4“, Herstellen-Menge ohne Station) – ohne S7even machbar.

**Hoch (Kern-Schleife):**
- Gegenstands-BPs direkt **vor 7c** (7c baut Waffen und Pfeil, dieselben Gegenstände – so keine doppelte Arbeit).
- Detailpläne und Bau 7c, 7d, 7e, 8 → Tag `slice-loop`. Erste Frage: Wiedereinstieg am Bett oder Bett + Schlafrolle.
- Netz-Befunde aus dem Interface-Review in 7e/8 einplanen (Server→Client-Ereignisse, Actor-Tags beim Client setzen).

**Entscheidung S7even 08.10.: Das Tal wird am Schluss komplett neu gebaut.** Bis dahin ruhen Tal-Entscheidungen (Streaming, Wald,
Ressourcen-Mengen, Ort der Ruine), Tal-Leistung und Tal-Handtests. Gebaut und getestet wird auf `L_AshTests` und kleinen
Entwicklungskarten; Inhalte mit festem Ort (Dorf, Ruine, Banditenlager) entstehen als verschiebbare Bausteine.

**Später:**
- Animations-Kapitel + eigene Figuren (MetaHumans in Qualitätsstufen) – **vor** 9–12, weil 11/12 Banditen-General und Quest-Figuren
  bauen, die sonst doppelt gemacht werden.
- Pakete 9–12 (nach Abnahme Plan Teil 2) mit den passenden Interface-Resten je Paket.
- ESRPG ablösen: Stufe 0 (Demo-Karten löschen, 215 MB) jederzeit nach Ja; Stufen 1–5 (eigene Ash-Widgets) und nach jeder Stufe eine
  Löschrunde; Stufe 3 (eigenes Fach-Widget) zusammen mit den Gegenstands-BPs planen.
- Kleine Wetter-Zwischenlösung (1–2 Tage: messen, Regen nah um die Kamera, „Wetter-Effekte“ wirksam) **kurz vor dem Slice-Ende**.

**Nach dem Slice:**
- **Himmel + Wetter komplett neu:** Reihenfolge Himmel/Licht → Wolken/Nebel → Regen/Schnee → Wind/Sturm → Gewitter; eigener Manager,
  Himmel und Wolken aus einem Paket (Vergleichskarte DVS gegen GOOD SKY, Wahl nach Bildern); Vorbild Witcher 3 (Himmel), Valheim
  (Regen); höchstens 2 ms bei „hoch“.

## 4. Reihenfolge

| Schritt | Inhalt | Ergebnis | Stand 10.10. |
|---|---|---|---|
| A | Sichern: Arbeitsbaum sortieren, ESRPG-Absturzreste zurück, Push | sauberer, gesicherter Stand | großteils erledigt |
| B | Testkarte umbauen (`L_AshTests`) | Testkarte trägt alle weiteren Tests | erledigt |
| C | Abnahme-Runde (Woche 6 → Kampf → Crafting → Wasser → Interface) + Fehlerbehebung | Tags `week-06`, `week-08` | fast fertig (Block 8) |
| D | Gegenstands-BPs | Fackel/Werkzeuge/Stationen sauber | gebaut 10.10., Handtest Block 9 offen |
| E | Pakete 7c → 7d → 7e → 8 (Detailpläne zuerst), auf der Testkarte | Tag `slice-loop` | Entwürfe da |
| F | Animations-Kapitel + eigene Figuren (MetaHuman-Stufen); ESRPG-Löschrunde | ein Skelett für alle Menschen | – |
| G | Pakete 9–12 mit Interface-Resten, Orte als verschiebbare Bausteine | Slice-Inhalt komplett | – |
| H | **Tal komplett neu** (Streaming, Wald, Ressourcen, Leistung mit zwei Spielern, Orte einsetzen) – Kapitel Ressourcen: **Teil Holz (Bäume fällen) gebaut 16.10.**, offen Stein/Erz, Kadaver | Tal im Koop spielbar | – |
| I | Wetter-Zwischenlösung, Paket 14 Politur, Paket 15 Freundes-Test | Tag `slice-01` | – |
| nach Slice | Himmel + Wetter neu | – | Fragerunde ausgewertet |

**Für Schritt H (Ressourcen) vorgemerkt, S7even 11.10.:** neuer fällbarer **Eschenbaum** (Laubbaum, gibt **Eschenholz**) – Rohstoff für den Stahl-Werkzeugstiel (je Werkzeug-Stufe ein eigener Stiel: Kupfer Holz, Eisen Eiche, Stahl Esche). Bis dahin gibt es Eschenholz nur als Gegenstand in der Testkiste. Regel „alle Bäume fällbar“ gilt.

**Für Schritt H (Ressourcen) vorgemerkt, S7even 15.10. (aus Kapitel Werkzeuge):** Bäume beim Beil-Treffer: **Baum zittert**, verliert **Blätter**, ggf. Material (Rinde/Späne am Baum), **Kerbe im Stamm**, die mit jedem Hieb tiefer wird. S7even will im Ressourcen-Kapitel dabei alles nochmal etwas anpassen. Im Werkzeug-Kapitel bleiben nur Holz-Ton + Späne und Kamera-Stoß. Ebenso für **Stein/Erz** bei Spitzhacken-Treffern: **Staubwölkchen**, **Funken bei Erz** und weitere Rückmeldung am Gestein (Risse, Zerfallen) hier; im Werkzeug-Kapitel nur Stein-Ton + Splitter und Kamera-Stoß. Ebenso **Kadaver nach dem Häuten** verändert (Fell weg).

**Für Schritt H (Ressourcen), 16.10.:** Sichtungskarten Holz (114 Modelle) und Stein/Erz (168) im Lager gebaut, Auswahl durch S7even offen – Übersicht, Launcher-Liste und Lücken: `docs/archiv/vor-umps/analysis/2026-10-16-ressourcen-sichtung.md`.

**Kapitel Ressourcen (Schritt H) – Übergabe 16.10.:** alles zu Holz, Stein, Erz, Kadaver gesammelt in `docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md` (Vorgaben, Schnittstellen aus Kapitel Werkzeuge, Sichtung, Lücken, Startfragen). Erst nach dem Werkzeug-Kapitel.

**Neues Kapitel Schaden (vorgemerkt 16.10., S7even):** alle Schadens- und Haltbarkeitswerte an einer Stelle einstellbar machen und abstimmen – u. a. Hiebe bis zum Fallen je Baumgröße und Werkzeug (Ressourcen-Kapitel baut sie einstellbar, Zahlen hier), Schaden eines fallenden Baums (Richtwert ein Viertel der Gesundheit + Umwerfen), Waffen-/Werkzeugschaden, Tierschaden. Lage in der Reihenfolge noch offen.

**Für Schritt F (Animations-Kapitel) vorgemerkt, S7even 13.10.:**
1. **Holster und Rückenslot** für Waffen – **gebaut 13.10.** (Animationen-Chat: AC_AshHolster, Einstellung „Waffen am Körper zeigen“; Bericht `docs/archiv/vor-umps/analysis/2026-10-13-nachtbericht-animationen.md`), Handtest offen.
2. **Sprinten unterbricht das Schleichen nicht mehr** – geduckt sprinten = schneller schleichen; Animationen dafür aus dem Simple Survival Animation Pack.
3. **Genaue Anleitung** zum Bearbeiten/Austauschen von Animationen mit Notifies – **geschrieben 13.10.**: `docs/anleitungen/editor-einstellungen.md` §42.
4. **Eigene Ernte-Animationen** für Axt (Holz) und Spitzhacke (Stein/Erz) statt der Schlag-Animation (schon einmal gewünscht).
5. **Kampf viel flüssiger**: aktuell wirken Angriffe wie aneinandergereihte Einzel-Animationen – Übergänge, Blenden, Kombo-Fluss (siehe Kombo-System), Trefferpausen.

**15.10. spät (S7even): Grundgerüst Bewegung + Kampf ohne Waffen fertig** – Bericht, Fehler, Gelerntes und die vier gemerkten
nächsten Schritte (Ernte-Animationen, Klettern/Überspringen, Schwert-Kampf, Ausdauer-Management): `docs/archiv/vor-umps/analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md`.

Parallel, wo es passt: ESRPG ablösen (Stufe 0 jederzeit, Stufen 1–2 klein, Stufe 3 mit D).

**Arbeitsregel:** höchstens ein Bau-Strang und ein Test-Strang gleichzeitig; neue Ideen wandern in die Brainstorming-Liste statt
in einen neuen Strang.

## 5. Offene Entscheidungen (gesammelt, Stand 10.10.)

- Tags Interface und Wasser (nach Block 8).
- Render-Auflösung als Einstellung (Entwurf https://claude.ai/artifact/Gf2BkRo1Q5JQoMdU9EkSvw).
- ESRPG ablösen: Richtung, Zeitpunkt Stufe 1–2, Stufe 0 jetzt löschen?
- Gegenstands-BPs: Handtest Block 9, dann Ja zur Übernahme in `main`.
- Kern-Schleife: Fragerunde beantwortet 10.10. (`docs/archiv/vor-umps/analysis/2026-10-10-fragerunde-kernschleife-antworten.md`); offen: Testgelände-Speichern, Pfeil-Modell, Speer. Detailpläne 7c/7d/7e/8 fertig; 7c und 7d gebaut (10.10.).
- Kern-Schleife: Wiedereinstieg am Bett oder Bett + Schlafrolle; Detailpläne 7c/7d/7e/8.
- Wiedereinloggen (Abnahme cf27) genauer beschreiben.
- Plan Teil 2 abnehmen (Namen Dorf/NPCs, Taste Mana-Sicht, Vision-Bilder, Ruined Crypt ja/nein); Ort der Ruine.
- Deutsche Rezeptnamen; nächste Crafting-Stufen; Wasser-BPs je Wasserart.
- Sketchfab (Flasche als Tonkrug, welcher Bogen, CGTrader-Lizenzen); Herkunft MCO_Mocap_Basics; ca. 49 GB Sicherungen löschen.
- Erledigt seit 08.10.: Abnahme-Seite, Testgelände, Hammer-Menü (Klick), Wetter-/Himmel-Fragerunde, Platz der Wetter-Zwischenlösung.

## 6. Veraltete Stellen

- Noch offen: `docs/analysis/2026-10-06-offene-punkte-gesamt.md` neu erzeugen; Kopf des Interface-Plans („nichts gebaut“);
  `nacharbeit-queue.md`/`warteschlange.md`; Wochen-Checklisten 8, 9, 13 nicht abgehakt (Stände in der Abnahme-Datenbank);
  Plan Teil 2 nennt 7e/8 noch als Voraussetzung fürs Interface.
