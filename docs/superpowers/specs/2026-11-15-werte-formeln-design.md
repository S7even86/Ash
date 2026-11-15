# Werte-Formeln: Berechnung und Skalierung (Entwurf)

Stand: 15.11.2026, Fragerunde mit S7even ohne Editor. Status: **entschieden** (alle drei Abschnitte von S7even freigegeben). Nichts gebaut. Referenz-Rechner und Prüfung: `Tools/ash_tables/formeln_pruefung.py` (rechnet alle Tabellen unten, 77 Prüfungen). Bezug: [Einplanung ReaAnalyse](../../analysis/2026-11-15-reaanalyse-einplanung.md) (Ideen 1–60), [Enshrouded abgelesen](../../analysis/2026-11-15-enshrouded-im-spiel-abgelesen.md), [Crimson-Desert-Werte-Modell](../../analysis/2026-11-15-crimson-desert-stat-modell-pruefung.md), [Schaden an einer Stelle](2026-11-02-schaden-eine-stelle-design.md), [Fähigkeiten S4](2026-11-15-fertigkeiten-mischmodell-design.md).

## Ziel

Jeder Wert in Ash folgt einer Formel mit benannten Parametern, Grenzen und einer Eichung an festen Punkten, nicht einer einzeln gesetzten Zahl. Wer später eine Waffe, einen Gegner oder eine Stufe einbaut, rechnet den Wert aus der Formel und prüft ihn mit dem Referenz-Rechner. Die Zahlen sind Startwerte; abgestimmt wird über die Parameter, nicht über Einzelwerte.

## Vorgaben von S7even

Fragerunde 15.11. abends (eine Frage je Runde):
- **Wie Crimson Desert:** Werte aus Quellen zusammenzählen, Schadensweg in festen Stufen (ausgehend, Krit, eingehend, Block). Auch die Rüstung wie dort: eingehende Minderung in Prozent statt Rüstungszahl mit Stufenformel.
- **Krit wie Enshrouded:** 5 % Chance, +150 % Schaden.
- **Stufe gibt** einen Fähigkeitspunkt **und** +3 % Leben und Ausdauer je Stufe.
- **Erfahrungskurve sanft linear**, Stufe 2 bei 1000 (Enshrouded), Stufe 15 = Ende des Slice.
- **Erfahrung vor allem aus Quests** (60 %), Töten 25 %, Entdecken 15 %.
- **Gegnerstufe fest je Ort**, nicht mitwachsend.
- **Kampftempo:** gleichstarker Bandit fällt nach etwa 4 Hieben, der Spieler hält etwa 6 Treffer aus.
- **Koop:** Mischung aus mehr Leben und mehr Gegnern.
- **Ausdauer mittel** (30 je Sekunde, 1 s Pause), **Leben erholt sich nur satt.**
- **Wucht-Balken unsichtbar** (Idee 42).
- **Berufe:** im Slice Hauptberuf bis Stufe 3, nach dem Slice länger.
- **Reparatur** kostet die halben Rohstoffe. **Kälte:** ohne warme Kleidung nach 2 Minuten unterkühlt.
- Offene „genauer ansehen“-Ideen wie empfohlen eingeplant (Abschnitt 9).
- **Reihenfolge:** `AC_AshVorteile` und die Kampf-Formeln kommen mit „Schaden an einer Stelle“, nicht erst mit S4. Nachgefragt: Auch die Spieler-Werte (Leben, Ausdauer mit Kosten, Erholung und Pausen, Leben-Erholung, +3 % je Stufe) kommen ins Kapitel Schaden; Erfahrung und Berufe bleiben S4, Kälte, Ausgeruht, Nahrung S2, Welt-Regel-Auswahl P1.10.

Weiter gelten: Texte EN zuerst, wenig UI und keine Schadenszahlen im Spiel, Sinn-Regel, Server rechnet.

## Lösung

### 1. Grundregeln

