# Kapitel 15 Farming – Entwurf

Stand 28.10.2026, Fragerunde mit S7even im Chat „Farming“.

## Ziel

Anbau ist im normalen Spiel vollständig spielbar, also ohne Test-Kiste: Beet bauen, säen, gießen, düngen, ernten, Samen zurückbekommen. Pflanzen brauchen Pflege und können verdorren. Regen hilft, Kompost liefert Dünger, der Beruf Landwirtschaft wächst mit. Dazu kommen fünf neue Feldpflanzen. Alles funktioniert im Koop und übersteht Speichern und Laden.

## Vorgaben von S7even

- **Umfang „alles“:** Den Kern spielbar machen, Ash-Tiefe (Verdorren, Regen, Beruf) und neue Pflanzen. Das sind drei Teile, gebaut in dieser Reihenfolge.
- **Wachstum nach Spieltagen:** Die Zeiten hängen an der Spieluhr (`DayLengthMinutes`, heute 60 Minuten). Rübe und Kohl brauchen 1 Tag, Paprika und Mais 1,5, Kürbis 2. Ein gegossenes Beet hält einen halben Tag. Dünger halbiert die Zeit (ESRPG: 20-fach).
- **Welken, dann sterben:** Ist das Beet trocken, wächst die Pflanze nicht und welkt sichtbar. Nach einem ganzen Spieltag ohne Wasser stirbt sie. Wer vorher gießt, rettet sie.
- **Dünger aus dem Komposter:** Der Komposter macht aus Verdorbenem mit der Zeit Dünger. Das Kessel-Rezept bleibt für Kapitel 16.
- **Beruf Landwirtschaft:** Er schaltet Rezepte frei und bringt mehr Ertrag.
- **Neue Pflanzen:** Weizen, Flachs, Karotte, Zwiebel, Knoblauch.
- **Bauweise:** Ash-Kindklassen der ESRPG-Beete und -Pflanzen. Die ESRPG-Dateien bleiben unberührt (ESRPG ist eingefroren, Entscheidung 0009).
- Schon vorher entschieden (Essen-Umzug 27./28.10.):
  - Pflanzengröße im Beet bleibt.
  - Mais, Kürbis und Paprika wachsen nach.
  - Ei und Gemüse verderben nicht.
  - In der Hand bleibt die ESRPG-Gießkanne.

## Lösung

### Was ESRPG schon hat (ausgelesen 28.10.)

- **Beete:** klein mit 1, mittel mit 2, groß mit 4 Pflanzplätzen. Samen sind Bau-Gegenstände, die beim Setzen verbraucht werden.
- **Wachstum:** läuft im Tick auf dem Server, in echten Sekunden. Es gibt drei Stufen (unter 50 %, ab 50 %, 100 %). Das Tempo ergibt sich aus Nässe mal Dünger.
- **Gießen:** Die Gießkanne verschießt ein Wasser-Geschoss. Jeder Treffer gibt fest +30 s Nässe. Ein Beet fasst höchstens 600 s und trocknet in Echtzeit aus.
- **Dünger:** liegt im Beet-Behälter mit 5 Plätzen, ein Sack wirkt 180 s lang 20-fach.
- **Ernte:** per Interaktion, mit Beuteliste `Farming_*` und Erfahrung 10.
- **Speichern:** über ESRPGs Text-Paare (Beet: Nässe, Dünger; Pflanze: Beet-Kennung, Wachstum, abgeerntet). Wachstum, Nässe und Dünger werden repliziert.

**ESRPG-Fehler, die die Ash-Klassen beheben:**

1. Ungedüngte Pflanzen wachsen nie nach, weil der Nachwachs-Timer mit 0 s startet. Gedüngte wachsen nach 7,5 statt 150 s nach.
2. Nachgewachsene Pflanzen sind sofort wieder reif.
3. Die Nachwachs-Restzeit wird nicht gespeichert. Nach dem Laden bleibt eine abgeerntete Pflanze für immer abgeerntet.
4. Wachstum und Nässe gehen jedes Bild übers Netz.
5. Der Kürbis zeigt in den Stufen 1 und 2 das abgeerntete Modell.
6. Eine leere Gießkanne lässt sich nicht füllen.
7. Gießkanne und Dünger sind im normalen Spiel nicht zu bekommen.

