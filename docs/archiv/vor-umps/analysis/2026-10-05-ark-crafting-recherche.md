# ARK-Crafting – Recherche der Spielregeln (Stand 05.10.2026)

**Zweck:** Sachliche Beschreibung, wie Herstellen (Crafting) in *ARK: Survival Evolved* (kurz **ASE**) funktioniert und wo *ARK: Survival Ascended* (kurz **ASA**) abweicht. Grundlage, um die *Spielregeln* in Ash nachzubauen – nicht Code, nicht Assets.

**Quellen:** Nur öffentlich sichtbare Spielregeln aus dem offiziellen Wiki (ark.wiki.gg), Patch-Notizen im Wiki, Presse-Tests und Spieler-Foren. Kein dekompilierter Code, keine ausgelesenen Spieldateien, kein Mod-Quelltext.

**Lesehilfe:**
- **ungeprüft** = Die Zahl oder Regel konnte ich in den Quellen nicht bestätigen. Sie stammt aus allgemeinem Spielwissen und muss vor einer Entscheidung nachgeprüft werden.
- **Widerspruch** = Zwei Quellen nennen verschiedene Werte. Beide stehen dann da.
- Die Quellen-Nummern in eckigen Klammern [Q1] verweisen auf die Liste am Ende.
- fandom.com war beim Abruf nicht erreichbar (Bezahlschranke für automatische Abrufe). Alles stammt daher vom offiziellen Wiki ark.wiki.gg und den genannten Zusatzquellen.

---

## 1. Engramme – so werden Rezepte freigeschaltet

Ein **Engramm** ist ein dauerhaft gelerntes Rezept. Ohne Engramm (oder Bauplan, siehe Abschnitt 4) kann man einen Gegenstand nicht herstellen. [Q1]

### Grundregeln

| Regel | Inhalt | Quelle |
|---|---|---|
| Währung | Engramm-Punkte (EP). Man bekommt sie bei jedem Stufenaufstieg. | [Q1] |
| Stufen-Grenze | Jedes Engramm hat eine Mindeststufe. Vorher ist es gesperrt. | [Q1] |
| Preis | Jedes Engramm kostet EP. Spanne laut Wiki: 0 bis 44 EP für normale Engramme, große Stationen deutlich mehr (z. B. Industrie-Schmelzofen 90 EP). | [Q1][Q12] |
| Start | Auf Stufe 1 sind Notiz, Steinspitzhacke und Fackel schon gelernt (0 EP). | [Q1] |
| Voraussetzungen | Manche Engramme brauchen ein anderes Engramm als Vorstufe (Beispiel: Fabrikator setzt Schmiede voraus). | [Q8] |
| Bleibt erhalten | Gelernte Engramme bleiben nach dem Tod und nach Server-Wechsel erhalten. | [Q3] |
| Nicht alles lernbar | Im Mehrspieler mit Standard-Einstellungen reichen die EP **nicht** für alle Engramme. Im Einzelspieler reichen sie. | [Q1] |
| Karten-Grenzen | Standardmäßig lässt nicht jede Karte alle Engramme zu. Für fehlende muss man die Figur auf eine andere Karte übertragen. | [Q1] |
| Server-Einstellung | Server-Betreiber können EP-Kosten ändern oder alle Engramme automatisch freischalten. | [Q1] |

### Engramm-Punkte pro Stufe

| Stufen | Mehrspieler (EP je Stufe) | Einzelspieler (EP je Stufe) |
|---|---|---|
| 2–9 | 8 | 8 |
| 10–19 | 12 | 14 |
| 20–29 | 16 | 18 |
| 30–39 | 20 | 24 |
| 40–49 | 24 | 28 |
| 50–59 | ungeprüft | 36 |
| 60–72 | ungeprüft | 50 |
| ab 73 | ungeprüft (Wiki nennt für 41–100 eine Spanne von 16–70) | steigt bis 260 je Stufe |

Quellen: Mehrspieler-Spalte und Summen [Q2]; Einzelspieler-Spalte ab Stufe 50 aus einem Server-Anbieter-Artikel, der sich auf das Wiki beruft [Q20].

**Summen:**
- Bis Stufe 105 (Grundgrenze ohne Boss-Bonus): **3494 EP** im Mehrspieler, **5239 EP** im Einzelspieler. [Q2]
- Eine Foren-/Wiki-Angabe nennt **4441 EP** als Mehrspieler-Gesamtsumme über alle Stufen. [Q21]
- Alle Engramme zusammen kosten laut älterem Wiki-Stand (Version 275) **7107 EP** im Grundspiel und **8653 EP** mit drei Erweiterungen. [Q21] *(Stand alt, heutiger Wert ungeprüft.)*
- Folge: Im Mehrspieler kann eine Figur nur etwa die Hälfte lernen. Das ist Absicht. Spieler eines Stammes sollen sich aufteilen. [Q21]
- Ab Stufe 133 soll es keine neuen EP mehr geben (laut Wiki gibt es wegen eines Fehlers trotzdem 1 EP je Stufe). [Q2]

### Höchststufe (weil sie die EP begrenzt)

| | ASE | ASA |
|---|---|---|
| Grundgrenze | 105 | 105 |
| Durch Bosse | +75 | +105 |
| Durch alle Forscher-Notizen | +10 | +10 (+5 weitere) |
| Sonstiges (Chibi-Begleiter, Runen) | +5 / +10 / +15 | +5 |
| Höchstwert | 220 | 245 |

Quelle: [Q2]

### Zurücksetzen (Mindwipe Tonic)