- **Quellen zählen zusammen** (Crimson-Desert-Regel, `AC_AshVorteile`): Je Attribut gibt es eine Prozent-Summe und eine Absolut-Summe. Prozente wirken nur auf den Grundwert, kein Zinseszins. Grenzen (Min, Max aus `ash_attribute.csv`) gelten erst beim Lesen. Ganzzahlig ×1000, nur der Server rechnet. Testorakel: `ash_vorteile_rechner.py`.
- **Töpfe im Schadensweg:** innerhalb eines Topfes addieren, Töpfe untereinander malnehmen, Reihenfolge fest (Abschnitt 2).
- **Stufen-Steigung 0,18:** Waffen, Gegner-Leben und Gegner-Schaden wachsen mit derselben linearen Steigung `1 + 0,18 × (Stufe − 1)`. Dadurch bleiben „Hiebe bis zum Tod“ über alle Stufen gleich, und der Spieler wird durch Rüstung, Leben je Stufe, Baum und Güte stärker.
- **Welt-Regeln** sind immer der letzte Faktor (Normal = 1).
- Alle Parameter stehen oben im Prüfskript (`P`, `RANG`, `WAFFE_GRUND` …). Beim Bau wandern sie nach `ash_schaden.csv` (Bereiche `spieler`, `gegner`, `stufe`, `formel`); das Skript liest dann von dort.

### 2. Schadensweg

```
Schaden = Roh
        × (1 + Σ Boni)                      Angreifer: Schadensart, Waffenart, gegen Gruppe, gegen Boss, Kombo, Zustände
        × Krit                              1 + KritSchaden (Grund 1,5) bei Krit, sonst 1
        × (1 + Σ Sonder)                    Schleichangriff +900 %, Hinrichtung +500 %
        × Anfälligkeit                      Ziel je Schadensart, Grund 1,0 (Idee 3)
        × (1 − Minderung × (1 − Durchschlag))   Minderung des Ziels 0–80 %, Durchschlag des Angreifers 0–100 % (Idee 4)
        × (1 + Aufschlag)                   Ziel nimmt mehr oder weniger (−50 % bis +100 %), z. B. Knochenbrecher
        × (1 − Block)                       Block-Minderung der Waffe; perfekte Parade 100 %
        × Welt                              Gegnerschaden-Regel, wenn der Angreifer ein Gegner ist
Ergebnis ≥ 1, außer bei Block 100 % (dann 0)
```

- **Roh** = Waffenschaden (Abschnitt 3) bzw. Gegnerschaden (Abschnitt 5).
- **Krit:** Chance = 5 % + Boni, höchstens 50 %; Wurf auf dem Server (`ash_krit_wurf`). Krit erkennt man an Wucht, Klang und Kamerastoß, nicht an Zahlen.
- **Elemente** (Feuer, Kälte, Gift) nutzen statt der Minderung den Widerstand des Elements (−50 % bis 80 %).
- **Herkunft:** Crimson Desert führt die Namen `AttackedDamageReduction`, `AttackedDamageRate`, `_onGuardDamageReductionPercent`, `CriticalRate`, `CriticalDamage`. Die Rechnung selbst ist dort nicht im Code belegt, nur aus den Namen geschlossen. Die Reihenfolge oben ist deshalb Ash-Festlegung.
- **Beispiel:** Schwert 20, Schnitt +10 % und Waffenart +5 %, Krit, Ziel 30 % Minderung: 20 × 1,15 × 2,5 × 0,7 = 40,25.

### 3. Waffen und Rüstung

**Waffenschaden** = Grund(Art) × (1 + 0,18 × (GS − 1)) × Güte

| Parameter | Werte |
|---|---|
| Grund je Art | Schwert 9 · Axt 9,5 · Hammer 10,5 · Speer 8,5 · Dolch 6 · Bogen 10 (× Spannung × Pfeil-Faktor) |
| Gegenstandsstufe GS nach Material | Holz 1 · Stein 2 · Feuerstein 3 · Kupfer 4 · Bronze 6 · Eisen 8 · Stahl 10 · Ahnen 14 |
| Güte (entschieden vor dem 15.11.) | normal ×1,0 · gut ×1,2 · meisterhaft ×1,4 |