### Bausteine

| Baustein | Aufgabe |
|---|---|
| `BP_AshCropPlot_Small/Medium/Large` (Kinder der ESRPG-Beete) | Nässe in Spieltagen, Regen füllt, Dünger als Faktor 2 mit Dauer 1 Tag, Gieß-Treffer füllt ein Viertel. Netz: höchstens einmal je Sekunde. |
| `BP_AshPlant_<Sorte>` (Kinder von `BP_Building_Plant_Base`, je Sorte eine Klasse) | Wachstum in Spieltagen über einen 1-Sekunden-Takt statt Tick, Welken und Tod, Nachwachsen ab 50 % statt sofort reif, Speichern der neuen Werte, richtige Stufen-Modelle |
| Werte-Tabelle `DT_AshFarming` (Zeile je Sorte) | Wachstumstage, Nachwachsen ja/nein, Erfahrung, Ertrag je Berufsstufe. Werte stehen nicht im Blueprint. |
| `BP_AshCompostBin` (Kind des ESRPG-Komposters) | wandelt Verdorbenes nach einem halben Spieltag in Dünger um (Rezept siehe unten) |
| Gießkanne füllen (Fähigkeit oder Interaktion am Spieler) | Mit der Kanne in der Hand am Wasser die Taste „Benutzen“ drücken, dann ist sie voll. Wasser heißt: Fluss, See, Brunnen, Wasserspeicher. |
| Beruf `Landwirtschaft` in `AC_AshProfessions` | vierter Beruf mit Stufen 1–5. Erfahrung durch Säen, Gießen, Ernten. Stufen schalten Rezepte frei und geben Ertrags-Boni. |
| Fünf neue Sorten | Weizen, Flachs, Karotte, Zwiebel, Knoblauch: Samen, Pflanze, Frucht, Beute, wilde Sammelpflanze, Symbole |
| Tabellen | `DT_BuildingObjects` zeigt auf die Ash-Klassen. Dazu Rezepte, Beute und Werkbank-Liste, Eintrag in `reference/esrpg-lehren.md`. |

### Werte (Vorschlag, nach dem Handtest einstellbar)

Ein Spieltag (T) entspricht `DayLengthMinutes`, also heute 60 Minuten. Alle Zeiten rechnen in T, damit eine andere Tageslänge mitzieht.

| Sorte | bis zur Ernte | nach der Ernte |
|---|---|---|
| Rübe, Kohl, Karotte, Zwiebel, Knoblauch | 1 T | weg, Platz frei |
| Paprika, Mais | 1,5 T | wächst ab 50 % nach |
| Kürbis | 2 T | wächst ab 50 % nach |
| Weizen, Flachs | 1,5 T | weg, Platz frei |

**Wasser**

- Ein volles Beet hält ½ T.
- Ein Gieß-Treffer füllt ¼ Beet, ein voller Guss also 4 Treffer.
- Eine Kanne reicht für 20 Treffer.
- Regen im Freien füllt das Beet je nach Stärke. Bei Starkregen ist es in etwa 5 Minuten voll.
- Unter einem Dach regnet es nicht ins Beet. Geprüft wird das mit einem Strahl nach oben.

**Welken und Tod**

- Welk ist eine Pflanze, sobald das Beet leer ist. Dann wird sie braun getönt (Material-Wert) und wächst nicht.
- Nach 1 T trocken stirbt sie. Sie zeigt dann ein verdorrtes Modell (braun getönte letzte Stufe) und gibt beim Abräumen 1–2 Fasern. Der Platz wird frei.

**Dünger und Komposter**

- Ein Sack wirkt 1 T lang. Das Tempo verdoppelt sich, die Zeit halbiert sich also.
- Komposter: 3 verdorbenes Fleisch oder 10 Fasern ergeben nach ½ T einen Dünger. Er bleibt ein Behälter mit 15 Plätzen und lässt Essen weiterhin 4-mal schneller verderben.

**Gießkanne**