- Der Trank **Mindwipe Tonic** gibt alle Engramme und EP zurück und setzt auch die Werte (Leben, Gewicht usw.) zurück. Die Erfahrung bleibt. [Q4]
- **Tek-Engramme werden nicht gelöscht.** [Q4]
- Abklingzeit heute: einmal je 24 Stunden Echtzeit. Früher: einmal je Stufe. [Q4]
- Herstellung im Kochtopf. Teuer: u. a. 24 gebratenes Edelfleisch, 200 Mejobeeren, 72 Narkotika, 72 Aufputschmittel, 20 seltene Pilze, 20 seltene Blumen, Wasser. Dauer 1 Minute. [Q4]

### Tek-Engramme (Tekgramme)

- Die meisten Tek-Engramme bekommt man **nur durch Boss-Siege**. [Q1][Q3]
- Wer einen Boss auf höherer Schwierigkeit besiegt, bekommt auch die Belohnungen der niedrigeren Stufen. [Q5]
- Besonderheit: Man braucht das Tekgramm nicht nur zum **Herstellen**, sondern auch zum **Benutzen**. Geschenkte Tek-Rüstung kann man ohne Tekgramm nicht anlegen. [Q5]
- Tek-Gegenstände brauchen den Rohstoff **Element** zum Herstellen und als Treibstoff. [Q5][Q18]
- **Unsicher:** Eine Wiki-Zusammenfassung liest sich so, als kosteten Tekgramme EP. Die Tek-Replikator-Seite sagt dagegen „Stufe 0, keine EP“. Ich gehe davon aus, dass Tekgramme keine EP kosten – **ungeprüft**. [Q3][Q6]

### Forscher-Notizen (Explorer Notes)

- Forscher-Notizen schalten **keine Engramme** frei. Sie geben 100 Erfahrung, 10 Minuten doppelte Erfahrung, und alle zusammen +10 Höchststufen. [Q7]
- Koch-Rezepte („Rockwell-Rezepte“) muss man **nicht** finden. Der Rezept-Zettel im Spiel ist nur eine Merkhilfe. Jeder kann sie kochen, wenn die Zutaten im Topf liegen. [Q19]

### Weitere EP-Quellen

- Zusätzliche EP gibt es durch Boss-Siege, Aufstiege (Ascension) und in der Genesis-Erweiterung durch einen Tausch-Laden. [Q8]

---

## 2. Herstellen im Inventar und an Stationen

Es gibt vier Orte zum Herstellen: [Q8]
1. **Eigenes Inventar** – einfache Dinge (Steinwerkzeug, Kleidung, Lagerfeuer, Strohbau).
2. **Stationen** – eigene Bauteile mit eigenem Inventar.
3. **Sättel bestimmter Tiere** – manche Sättel sind eine tragbare Schmiede oder ein Mörser.
4. **Sonderfälle** wie der Exo-Mek (läuft als wandelnde End-Station).

### Stationen in Reihenfolge des Fortschritts

| Station | Stufe / EP | Fächer | Brennstoff / Strom | Wofür | Quelle |
|---|---|---|---|---|---|
| Lagerfeuer | 2 / 3 | 3 | Stroh 7,5 s, Holz 30 s, Funkenpulver 1 min, Anglergel 4 min (je Stück) | Fleisch braten (ca. 20 s je Stück), Holzkohle aus Holz, Wärme, Licht | [Q9] |
| Mörser und Stößel | 6 / 6 | 24 | nichts | Pulver und Pasten: Narkotikum, Funkenpulver, Schießpulver, Zementpaste, Aufputschmittel | [Q10] |
| Kochtopf | 8 / 9 | 12 | wie Lagerfeuer, dazu Wasserbehälter (mind. 25 % voll) | Gerichte, Futter (Kibble), Seife, Farben, Mindwipe-Trank; 254 Rezepte | [Q11] |
| Konservierungsbehälter | 18 / 9 | 48 | Funkenpulver (1 Stück = 30 min) | Essen hält 10-mal länger; Trockenfleisch (36 min je Stück, braucht Öl + Funkenpulver) | [Q13] |
| Schmelzofen (Refining Forge) | 20 / 21 | 24 | wie Lagerfeuer | Metallerz → Barren, Öl + Leder → Benzin, Holz → Holzkohle | [Q14] |
| Schmiede (Smithy) | 20 / 18 | 75 | nichts | Metallwerkzeug, Waffen, Rüstung, Sättel, Munition, Bauteile; 482 Gegenstände | [Q15] |
| Fabrikator | 48 / 24 | 70 | Benzin (1 Stück = 15 min) | Polymer, Elektronik, Schusswaffen, moderne Rüstung, Tauchgerät, Elektrogeräte; 107 Gegenstände | [Q16] |
| Industrie-Mühle (Grinder) | 64 / 45 | 120 | Benzin (**Widerspruch:** 30 min laut Mühlen-Seite, 15 min laut Benzin-Seite) | Gegenstände zerlegen, Holz → Stroh, Stein → Feuerstein | [Q17][Q22] |
| Industrie-Schmelzofen | 80 / 90 | 100 | nur Benzin (1 Stück = 15 min) | wie Schmelzofen, 20-mal schneller | [Q12] |
| Chemie-Bank | 82 / 65 | 100 | Strom oder Benzin (**Widerspruch:** 30 min laut Bank-Seite, 15 min laut Benzin-Seite) | alles vom Mörser, in Vierer-Chargen mit Bonus | [Q23][Q22] |
| Industrie-Kocher | ungeprüft (ca. Stufe 89) | ungeprüft | Benzin (1 Stück = 15 min), Wasser über Leitung | wie Kochtopf, schneller und größer | [Q22] |
| Tek-Replikator | Tekgramm (Boss-Sieg) | 600 | Element (1 Stück = ca. 9–10 min) | alles aus Schmiede + Fabrikator + Tek; 12-mal schneller; kein Gewichtslimit | [Q6][Q24] |

### Wichtige Einzelregeln