Ergibt Holzschwert 9, Stahlschwert 23,6, Ahnenklinge 30,7; das ist die bestehende Leiter (9 / 23 / 31). Werkzeuge gegen Holz und Stein (Idee 2) nutzen dieselbe Formel mit eigenem Grund je Stoff.

**Rüstung:** Minderung = Σ (Stoff-Minderung × Körperanteil), höchstens 80 %.

| Stoff (volles Set) | Leinen | Wolle | Leder | Kette | Platte |
|---|---|---|---|---|---|
| Minderung | 10 % | 15 % | 25 % | 40 % | 55 % |

Körperanteile: Körper 40 %, Beine 25 %, Kopf 15 %, Füße 10 %, Hände 10 %. Güte hebt die Minderung nicht, nur die Haltbarkeit (×1,5 / ×2).

**Haltbarkeit und Reparatur:** −1 je Treffer bzw. Schuss (wie heute). Reparatur an der Werkbank: je Rohstoff des Rezepts `aufrunden(Menge × fehlender Anteil × 0,5 × (1 − 0,1 × (Berufsstufe − 1)))`, mindestens 1. Kein Verschleiß des Höchstwerts. Bis S4 gilt Berufsstufe 1.

### 4. Spieler

| Wert | Formel | Grenzen |
|---|---|---|
| Leben max | 100 × (1 + 0,03 × (Stufe − 1) + Σ Prozent) + Σ Absolut | Min 1 |
| Ausdauer max | 100 × (1 + 0,03 × (Stufe − 1) + Σ Prozent) + Σ Absolut | Min 1 |
| Ausdauer-Erholung | 30 je Sekunde × (1 + Σ Prozent); Pause 1,0 s nach Verbrauch, 0,5 s nach erlittenem Treffer (Idee 8) | – |
| Ausdauer-Kosten | leichter Hieb 12, schwerer 25, Ausweichen 20, Treffer auf Block 10, Sprinten 10/s, Klettern 8/s, Schwimmen 5/s; je × (1 + Prozent je Tätigkeit) (Idee 9) | bei 0 am Kletterhang fällt man |
| Leben-Erholung | 0,5 % des Höchstwerts je Sekunde, nur wenn Hunger und Durst ≥ 50 % und 8 s ohne Treffer; Ausgeruht ×2 | – |
| Krit | Chance 5 %, Schaden +150 % | Chance höchstens 50 % |
| Sonder | Schleichangriff +900 %, Hinrichtung +500 % (Enshrouded abgelesen) | – |
| Wiederbeleben (Koop) | 6 s halten, danach 10 % Leben (Idee 16, 22) | – |

Die Stufe ist eine eigene Prozent-Quelle „Stufe“ in `AC_AshVorteile`.

### 5. Gegner

- **Stufe fest je Ort** (Lager, Gebiet, Boss). Platzierungs-Vorschlag Slice: Waldrand 1–3, Banditenlager 3–6, Wolfsrevier 5–7, Ruine 8–10, General 14.
- **Leben** = 3,8 × 9 × (1 + 0,18 × (Stufe − 1)) × Rang × Koop × Welt (geeicht: gleichstufiges Schwert braucht 4 Hiebe)
- **Schaden** = 17,1 × (1 + 0,18 × (Stufe − 1)) × Rang × Welt (geeicht: Stufe 1 in Leinen hält 6,5 Treffer; das ist auch der alte Banditenhieb 18)
- **Koop:** Leben × (1 + 0,30 × (Spieler − 1)), Bosse × (1 + 0,6 × (Spieler − 1)); Anzahl im Lager + 1 je zwei weitere Spieler (abgerundet); Wucht wächst wie das Leben. Schaden bleibt gleich.

| Rang | Leben | Schaden | Erfahrung | Wucht | Beispiele |
|---|---|---|---|---|---|
| schwach | ×0,75 | ×0,8 | ×0,5 | 60 | Bogenschütze, kleines Raubtier |
| normal | ×1 | ×1 | ×1 | 100 | Bandit, Wolf |
| Elite | ×2,5 | ×1,5 | ×3 | 200 | Anführer, Bär, Alphawolf |
| Boss | ×8 | ×1,8 | ×20 | 400 | General |

