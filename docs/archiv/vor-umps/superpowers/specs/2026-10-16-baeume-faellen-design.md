# Vorgabe: Bäume fällen (Kapitel Ressourcen, Teil Holz) – 16.10.2026

Entschieden von S7even am 16.10. in zehn Einzelfragen, Entwurf freigegeben („ok“). Grundlage: Kapitel-Übergabe
`docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md`. Diese Vorgabe gilt für **das Verhalten** beim Fällen; welche Baumarten und Modelle
ins Spiel kommen, klären Sichtung und Waldtest getrennt (siehe §8).

## 1. Ziel

Fällen soll sich nach Arbeit anfühlen und geerdet aussehen (Crimson-Desert-Stil): sichtbarer Fortschritt am Stamm, ein Baum, der
ächzend kippt und gefährlich ist, ein liegender Stamm, der zerlegt wird, und eine Welt, die sich langsam wieder bewaldet.
Heute (ESRPG) wird der Baum beim letzten Hieb sofort zum Stumpf, die Krone verschwindet, das Holz geht direkt ins Inventar – das wird ersetzt.

## 2. Ablauf am Baum

| Schritt | Verhalten | Entscheidung |
|---|---|---|
| Hieb | Kerbe im Stamm wird sichtbar tiefer (3–4 Stufen); Stamm zittert kurz, Krone wippt nach; Blätter (Nadelbäume: Nadeln) rieseln; dazu wie bisher Späne, Ton, Kamera-Stoß | F4: volles Paket |
| Hiebe bis zum Fall | abhängig von Baumgröße und Beil (Richtwert: junger Baum mit Steinbeil ≈ 5, große Eiche ≈ 15, Stahlbeil ≈ halb so viele); **alle Werte einstellbar**, abgestimmt im neuen Kapitel „Schaden“ (Roadmap) | F5 |
| Vorwarnung | letzte Stufe: Knarzen/Ächzen des Baums, auf allen Rechnern hörbar | F4 |
| Fall | Baum kippt **vom Spieler weg, der den letzten Hieb gesetzt hat** (Richtung = Blickrichtung des Hiebs, waagerecht) | F1 kippt + bleibt liegen, F2 vom Spieler weg |
| Fallschaden | wer im Fallbereich steht (Spieler, Tiere, Gegner), nimmt Schaden – Richtwert ein Viertel der Gesundheit, nicht tödlich bei voller Gesundheit – und wird umgeworfen; Wert einstellbar (Kapitel Schaden) | F3 |
| Aufschlag | Aufprall-Ton + Staub; die **Krone zerfällt** in einer Blätterwolke, **einige Äste bleiben als Sammelgut** liegen (Stöcke/Zweige, mit E aufheben); der **Stamm bleibt liegen** | F6 |
| Zerlegen | liegender Stamm wird mit dem Beil in **2–4 Stücke** gehackt (Anzahl nach Stammlänge); jedes fertige Stück lässt **Holz auf den Boden** fallen, das jeder einsammeln kann | F6, F7 |
| Stumpf | bleibt stehen | F8 |
| Nachwachsen | nach einigen Spieltagen (einstellbar) erscheint an der Stelle ein Setzling, nach weiteren Tagen wieder der große Baum; **nur wenn kein Spieler hinsieht/in der Nähe ist und dort nichts gebaut ist** (Spielernähe-Regel wie bei Gegnern) | F8 |
| Reste | Holz und Äste am Boden verrotten nach **30 echten Minuten** (S7even 16.10. abends) ohne Spieler in der Nähe; ein angefangener Stamm nach ≈ 1 Spieltag; Zeiten einstellbar | F10 |

## 3. Beute

- **Eine Tabellenzeile je Baumart** (neue Ash-Tabelle, nicht ESRPG-Loot ändern): Holzsorte, Holz-Menge je Stammstück nach Baumgröße,
  Anzahl Stöcke/Zweige aus der Krone, **Liste optionaler Nebenprodukte** (z. B. Harz, Rinde) mit Menge/Chance – anfangs leer, wird gefüllt,
  sobald Rezepte sie brauchen (F9: „auf jeden Baum angepasst plus ggf. Nebenprodukte“).
- Holzsorten: **Holz** (alle Bäume außer Eiche/Esche), **Eichenholz** (Eiche, Stiel der Eisen-Werkzeuge), **Eschenholz** (Esche, Stiel der Stahl-Werkzeuge).
- **Besseres Beil = etwas mehr Holz** je Stammstück (Faktor je Werkzeug-Stufe in der Tabelle, wie beim Häuten mit dem Messer).
- Fremdes Werkzeug (Spitzhacke, Messer) fällt weiter nur minimal (Regel aus dem Werkzeug-Kapitel).

## 4. Technik

- **Fall = feste Drehung um den Stammfuß** (Zeitachse, beschleunigt wie ein echter Fall, kurzer Nachfeder-Hüpfer beim Aufschlag), **keine
  freie Physik**: auf allen Rechnern gleich, billig, kann nicht wegspringen. Der Server bestimmt Richtung und Startzeit, alle Rechner spielen
  dieselbe Drehung ab. Hindernisse (Hang, Fels, anderer Baum): Drehung endet beim ersten Auftreffen (Abfrage entlang des Fallwegs vor dem Start).