- **Schmelzofen:** 2 Erz → 1 Barren in 20 Sekunden. Ein Stapel Holz (100 Stück) reicht für etwa 300 Erz. [Q14]
- **Benzin:** 6 Öl + 5 Leder → 5 Benzin. Dauer: **Widerspruch** – 10 s laut Schmelzofen-Seite, 30 s laut Benzin-Seite. [Q14][Q22]
- **Kochtopf-Falle:** Liegt Holzkohle im Topf, entstehen Farben statt Essen. Holz als Brennstoff erzeugt Holzkohle. Stroh oder Anglergel vermeiden das. [Q11]
- **Chemie-Bank-Bonus:** Sie verbraucht das 4-Fache an Zutaten, liefert aber das 6-Fache und ist 4-mal schneller. Zusammen etwa 12-fache Ausbeute je Zeit. [Q23]
- **Industrie-Schmelzofen:** Voll beladen ca. 29.700 Erz → 14.850 Barren in gut 8 Stunden. [Q12]
- **Mühle:** Zerlegen gibt in ASE 25 % jedes Rohstoffs zurück (aufgerundet, höchstens 100 je Rohstoff). In ASA 30 % ohne Deckel. 1 Holz → 5 Stroh, 2 Stein → 1 Feuerstein. [Q17]
- **Tek-Replikator:** Wird nicht an einer Station gebaut, sondern am Obelisken oder in einer Versorgungskiste. Kosten u. a. 100 Element, 5000 Metallbarren. [Q6]
- **Bau der Stationen kostet stark steigend:** Schmiede 5 Barren; Fabrikator 35 Barren; Chemie-Bank 250 Barren + je 250 Polymer/Elektronik/Kristall/Paste; Industrie-Schmelzofen 2500 Barren. [Q15][Q16][Q23][Q12]

### ASA-Unterschiede bei Stationen

- **Strom ohne Kabel:** Der Generator versorgt in ASA alle Geräte in einem Umkreis ohne Leitungen. [Q25]
- **Bewässerung ohne Rohrnetz:** Ein Einlassrohr reicht. [Q25]
- **Kochtopf:** Man kann einstellen, welches Gericht er automatisch kocht. [Q11]

---

## 3. So läuft ein Herstell-Vorgang ab

| Frage | Regel | Sicherheit |
|---|---|---|
| Wo müssen die Zutaten liegen? | Im Inventar des Ortes, an dem hergestellt wird. Inventar-Rezepte: beim Spieler. Stations-Rezepte: **in der Station**. Der Spieler legt Rohstoffe (und Baupläne) selbst hinein. | belegt [Q15][Q26] |
| Wer muss das Engramm kennen? | Der Spieler, der den Auftrag startet – oder ein Bauplan liegt in der Station. | belegt [Q26] |
| Herstellzeit | Jedes Rezept hat eine feste Zeit (Beispiele: Polymer 2 s, Mörser 5 s, Mindwipe 60 s). | belegt [Q4][Q10][Q27] |
| „Alles herstellen“ | Es gibt eine Taste für „so viele wie möglich“ (PC: A). | belegt [Q28] |
| Warteschlange | Mehrere Aufträge werden nacheinander abgearbeitet. Es gibt „Alle abbrechen“. Der gerade laufende Auftrag läuft dabei zu Ende (Foren-Aussage). | teilweise belegt [Q29] |
| Größe der Warteschlange | Eine feste Obergrenze konnte ich nicht belegen. | **ungeprüft** |
| Läuft die Station weiter, wenn der Spieler weggeht? | Feuer-Stationen (Lagerfeuer, Schmelzofen, Kochtopf) laufen ohne Spieler weiter, solange Brennstoff da ist. | belegt [Q9] |
| Läuft eine Schmiede-Warteschlange weiter, wenn man das Fenster schließt? | Nach allgemeinem Spielwissen ja, solange der Bereich geladen ist. | **ungeprüft** |
| Herstellen beim Laufen | Inventar-Aufträge laufen nach allgemeinem Spielwissen beim Gehen weiter. | **ungeprüft** |
| Fertige Ware | Landet im Inventar des Herstell-Ortes (Station oder Spieler). Ist das Inventar voll, stockt es. | **ungeprüft** |
| Erfahrung | Jedes Herstellen gibt Erfahrung. Höhere Qualität gibt mehr (2- bis 6-fach). | belegt [Q8][Q30] |

### Gewicht und Inventar-Grenzen

- Spieler-Inventar: höchstens 300 Stapel-Fächer. Gelernte Engramme zählen nicht mit. [Q28]
- Man kann höchstens 20 % über dem Höchstgewicht tragen. Mehr lässt das Spiel nicht zu. [Q28]
- Ab wann man langsamer wird (verbreitete Angabe: ab 85 % langsam, ab 100 % unbeweglich): **ungeprüft**.
- Stationen haben eine feste Zahl Fächer (siehe Tabelle oben), aber kein Gewicht für den Spieler.
- Folge für das Spielgefühl: Viel Zeit geht für das Tragen von Rohstoffen zur Station drauf. Lasttiere und das Gewicht-Attribut werden dadurch wichtig. [Q31]

---

## 4. Baupläne (Blueprints) als Beute

Ein **Bauplan** ist ein Gegenstand. Wer ihn hat, kann genau diesen einen Gegenstand herstellen – **ohne Engramm, ohne EP, auf jeder Stufe**. [Q26]

### Regeln