Beispiele, Spieler gleichstufig mit Schwert aus dem Material der Stufe und passender Rüstung (Leinen bis 2, Leder bis 7, Kette bis 9, dann Platte):

| Stufe | Leben / Ausdauer | Schwert | Rüstung | Bandit Leben 1 / 2 / 3 / 4 Spieler | Banditenhieb | Hiebe | Treffer ausgehalten |
|---|---|---|---|---|---|---|---|
| 1 | 100 | 9,0 | Leinen 10 % | 34 / 44 / 55 / 65 | 17 | 4 | 7 |
| 5 | 112 | 15,5 | Leder 25 % | 59 / 76 / 94 / 112 | 29 | 4 | 6 |
| 10 | 127 | 23,6 | Platte 55 % | 90 / 116 / 143 / 170 | 45 | 4 | 7 |
| 15 | 142 | 31,7 | Platte 55 % | 120 / 156 / 193 / 229 | 60 | 4 | 6 |

General Stufe 14: 914 Leben allein, 1462 / 2010 / 2559 mit 2 / 3 / 4 Spielern. Die alten Werte (Bandit 90, Wolf 80, Bär 400) werden zu Platzierungen: Der Bandit mit 90 Leben ist ein normaler Bandit der Stufe 10.

**Wucht-Balken** (Idee 42, unsichtbar): Füllung leichter Hieb +10, schwerer +25, Treffer auf Block +15, perfekte Parade +40; sinkt um 10 je Sekunde nach 2 s ohne Füllung. Voll: 3 s Taumeln, Hinrichtung möglich, danach 0. Ersetzt „unter 25 % Leben wehrlos“. Man sieht es nur am Wanken.

### 6. Erfahrung und Stufen

- **Bedarf** Stufe → Stufe + 1 = 1000 × (1 + 0,25 × (Stufe − 1)); bis Stufe L zusammen 750 × (L − 1) + 125 × L × (L − 1).

| Stufe | 1 | 5 | 10 | 14 | 15 |
|---|---|---|---|---|---|
| Bedarf bis zur nächsten | 1000 | 2000 | 3250 | 4250 | 4500 |
| zusammen erreicht | 0 | 5500 | 18 000 | 32 500 | 36 750 |

- **Töten** = 12 × Gegnerstufe × Rang-Erfahrung × max(10 %, 1 − 0,15 × Stufen, die der Spieler höher ist); kein Aufschlag für stärkere Gegner. Im Koop bekommt jeder, der in den letzten Sekunden getroffen hat, alles (S4). Testpuppe, Übungs-Bandit: 0.
- **Quests und Entdecken** = Gewicht × Bedarf(Stufe der Quest bzw. des Orts): Prolog 1,0 (erste Hauptquest = genau eine Stufe), Hauptschritt 0,7, Nebenquest 0,3, Auftrag 0,1; Ort und Aussichtspunkt 0,1, Siegel 0,25, Sammel-Set 0,15.
- **Eichung Slice** (Annahme: 50 normale Tötungen um Stufe 7, 6 Elite, General Stufe 14, 8 Hauptschritte, 8 Nebenquests um Stufe 7): Kampf 25 %, Quests 58 %, Rest aus Entdecken. Das Prüfskript hält Kampf zwischen 20 und 30 %, Quests zwischen 55 und 65 %.
- **Welt-Regel:** ein Faktor je Quelle (Quest, Kampf, Entdecken), Grund 100 %. Berufe geben keine Spieler-Erfahrung (S4; Idee 52 nur als Regler).
- Punkte: 1 je Stufe, Boss +1, Erwachen +2 (S4, unverändert).

### 7. Zustände