- Werkbank, Start-Rezept: 2 Kupferbarren und 2 Bretter, dazu Beruf Landwirtschaft Stufe 1. Das ESRPG-Rezept (4 Eisen, 12 Leinen, 6 Wasserkrüge) entfällt.

**Beruf Landwirtschaft**

- Erfahrung: Säen 2, Gießen 1 je Treffer auf ein durstiges Beet, Ernte 10.

| Stufe | Bringt |
|---|---|
| 1 | kleines Beet, Gießkanne, Komposter |
| 2 | mittleres Beet; Samen aus Früchten gewinnen (Werkbank, 1 Frucht → 2 Samen) für die alten Sorten |
| 3 | großes Beet; +1 Frucht je Ernte |
| 4 | Samen gewinnen für die neuen Sorten; Dünger wirkt 1,5 T |
| 5 | Samen-Chance bei der Ernte verdoppelt; Beete trocknen 25 % langsamer |

**Neue Sorten**

| Sorte | Frucht | Verwendung |
|---|---|---|
| Weizen | Weizen | 2 Weizen → Fladenbrot am Lagerfeuer. Mehl am Mühlstein kommt mit Kapitel 16. |
| Flachs | 3–5 Fasern | ersetzt mühsames Fasersammeln, führt zu Leinen |
| Karotte, Zwiebel, Knoblauch | je eine Frucht | roh essbar, Nährwert wie die Rübe (`reference/essen-werte.md`) |

Alle fünf gibt es auch wild als Sammelpflanze (Muster `BP_AshCollectable_Crop_*`), damit man an die ersten Samen kommt.

**Modelle:** Pflanzenstufen aus Ultimate Farming (`SM_Wheat_*`, `SM_Flax_*`, `SM_Carrot_*`, `SM_Onion_*`, `SM_Garlic_*`). Die Fruchtmodelle wählt S7even nach Nummern auf der Lager-Karte. Vorher wird der Kartenfilter „Ernte und Lasten“ repariert (STAND Punkt 20), die neue Reihe kommt ans Ende.

### Speichern und Koop

- Die Ash-Klassen erweitern ESRPGs Text-Paare:
  - Pflanze: Trocken-Zeit, tot, Nachwachs-Restzeit (richtig)
  - Beet: Dünger-Restzeit in T
  - Komposter: Umwandlungs-Restzeit
- Alles Rechnen läuft auf dem Server. Repliziert werden nur Stufe, welk/tot, abgeerntet, Nässe-Anteil (gerundet) und gedüngt.

### Prüfung

- `Tools/archiv-altes-ash/check_farming.py` mit Schritten je Teil: Tabellen, Klassen, Wachstum mit Zeitraffer, Welken und Tod, Nachwachsen, Speichern und Laden, Komposter, Kanne füllen, Koop (Host und Gast, Muster `check_figur_koop.py`).
- **Zeitraffer für Tests:** ein Konsolenbefehl, der die Anbau-Zeiten um den Faktor 60 kürzt, nur im Editor.
- **Teststand:** Ecke „Kochen und Anbau“ auf `L_AshTests`, oder der Anbau-Raum der Testkarte V2, falls die bis dahin steht.
- **Handtest:** je Teil eine Seite mit Urteils-Knöpfen.

## Was nicht dazugehört

- Jahreszeiten und Anbau je Jahreszeit (Phase 2, ROADMAP Punkt 3)
- Tiere, Ställe, Futtertröge mit Tieren, Weidezaun (Kapitel 14)
- Modelle für Kessel, Mühlstein und weitere Stationen, Mehl (Kapitel 16)
- Halte-Pose und eigenes Modell der Gießkanne, Sichel und Feldhacke (Kapitel 4 Werkzeuge Teil 2)
- Eintopf und Kochstelle mit Topf
- Schädlinge, Vogelscheuche, Gewächshaus
- Wilde Feldfrüchte ins Tal malen (Tal am Schluss)

## Offene Fragen

1. Fruchtmodelle der fünf neuen Sorten: S7even wählt die Nummern auf der Lager-Karte, sobald die neue Reihe steht.
2. Zeitpunkt für den Bau im Editor: Laut Regel baut nur ein Kapitel im Editor, und gerade laufen die Chats Bauen, Kleidung und Wetter.