| Regel | Inhalt | Quelle |
|---|---|---|
| Herkunft | Versorgungskisten (Leuchtfeuer), Beutekisten in Höhlen, Tiefsee-Kisten, Mini-Bosse, Orbital-Abwürfe. Bessere Qualität gibt es nur aus Kisten. | [Q26][Q30] |
| Chance | In einer Kiste ist der Fund zu 25 % ein Bauplan, sonst ein fertiger Gegenstand. | [Q26] |
| Benutzung | Der Bauplan muss im Inventar des Herstell-Ortes liegen (Spieler oder passende Station). | [Q26] |
| Wiederverwendbar | Normale Baupläne unbegrenzt. | [Q26] |
| Begrenzte Nutzung | Angel und Tek-Baupläne nur 3-mal (eine andere Wiki-Seite sagt „1 oder 3“). | [Q26][Q30] |
| Was hat Qualität? | Nur Gegenstände mit Werten: Waffen, Werkzeuge, Rüstung, Schilde, Sättel. | [Q30] |

### Qualitätsstufen

| Stufe (englisch) | Schwelle der Gegenstands-Wertung | Erfahrung beim Herstellen | Rohstoff-Faktor |
|---|---|---|---|
| Primitive | 1 | 1× | 1× |
| Ramshackle | 1,25 | 2× | 1,33× |
| Apprentice | 2,5 | 3× | 1,67× |
| Journeyman | 4,5 | 4× | 2× |
| Mastercraft | 7 | 5× | 2,5× |
| Ascendant | 10 | 6× | 3,5× |

Quelle: [Q30]

**So wirkt Qualität:**
- Jeder Fund bekommt beim Erzeugen zufällige Werte (z. B. Schaden, Rüstung, Haltbarkeit). Aus der Summe ergibt sich die „Wertung“, und die bestimmt die Stufe und Farbe. Zwei Ascendant-Schwerter können also verschieden gut sein. [Q30]
- **Kosten-Formel laut Wiki:** Kosten = Grundkosten + (Grundkosten × Wertung × Skalierung × Kostenfaktor × 0,3). Bessere Baupläne kosten also deutlich mehr Rohstoffe, auch seltene. [Q30]
- **Deckel:** Die meisten Waffen enden bei 755,3 % Schaden, Tek-Waffen bei 296,6 %. Die meisten Sättel bei 325 % Rüstung (290 % bei sehr robusten Tieren). In ASA sind einzelne Sattel-Deckel anders. [Q30][Q26]

**Material-Grenze durch Stations-Fächer:**
- Die Station muss alle Zutaten **gleichzeitig** fassen. Die Schmiede hat 75 Fächer. Sehr gute Baupläne (z. B. Sättel für große Tiere) brauchen mehr Stapel, als hineinpassen. Dann ist der Bauplan in der Schmiede **nicht herstellbar**. [Q15]
- Ausweg: Tek-Replikator mit 600 Fächern. [Q15][Q30]
- Das ist kein ausdrücklicher „Kosten-Deckel“, sondern eine Folge aus Fächerzahl × Stapelgröße.

---

## 5. Der Wert „Herstell-Geschick“ (Crafting Skill)

Ein Attribut der Spielfigur, das man beim Stufenaufstieg steigern kann. Start: 100 %. [Q32]

| Wirkung | Regel | Quelle |
|---|---|---|
| Je Punkt | +10 % Herstell-Geschick | [Q32] |
| Tempo | Höherer Wert = kürzere Herstellzeit. Gilt laut Wiki nur für Aufträge im **eigenen Inventar**, nicht für Dinge, die in Behältern entstehen (z. B. Narkotikum im Mörser). | [Q32] |
| Qualitäts-Bonus | Gilt **nur für Gegenstände aus Bauplänen**, nicht für Engramm-Gegenstände (seit Patch 259). | [Q32] |
| Formel | Höchst-Bonus = Herstell-Geschick ÷ 20. Je Punkt also +0,5 % möglicher Höchst-Bonus. | [Q32] |
| Zufall | Der Bonus wird zwischen 0 und dem Höchstwert gewürfelt. Der Mindestwert steigt **nicht**. Man kann trotz hohem Wert 0 % erwischen. | [Q32] |
| Worauf wirkt der Bonus? | Nur auf den Teil der Werte, der über dem Grundwert liegt. | [Q32] |
| Höchstwerte | 204 Punkte → 107 % Bonus; 219 Punkte → 114,5 %. | [Q32] |
| Eigene Rezepte | Bei selbst erfundenen Koch-Rezepten macht der Wert das Gericht stärker. | [Q32][Q19] |
| Fokus-Chili | Das Gericht erhöht kurzzeitig Tempo und Bonus für eigene Rezepte, aber nicht den Bauplan-Bonus. | [Q32] |

**Folge im Spiel:** Spieler setzen per Mindwipe alle Punkte in Herstell-Geschick, stellen ihre besten Baupläne her und setzen danach wieder zurück. Das Wiki beschreibt die Bausteine dazu (Mindwipe einmal je 24 h). [Q4][Q32]

---

## 6. Reparieren

| Regel | Inhalt | Sicherheit |
|---|---|---|
| Haltbarkeit | Waffen, Werkzeuge und Rüstung haben Haltbarkeit. Fernwaffen verlieren je Schuss. Nahkampfwaffen und Werkzeuge nur bei einem gültigen Treffer. Rüstung: alle Teile zusammen etwa 1 Punkt je 16 abgefangenen Schaden. | belegt [Q33] |
| Bei 0 | Der Gegenstand ist „kaputt“, bleibt aber erhalten. Er muss repariert werden, bevor man ihn wieder nutzen kann. | belegt [Q33] |
| Kosten | Anteil der verlorenen Haltbarkeit × **die Hälfte** der ursprünglichen Herstellkosten, immer aufgerundet. | belegt [Q33] |
| Qualität | Höhere Qualität = höhere Reparaturkosten (weil die Herstellkosten höher sind). | belegt [Q33] |
| Erfahrung | Reparieren gibt Erfahrung, bei höherer Qualität mehr. | belegt [Q30] |
| Ort | Dort, wo der Gegenstand hergestellt wird (Inventar, Schmiede, Fabrikator …). Rohstoffe müssen dort liegen. | teilweise belegt [Q15], Rest **ungeprüft** |
| Vorsicht | Nimmt man den Gegenstand während der Reparatur aus der Schmiede, sind die Rohstoffe weg, aber nichts ist repariert. | belegt [Q15] |
| Braucht man das Engramm oder den Bauplan? | Nach allgemeinem Spielwissen: ja, für normale Gegenstände braucht man das Engramm; für Bauplan-Gegenstände weder noch. Die Quellen bestätigen das nicht eindeutig. | **ungeprüft** |
| Nicht reparierbar | Nach allgemeinem Spielwissen z. B. die Angel und einige Einweg-Gegenstände. | **ungeprüft** |
| Zeit-Verschleiß | Gasmaske, Nachtsichtgerät, Tauchflasche verlieren Haltbarkeit über Zeit. | belegt [Q33] |
| Feld-Reparatur | Mit einer Zange (aus einer Erweiterung) geht es unterwegs, kostet aber am Ende 50 % mehr. | Suchtreffer [Q34], nicht direkt geprüft |