- **Kälte als Vorrat** (Idee 31): Vorrat 120. Abzug je Sekunde = Umgebung (0 warm, 1 kalte Nacht, 2 Schnee oder kaltes Wasser) × (1 − Frostschutz, höchstens 90 %) × 1,5 wenn nass × (1 + Kälte-Prozent). Füllen: Feuer +6 je Sekunde in 4 m, warmes Essen +40. Bei 0 Unterkühlung: −1 % Leben je Sekunde, Todesursache „Kälte“.

| Frostschutz (volles Set) | kalte Nacht | Schnee |
|---|---|---|
| nackt 0 % | 2:00 | 1:00 |
| Leinen 10 % | 2:13 | 1:07 |
| Leder 25 % | 2:40 | 1:20 |
| Wolle 40 % | 3:20 | 1:40 |
| Pelz 75 % | 8:00 | 4:00 |

- **Nässe** (Idee 13): aus Schwimmen und Regen, Kälte-Abzug ×1,5, trocknet am Feuer; keine Krit-Wirkung.
- **Ausgeruht** (Ideen 10, 32): Bedingungen keine Gefahr in 30 m, warm, Dach, Komfort ≥ 1. Wirkung Ausdauer max +20 %, Ausdauer-Erholung +25 %, Leben-Erholung ×2. Höchstdauer 10 min + 5 min × Komfort (0–8; Bett 2, Feuer 1, Teppich 1, Tisch 1 … in 8 m). Lädt 1 min je 3 s Sitzen; Schlafen bis zum Morgen = voll.
- **Nahrungsplätze** (Idee 33): drei Plätze, kein Gericht doppelt. Fleisch → Leben max +15 / +25 / +40, Gemüse → Ausdauer max +15 / +25 / +40, Früchte → Erholung +10 / +15 / +25 % (nach Rezeptstufe 1 / 2 / 3), Dauer 15 / 20 / 30 min.
- **Tod** (Idee 44): Rucksack ins Grab, Aktionsleiste und getragene Kleidung bleiben; Welt-Regel „Beuteverlust“ stellbar.

### 8. Berufe

- **Bedarf** Stufe → Stufe + 1 = 100 × 3^(Stufe − 1): 100 / 300 / 900 / 2700, Stufe 5 nach 4000. Im Slice erreicht der Hauptberuf Stufe 3; nach dem Slice kommen weitere Stufen mit derselben Formel (Stufe 6 bei 12 100).
- **Wirkung je Stufe über 1:** Ertrag +10 %, Werkzeug-Verschleiß −8 %, Tempo +5 %, Chance auf „gut“ +5 %; „meisterhaft“ ab Stufe 4 mit 2 % je Stufe (Stufe 5: 4 %).
- **Erfahrung je Handlung** in `ash_berufe_xp.csv`: Baum jung 6 / mittel 10 / groß 15, Erzbrocken 8, Tier zerlegen 10, Herstellen 5 × Rezeptstufe.
- Rezepte ab Berufsstufe (Idee 12), Reparatur-Rabatt (Abschnitt 3).

### 9. Welt-Regeln (Idee 36, Kapitel P1.10)

| Regel | Leicht | Normal | Hart |
|---|---|---|---|
| Gegnerschaden | 70 % | 100 % | 125 % |
| Gegnerleben | 80 % | 100 % | 125 % |
| Bossleben | 80 % | 100 % | 150 % |
| Angriffstempo | 80 % | 100 % | 125 % |

Dazu Einzelwerte 25–300 % (Erfahrung je Quelle, Hunger, Tag- und Nachtlänge, Beuteverlust, Haltbarkeit an/aus, Abbauschaden …), nur vor dem Sitzungsstart änderbar, mit Erklärfeld. Die Formeln tragen den Faktor von Anfang an (Normal = 1), die Auswahl im Menü kommt mit P1.10.

### 10. Einplanung aller Ideen