- **Kerbe = Stufen-Zahl im Stamm-Material** (Material-Maske an der Treffhöhe, Tiefe je Stufe), als ganze Zahl an alle übertragen und
  beim Nachladen/Spätbeitritt aus dem gespeicherten Wert gesetzt. Keine eigenen Modelle je Stufe.
- **Zittern** = kurze Material-/Wind-Verstärkung an der Krone (keine Bewegung des ganzen Modells); **Blätter, Knarzen, Aufschlag-Staub,
  Blätterwolke** = Effekte/Töne als Multicast, rein optisch.
- **Stumpf**: eigenes Stumpf-Modell je Baumart (aus der Sichtung; bis dahin ein passender Platzhalter), am Stammfuß eingeblendet, wenn der Baum kippt.
- **Liegender Stamm**: der gefallene Baum bleibt als Akteur liegen; die Krone wird beim Aufschlag ausgeblendet (Blätterwolke deckt den Wechsel);
  Zerlegen über dieselbe Treffer-Kette (Holzschaden des Beils) mit eigener Haltbarkeit je Stück.
- **Wald = Foliage**, einzelne besondere Bäume = Blueprint. Beim **ersten Hieb** auf eine Foliage-Instanz wird sie gegen den Abbau-Blueprint
  getauscht (ESRPG-Ernte-Foliage `FT_AshTree_*` / `BP_AshTree_*`, Regel „alle Bäume fällbar“).
- Einhängen: Treffer kommen über den Haken **`AshWerkzeugHolz`** im Spieler (Werkzeug-Kapitel; Ziel per `AC_AshWerkzeug.ZielVorne`).
  ESRPGs eigenes Baum-Ende (sofort Stumpf + Loot ins Inventar) wird für Ash-Bäume übersteuert, nicht im ESRPG-Ordner geändert.
- **Koop und Speichern**: Kerbe, Fallzustand, liegende Stämme (mit Reststücken), Stümpfe und Nachwachs-Zeitpunkte werden gespeichert und
  an später beitretende Spieler übertragen. Fallschaden rechnet nur der Server.
- Leistung: liegende Stämme/Reste zählen zur Spielernähe-Regel (weit weg = schlafend); Effekte nur in Sichtweite.

## 4a. Technische Präzisierung beim Bauplan (16.10.)

Gleiche Wirkung, einfacher gebaut: Treffer werden am **Baum** ausgewertet (ESRPG `HitTree` überschreiben) statt am Spieler-Haken
`AshWerkzeugHolz` (keine Überschneidung mit dem Werkzeug-Kapitel); **Kerbe als Decal** am Stamm statt Material-Maske (gilt für alle Packs);
**Zittern** = kleine gedämpfte Drehung des Baums; **Foliage-Tausch** wie heute über ESRPGs Nähe-Tausch statt erst beim ersten Hieb;
**Beute** als Ash-Zeilen in `DT_LootLists` (Quelle `ash_loot_slice.csv`) statt neuer Tabelle. Bauplan: `docs/superpowers/plans/2026-10-16-baeume-faellen.md`.

## 5. Einstellbare Werte (an einer Stelle, für das Kapitel Schaden)

Haltbarkeit je Baumgröße, Holzschaden je Beil (schon in `DT_Items`), Kerbe-Stufen, Fallschaden + Umwerfen, Fallbereich, Stückzahl je Stammlänge,
Haltbarkeit je Stammstück, Beute-Mengen und Beil-Faktor, Nachwachs-Zeiten (Setzling, großer Baum), Verrott-Zeiten.

## 6. Prüfung

Auf `L_AshTests` an `Ash_Test_Eiche` / `Ash_Test_Fichte` (Platzhalter-Modelle), mit Play-Prüfungen wie im Werkzeug-Kapitel:
Kerbe wächst je Hieb; Anzahl Hiebe folgt Größe/Beil; Fallrichtung vom Schläger weg; Treffer unter dem Baum (Spieler + Wolf) mit Schaden und Umwerfen;
Krone weg, Äste liegen; Stamm in n Stücke, Holz am Boden, beide Spieler sehen/sammeln; Stumpf bleibt; Nachwachsen mit verkürzter Zeit;
Verrotten mit verkürzter Zeit; Speichern/Laden mitten im Fällen; zweiter Spieler tritt während eines liegenden Stamms bei.
PIE-Regeln: Editor nicht während S7even ihn nutzt, nur bei eingeschaltetem Monitor, wenige Zwei-Spieler-Läufe pro Sitzung.

## 7. Nicht in diesem Teil

Baumarten-/Modell-Auswahl und Waldtest (§8), Jahreszeiten/Winter (Wetter-Kapitel), Stein/Erz und Kadaver (eigene Teile des Kapitels),
eigene Fäll-Animation des Spielers (vorhandene Beil-Animation aus dem Werkzeug-Kapitel), selbst Setzlinge pflanzen.

## 8. Nebenher: Auswahl und Waldtest

Karten neu bauen (Lager + Ash geschlossen), S7even nennt Nummern; Waldtest mit 4–5 Kandidaten (z. B. MAE Eiche, Fichte, Buche, eine Kiefer,
später Esche) – gleich große Flächen, mit Wind und Schatten, fps und Grafikkarten-Zeit. Esche fehlt im Besitz (Kauf-Vorschlag in der Sichtungs-Übersicht §7.3).
Ergebnis bestimmt, welche Modelle in die Tabellenzeilen aus §3 kommen; das Verhalten aus dieser Vorgabe hängt nicht davon ab.