---

## 7. Rohstoff-Kette

### Grund-Rohstoffe (sammeln)

Holz, Stroh, Faser, Stein, Feuerstein, Leder, Beeren, Fleisch – ab der ersten Minute.
Später: Metallerz, Kristall, Obsidian, Öl, Kieselperlen, Chitin/Keratin, Schwefel, schwarze Perlen, Element.

### Zwischenprodukte

| Zwischenprodukt | Hergestellt in | Aus | Quelle |
|---|---|---|---|
| Holzkohle | Lagerfeuer, Kochtopf, Schmelzofen, Industrie-Schmelzofen | 1 Holz → 1 Holzkohle (entsteht beim Verbrennen) | [Q35] |
| Funkenpulver (Sparkpowder) | Mörser, Chemie-Bank | 1 Stein + 2 Feuerstein | [Q10] |
| Narkotikum | Mörser, Chemie-Bank | 5 Narkobeeren + 1 verdorbenes Fleisch | [Q10] |
| Aufputschmittel (Stimulant) | Mörser, Chemie-Bank | 5 Stimbeeren + 2 Funkenpulver | [Q10] |
| Schießpulver (Gunpowder) | Mörser, Chemie-Bank | 1 Funkenpulver + 1 Holzkohle | [Q10] |
| Zementpaste (Cementing Paste) | Mörser, Chemie-Bank | 4 Chitin oder Keratin + 8 Stein | [Q10][Q8] |
| Metallbarren | Schmelzofen, Industrie-Schmelzofen | 2 Metallerz (20 s) | [Q14] |
| Benzin | Schmelzofen, Industrie-Schmelzofen, Chemie-Bank | 6 Öl + 5 Leder → 5 Benzin | [Q14][Q22] |
| Polymer | Fabrikator, Tek-Replikator | 2 Obsidian + 2 Zementpaste (2 s) | [Q27] |
| Elektronik | Fabrikator, Tek-Replikator (**Widerspruch:** eine Abruf-Zusammenfassung nannte den Schmelzofen; Suchtreffer und Fabrikator-Seite sagen Fabrikator) | 3 Kieselperlen + 1 Metallbarren | [Q36][Q16] |
| Treibmittel (Propellant) | Mörser, Chemie-Bank | 1 Schwefel + 1 Kaktussaft + 1 Öl (Erweiterung) | [Q10] |
| Trockenfleisch | Konservierungsbehälter | gebratenes Fleisch + Öl + Funkenpulver (36 min) | [Q13] |
| Element | Boss-Beute; Tek-Replikator | 100 Element-Splitter → 3 Element (Zahl so aus der Abruf-Zusammenfassung, **ungeprüft**) | [Q18] |

### Ersatz-Zutaten

Viele Rezepte nehmen zwei oder drei gleichwertige Zutaten an: Chitin **oder** Keratin, Polymer **oder** organisches Polymer (verdirbt, stapelt nur bis 20), Zementpaste **oder** Schnecken-Paste, Holz **oder** Pilzholz. [Q10][Q27][Q16]

### Typische Ketten

```
Stein + Feuerstein ─► Funkenpulver ─┐
Holz ─► Holzkohle ──────────────────┴► Schießpulver ─► Munition (Schmiede)

Metallerz ─► Metallbarren ─► Metallwerkzeug, Rüstung (Schmiede)

Chitin + Stein ─► Zementpaste ─┐
Obsidian ──────────────────────┴► Polymer ─┐
Kieselperlen + Barren ─► Elektronik ───────┴► Schusswaffen, Geräte (Fabrikator)

Öl + Leder ─► Benzin ─► treibt Fabrikator, Generator, Industrie-Stationen
```

---

## 8. Bedienung des Herstell-Fensters

### ASE

| Funktion | Beschreibung | Quelle |
|---|---|---|
| Zwei Ansichten | Im Inventar schaltet man zwischen „Gegenstände“ und „Herstellbares“ um (PC: Taste V). | [Q28][Q8] |
| Nicht herstellbar | Rezepte, für die Zutaten fehlen, werden abgedunkelt. Der Herstell-Befehl ist dann gesperrt. | [Q28] |
| Zutatenliste | Der Tooltip zeigt alle Zutaten mit Mengen. | [Q8] |
| Ordner | Eigene Ordner in jedem Inventar. Ordner bleiben beim Umschalten der Ansicht aktiv. | [Q28] |
| Suche | Textsuche in jedem Inventar, filtert beim Tippen. | [Q28] |
| Sortieren | Mehrere Sortierarten. Die Wahl wird getrennt gemerkt für eigenes Inventar, fremde Behälter und Herstell-Ansicht. | [Q28] |
| Alles herstellen | Taste A. | [Q28] |
| Übertragen | T = Stapel, Umschalt+T = halber Stapel, Strg+T oder Doppelklick = ein Stück, Umschalt+Doppelklick = fünf Stück. „Alles übertragen“-Knopf, der auch die Suche beachtet. | [Q28] |
| Schnellleiste | Umschalt+Ziffer legt einen Gegenstand auf die Leiste. | [Q28] |
| Fächerzähler | Anzeige der belegten Fächer; Warnsignal bei vollem Inventar. | [Q28] |
| Engramm-Fenster | Eigene Seite mit allen Engrammen, Stufe, EP-Preis; Filter und Suche. | [Q1], Details **ungeprüft** |