| Kapitel | Ideen und Formeln |
|---|---|
| Kämpfen: Schaden an einer Stelle | `AC_AshVorteile` (vorgezogen aus S4), Schadensweg, Waffenleiter, Rüstung, Krit, Gegner nach Stufe/Rang/Koop, Reparatur; Spieler-Werte aus Abschnitt 4: Leben und Ausdauer mit Stufen-Wachstum, Ausdauer-Kosten, -Erholung und Pausen (Ideen 8, 9), Leben-Erholung nur satt (S7even 15.11.: „das kommt ins Kapitel Schaden“); Ideen 2, 3, 4, 5, 6, 21, 22, 46 |
| Kämpfen: Kombo-Fenster | Kombo-Bonus als Boni-Quelle |
| Kämpfen: Block und Parade | Ereignisse für Vorteile (7), Wucht-Balken (42), Block-Minderung |
| Kämpfen: Taumeln mit Kamerastoß | nutzt die Pause nach Treffer aus Kapitel Schaden |
| Kämpfen: Schleich-Angriff, Hinrichtung | Sonder-Boni +900 % / +500 %, Hinrichtung bei vollem Wucht-Balken |
| U4b Nachtrag | Einstellungen (39) |
| Bewegen | Klettern und Schwimmen ziehen die Ausdauer-Kosten aus Kapitel Schaden ab |
| Bauen | 53, 54, 55, 56, 57 |
| Tiefe nach M1 | 11, 12, 28, Traglast (18: über der Traglast langsamer, nie gesperrt) |
| S1 Gegner | Gegnerstufen je Ort, Koop-Anzahl |
| S2 Zustände | 10, 13, 16, 31, 32, 33, 35, Tod (44) |
| S3 Klettern | 34, 38 |
| S4 Fertigkeiten | 1, 20, 24, Erfahrungsformeln, Berufe (die Stufe selbst liefert UMPS; das Wachstum +3 % ist schon im Kapitel Schaden angelegt) |
| S5 Siegel | 23 |
| S6 Ruine | Dietriche (49): eine verschlossene Truhe |
| S7 Questkette | 25, 26, 27 |
| Tester-Build | Sitzungsrollen (50) mit „Rechte an Bauten“ |
| P1.1 · P1.2 · P1.3 · P1.5 · P1.9 · P1.10 | 58 · 30 · 29, 47 · 15 (gut 1, meisterhaft 2 Eigenschaften, zufällig aus kleiner Liste je Gegenstandsart), 17 · 37, 38 · 36 |
| nach dem Slice | Fokus und Spezialangriffe (43), Angeln (48) |
| erledigt oder entfällt | 19 (nur Prüfliste bei 7), 40 (ersetzt durch Stufen-Wachstum), 41 (1 Punkt je Rang), 45 und 59 (Unreal-Landschaft, nur Nachwachsen), 51, 52 (nur Regler in 36), 60 |

### 11. Für die Bauer

- Erst `python -I Tools/ash_tables/formeln_pruefung.py` laufen lassen; jede geänderte Zahl muss die Prüfungen weiter bestehen (Hiebe 4, Treffer 5–8, Erfahrungsanteile, Eckwerte).
- Parameter nur an einer Stelle ändern; Einzelwerte in Tabellen werden aus den Formeln erzeugt, nicht von Hand gesetzt.
- Im Blueprint rechnet `AC_AshVorteile` ganzzahlig ×1000 und rundet Richtung null; der Rechner hier rechnet mit Kommazahlen. Abweichungen bis 0,001 sind erlaubt.

## Was nicht dazugehört

- Das Bauen selbst (Regel 0010): jeder Teil in seinem Kapitel (Abschnitt 10).
- Die genaue Zahl je Waffe, Gegner und Rezept: kommt beim Bau aus den Formeln.
- Wirtschaft (Preise, Handel, Beute-Mengen): eigenes Thema, wenn Handel kommt.
- Zauberwerte (Mana, Kosten): mit der Zauberliste in S5.
- Gewicht und Traglast als Zahlen: mit Tiefe nach M1.

## Offene Fragen

Keine für den Bau. Beim Bau mit Messung zu prüfen: ob 4 Hiebe und 6 Treffer sich im Spiel so anfühlen (Handtest „Schaden an einer Stelle“), die Platzierung der Gegnerstufen im Slice (S1) und die Annahmen der Erfahrungs-Eichung (Zahl der Tötungen und Quests, S7).