### ASA – Unterschiede

| Funktion | Beschreibung | Quelle |
|---|---|---|
| Neues Menü | Komplett überarbeitete Oberfläche, neue Symbole. | [Q25] |
| Schnell-Inventar | Q gedrückt halten für schnellen Zugriff auf die Leiste. | [Q25] |
| Rezept verfolgen | Man kann ein Rezept anheften. Eine kleine Anzeige zeigt die Zutaten und meldet, wenn alles da ist. | Spieler-Aussage [Q37], nicht im Wiki gefunden |
| Rohstoffe ziehen („Wireless Crafting“) | Stationen können Rohstoffe aus **Tek-Lagerboxen** in der Nähe ziehen, ohne dass man sie hineinlegt. Ein Schalter an der Station, Standard: an. | [Q25][Q38] |
| Einschränkung | Nur aus Tek-Lagerboxen (eine Sorte je Box, Boss-Freischaltung nötig), nicht aus normalen Kisten. | [Q38] |
| Welche Stationen | **Widerspruch:** Das Wiki sagt „alle Stationen“. Ein Presse-Leitfaden sagt nur Mörser, Schmiede, Fabrikator – nicht Kocher und Öfen. | [Q25][Q38] |
| Reichweite | Nicht belegt. | **ungeprüft** |
| Weniger Bau-Engramme | Bauteile wurden zusammengefasst (eine Wand lässt sich z. B. zum Türrahmen umstellen). | [Q25] |
| Rüstungs-Haltbarkeit | Im erweiterten HUD sichtbar. | Suchtreffer [Q39] |

Hinweis: Das „Ziehen aus allen Kisten in der Nähe“ kennen viele Spieler aus **Mods** (z. B. Structures Plus). Im unveränderten ASE gibt es das nicht. [Q40]

---

## 9. Fortschritt im Überblick – der „rote Faden“

Stationen-Stufen sind belegt (Abschnitt 2). Die Zuordnung von Werkzeugen, Waffen und Bauteilen zu den Stufen-Bereichen ist eine grobe Einordnung aus allgemeinem Spielwissen – **ungeprüft** im Detail.

| Stufe | Spieler-Stufe (ca.) | Schlüssel-Stationen | Werkzeug / Waffen | Rüstung | Bauen | Neuer Engpass-Rohstoff |
|---|---|---|---|---|---|---|
| **1 Primitiv / Stein** | 1–20 | Lagerfeuer (2), Mörser (6), Kochtopf (8), Konservierungsbehälter (18) | Steinhacke, Steinaxt, Speer, Bogen, Steinschleuder | Stoff, dann Leder | Stroh, dann Holz | Leder, Feuerstein |
| **2 Metall** | 20–48 | Schmelzofen (20), Schmiede (20) | Metallhacke, Metallaxt, Pike, Armbrust, erste Schusswaffen | Chitin, dann Metall (Flak) | Stein, dann Metall | Metallerz, Zementpaste, Kristall, Obsidian |
| **3 Industrie / Strom** | 48–100 | Fabrikator (48), Generator, Mühle (64), Industrie-Schmelzofen (80), Chemie-Bank (82), Industrie-Kocher | Gewehre, Kettensäge, Raketenwerfer | Tauchgerät, Riot-Rüstung | Metall, Gewächshaus, Geschütztürme, Strom | Öl/Benzin, Polymer, Elektronik, Kieselperlen |
| **4 Tek** | nach Boss-Siegen | Tek-Replikator, Tek-Generator | Tek-Gewehr, Tek-Schwert | Tek-Rüstung (mit Flug-, Sprint-, Schlag-Fähigkeiten) | Tek-Bauteile, Teleporter, Tek-Lagerbox | Element, schwarze Perlen |

### Was den roten Faden trägt

1. **Jede Stufe hat eine Tor-Station.** Schmelzofen und Schmiede öffnen Metall. Der Fabrikator öffnet Industrie. Der Replikator öffnet Tek.
2. **Jede Stufe hat einen neuen Rohstoff an einem gefährlicheren Ort.** Metall in den Bergen, Öl und Perlen im Meer, Element nur bei Bossen. [Q41]
3. **Stationen kosten Produkte der Stufe davor.** Der Fabrikator braucht Barren, Paste, Funkenpulver, Kristall und Öl. Die Chemie-Bank braucht Polymer und Elektronik aus dem Fabrikator. [Q16][Q23]
4. **Industrie-Stationen sind Komfort, keine neuen Rezepte.** Sie machen dasselbe wie die frühen Stationen, nur 4- bis 20-mal schneller. [Q12][Q23]
5. **Der letzte Sprung hängt nicht an der Stufe, sondern an Boss-Siegen.** [Q5]
6. **Parallel dazu läuft die Bauplan-Jagd.** Sie gibt auch auf Höchststufe noch bessere Ausrüstung. [Q30]

---

## 10. Lob und Kritik der Spieler

| Thema | Lob | Kritik | Quelle |
|---|---|---|---|
| Mühsal (Grind) | Der Aufstieg von Steinwerkzeug zu Hochtechnik fühlt sich lohnend an. Ein Tester blieb über 60 Stunden dran. | Presse nennt das Spiel „aufgebläht und mühsam“. Gute Momente stehen einem Vielfachen an stumpfem Sammeln und Herstellen gegenüber, besonders in späten Stufen. | [Q42] |
| Engramm-Wahl | Begrenzte Punkte erzwingen Entscheidungen und Arbeitsteilung im Stamm. Stamm-Mitglieder können für Neue herstellen. | Grund-Dinge (Axt, Kleidung, Kiste, Schlafsack) hinter Punkten zu sperren, bremst Einsteiger. Rüstung in fünf Einzel-Engramme zu teilen, bläht die Liste nur auf. Einfache Holzteile erst auf Stufe 20 wirkt willkürlich. | [Q43] |
| Bauplan-Jagd | Starker Anreiz für Höhlen und Tiefsee; hält das Endspiel lebendig. | Sehr gute Baupläne sind so teuer, dass sie nicht in die Schmiede passen. Der Bonus ist ein Würfelwurf mit 0 % als möglichem Ergebnis. | [Q15][Q32] |
| Gewicht | Macht Lasttiere und das Gewicht-Attribut wertvoll. | Baukosten sind hoch im Vergleich zur Tragkraft. Spieler berichten von Stunden mit Hin- und Herlaufen. | [Q31] |
| Bedienung | ASA: viele Komfort-Verbesserungen, besseres Bauen. | Inventar, Engramme und Herstell-Menü sind unübersichtlich. Neue brauchen oft Anleitungen von außen. | [Q44] |
| Rohstoffe ziehen | In ASA als Komfort gelobt. | In ASA erst im Tek-Bereich und nur mit Tek-Lagerboxen. In ASE nur per Mod. | [Q38][Q40] |

Hinweis: Lob und Kritik stammen aus wenigen Presse-Tests und Foren-Beiträgen. Das ist ein Stimmungsbild, keine Statistik.

---

## Für Ash übertragbar

Neutrale Auswahl-Liste. Nichts davon ist entschieden.

### Günstig zu übernehmen (kleine Regeln, wenig neue Systeme)

| Idee aus ARK | Was es bringt | Bemerkung |
|---|---|---|
| Rezept zeigt Zutaten, fehlende sind markiert | Spieler weiß sofort, was fehlt | reine Anzeige |
| Filter „nur Herstellbares“, Suche, Ordner | Ordnung bei vielen Rezepten | reine Anzeige |
| Taste „Alles herstellen“ + kleine Warteschlange | weniger Klicks | Warteschlange je Station |
| Feuer-Stationen laufen ohne Spieler weiter | Grund zum Wiederkommen | braucht Brennstoff-Zähler |
| Brennstoffe mit verschiedener Brenndauer | einfache Tiefe (Stroh kurz, Holz mittel) | eine Zahl je Brennstoff |
| Ersatz-Zutaten („A oder B“) | weniger Sackgassen | Rezept-Daten brauchen Gruppen |
| Tor-Stationen je Stufe | klarer roter Faden | Rezept bekommt Feld „benötigt Station“ |
| Reparatur = halbe Kosten × Schaden-Anteil | einfache, faire Regel | eine Formel |
| Holzkohle als Nebenprodukt | Kette ohne Extra-Rezept | Nebenprodukt je Brennstoff |
| Späte Stationen = gleiche Rezepte, nur schneller | Fortschritt ohne neue Inhalte | ein Tempo-Faktor je Station |
| Rezept anheften (ASA) | Einkaufsliste im HUD | kleine Anzeige |
| Rohstoffe aus nahen Kisten ziehen | nimmt den größten Frust | in ARK spät; könnte in Ash früher kommen |

### Mittelgroß

| Idee aus ARK | Aufwand-Grund |
|---|---|
| Engramm-Punkte je Stufe mit Mindeststufe und Preis | Datentabelle, Lern-Fenster, Speichern je Figur |
| Knappe Punkte (nicht alles lernbar) | nur sinnvoll mit Koop-Arbeitsteilung; braucht Balance und einen Zurücksetz-Weg |
| Zurücksetzen per Trank mit Abklingzeit | hängt am Punkte-System |
| Zerlege-Station (25–30 % zurück) | Rückrechnung aus Rezept-Daten |
| Stations-Bonus bei Chargen (4 rein, 6 raus) | Rezept-Varianten je Station |
| Strom- oder Brennstoff-Netz für Stationen | Reichweiten-Logik, Anzeige |

### Große Systeme

| Idee aus ARK | Aufwand-Grund |
|---|---|
| Baupläne als Beute mit sechs Qualitätsstufen und Zufallswerten | Werte je Gegenstand würfeln und speichern, Kosten skalieren, Beute-Tabellen, Anzeige, Balance |
| Herstell-Geschick mit Zufalls-Bonus | hängt am Bauplan-System; lädt zum Umskill-Trick ein |
| Boss-gebundene Technik-Stufe (Tek) mit eigenem Rohstoff | Bosse, eigene Gegenstands-Familie, Benutzungs-Sperre |
| Sättel als tragbare Stationen | hängt an Reittieren |
| Eigene Koch-Rezepte erfinden | eigenes Unter-System |

### Was ARK-Spieler stört (als Warnliste)

- Rohstoffe von Hand in jede Station legen.
- Sehr hohe Mengen bei kleiner Tragkraft.
- Grund-Dinge hinter Punkten.
- Zufall ohne Mindestwert beim Bonus.
- Baupläne, die wegen der Fächerzahl nicht herstellbar sind.

---

## Quellen

| Nr. | Quelle |
|---|---|
| Q1 | https://ark.wiki.gg/wiki/Engrams |
| Q2 | https://ark.wiki.gg/wiki/Leveling |
| Q3 | https://ark.wiki.gg/wiki/Tekgrams |
| Q4 | https://ark.wiki.gg/wiki/Mindwipe_Tonic |
| Q5 | https://ark.wiki.gg/wiki/Tek_Tier |
| Q6 | https://ark.wiki.gg/wiki/Tek_Replicator |
| Q7 | https://ark.wiki.gg/wiki/Explorer_Notes |
| Q8 | https://ark.wiki.gg/wiki/Crafting |
| Q9 | https://ark.wiki.gg/wiki/Campfire |
| Q10 | https://ark.wiki.gg/wiki/Mortar_and_Pestle |
| Q11 | https://ark.wiki.gg/wiki/Cooking_Pot |
| Q12 | https://ark.wiki.gg/wiki/Industrial_Forge |
| Q13 | https://ark.wiki.gg/wiki/Preserving_Bin |
| Q14 | https://ark.wiki.gg/wiki/Refining_Forge |
| Q15 | https://ark.wiki.gg/wiki/Smithy |
| Q16 | https://ark.wiki.gg/wiki/Fabricator |
| Q17 | https://ark.wiki.gg/wiki/Industrial_Grinder |
| Q18 | https://ark.wiki.gg/wiki/Element |
| Q19 | https://ark.wiki.gg/wiki/Recipes |
| Q20 | https://nodecraft.com/support/games/ark/changing-engram-points-earned-per-level-on-your-ark-server |
| Q21 | https://ark.wiki.gg/wiki/Engram_Points (Zahlen 4441 / 7107 / 8653 aus dem Suchtreffer-Auszug dieser Seite und aus https://steamcommunity.com/app/346110/discussions/0/2846795319615098927) |
| Q22 | https://ark.wiki.gg/wiki/Gasoline |
| Q23 | https://ark.wiki.gg/wiki/Chemistry_Bench |
| Q24 | https://ark.wiki.gg/wiki/Item_Quality (Abschnitt Tek-Replikator, 600 Fächer) |
| Q25 | https://ark.wiki.gg/wiki/ARK:_Survival_Ascended |
| Q26 | https://ark.wiki.gg/wiki/Blueprints |
| Q27 | https://ark.wiki.gg/wiki/Polymer |
| Q28 | https://ark.wiki.gg/wiki/Inventory |
| Q29 | https://steamcommunity.com/app/346110/discussions/0/1726450077653304582 (Suchtreffer-Auszug, nicht voll gelesen) |
| Q30 | https://ark.wiki.gg/wiki/Item_Quality |
| Q31 | https://steamcommunity.com/app/346110/discussions/0/3417684283223889378 (Suchtreffer-Auszug, nicht voll gelesen) |
| Q32 | https://ark.wiki.gg/wiki/Crafting_Skill |
| Q33 | https://ark.wiki.gg/wiki/Durability |
| Q34 | https://ark.wiki.gg/es/wiki/Alicates (Suchtreffer-Auszug) |
| Q35 | https://ark.wiki.gg/wiki/Charcoal |
| Q36 | https://ark.wiki.gg/wiki/Electronics und https://wikily.gg/ark-survival-ascended/items/electronics/ |
| Q37 | https://steamcommunity.com/app/2399830/discussions/0/3954784199570204739 (Suchtreffer-Auszug) |
| Q38 | https://www.ginx.tv/en/wireless-crafting-guide |
| Q39 | https://www.sportskeeda.com/mmo/ark-survival-ascended-patch-notes-asa-major-update-68-5 (Suchtreffer-Auszug, Seite nicht abrufbar) |
| Q40 | https://steamcommunity.com/app/346110/discussions/0/2574319296475532453 (Suchtreffer-Auszug zu Mod-Funktionen) |
| Q41 | https://gameservercheck.com/en/wiki/crafting-system-materials-workbenches-blueprints-in-ark-survival-ascended |
| Q42 | https://opencritic.com/game/4657/- (Wertung 61; Stimmen von PC Gamer, IGN, Fextralife, Destructoid) |
| Q43 | https://steamcommunity.com/app/346110/discussions/0/535150948600625047 |
| Q44 | https://vaporlens.app/app/2399830/ark_survival_ascended (Zusammenfassung von Steam-Rezensionen, Suchtreffer-Auszug) |

---

## Offene Punkte (nicht geprüft oder widersprüchlich)

1. EP je Stufe im Mehrspieler ab Stufe 50 – nur Spanne bekannt.
2. Heutige Gesamtkosten aller Engramme – Zahl stammt aus altem Stand (Version 275).
3. Ob Tekgramme EP kosten – Quellen uneinheitlich.
4. Größe der Warteschlange.
5. Ob Schmiede/Fabrikator weiterarbeiten, wenn der Spieler weggeht.
6. Herstellen beim Laufen; Verhalten bei vollem Inventar.
7. Gewichts-Schwellen für Verlangsamung (85 % / 100 %).
8. Reparatur: Ort, Engramm-Pflicht, Liste nicht reparierbarer Gegenstände.
9. Begrenzte Baupläne: „3-mal“ gegen „1 oder 3“.
10. Benzin-Brenndauer in Mühle und Chemie-Bank: 15 gegen 30 Minuten.
11. Benzin-Herstellzeit: 10 gegen 30 Sekunden.
12. Elektronik: Fabrikator (wahrscheinlich) gegen Schmelzofen (eine Zusammenfassung).
13. Industrie-Kocher: Stufe, EP, Fächer nicht abgerufen.
14. Element aus Splittern: Verhältnis nicht gegengeprüft.
15. ASA „Wireless Crafting“: welche Stationen genau, Reichweite.
16. ASA Rezept-Verfolgung: nur Spieler-Aussage, keine Wiki-Stelle.
17. Zuordnung von Werkzeug/Waffen/Rüstung zu Stufen-Bereichen in Abschnitt 9.
18. fandom.com konnte nicht gelesen werden; kein Gegencheck mit dem zweiten Wiki.
