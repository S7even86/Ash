# Fragenkatalog Wetter – für die nächste Fragerunde

Stand: 2026-10-02 (abends). Auftrag S7even: „erstelle für das nächste Mal einen Fragenkatalog zum Wetter“.
Ablauf wie bei der Fragerunde zum Konzept: **eine Frage pro Nachricht**, Auswahl mit Empfehlung, Antworten hier in
die Spalte „Antwort“ eintragen. Danach: Spezifikation (Spec v2 §Wetter) und Plan anpassen, erst dann bauen.

## Ausgangslage (was es heute gibt)

- Wettermanager auf dem Host, an alle Mitspieler verteilt. Zustände: **klar, Nebel, Regen**; im Winter (≤ 3 °C) Schnee
  statt Regen. Zusätzlich Morgennebel an manchen Tagen (5–11 Uhr, nach Tag und Jahreszeit).
- Wechsel: Dauer zufällig (klar 20–60, Nebel 10–25, Regen 10–30 Minuten Echtzeit), danach neues Wetter nach festen
  Häufigkeiten (60 / 20 / 20 %) – **gleich für alle Jahreszeiten**. Überblenden ca. 10 s.
- Wirkung: Luft −3 °C (Nebel) / −6 °C (Regen), nasser Boden, Bildschirmtropfen, Feuer im Freien gehen aus
  (außer Dauerfeuer), Bewölkung dunkelt Licht ab. Speichert mit dem Spielstand. Ein Spieltag = 40 Minuten.
- Himmel: Dynamic Volumetric Sky (Sterne, Mond, Wolken). Regen: eigener GPU-Regen ohne Aufprall-Spritzer.
- Spec v2: Sturm/Schnee „P1“; Konzept v1 nennt Sturm, Schneesturm, Windrichtung, Wetter beeinflusst Schleichen und Tiere.

## Block A – Welche Wetter gibt es?

| Nr. | Frage | Auswahl (⭐ = meine Empfehlung) | Antwort |
|---|---|---|---|
| A1 | Welche Wetterarten soll der Slice haben? | ⭐ klar, bewölkt, Nebel, Regen, Sturm (Gewitter erst P1) · nur die heutigen drei · alles inkl. Gewitter, Hagel, Schneesturm | **klar, bewölkt, Nebel, Regen, Sturm; Gewitter P1** (03.10.) |
| A2 | Soll es Abstufungen geben (Nieselregen / Regen / Starkregen)? | ⭐ ja, Stärke 0–1 innerhalb eines Wetters · nein, ein Regen | **ja, Stärke 0–1** (wirkt auf Kälte, Nässe, Sicht) |
| A3 | Gewitter: nur Optik und Ton oder auch Gefahr (Blitzeinschlag in Bäume/Spieler im Freien, Brand)? | ⭐ Optik + Ton, Gefahr später · mit Gefahr | **Optik + Ton** (Blitz, Himmel hell, Donner verzögert), Gefahr evtl. später |
| A4 | Sturm: was soll er bewirken? (mehrfach) | ⭐ Bäume/Gras biegen sich stärker, schräger Regen, Feuer gehen schneller aus, lauter · Pfeile werden abgelenkt · Bauteile nehmen Schaden · langsameres Gehen gegen den Wind | **nur Optik + Feuer:** Bäume/Gras biegen sich stark, schräger Regen, lauter Wind, Feuer im Freien gehen schneller aus |
| A5 | Wind allgemein: feste Windrichtung pro Wetter oder wechselnd? Soll man sie sehen (Fahnen, Rauch)? | ⭐ wechselnd, sichtbar an Gras/Bäumen/Rauch/Fahne · fest | **wechselnd + sichtbar** (Richtung und Stärke wechseln mit dem Wetter; Gras, Bäume, Rauch, Fahnen, Regen) – korrigiert von „feste Richtung“ |

## Block B – Wann kommt welches Wetter?

| Nr. | Frage | Auswahl | Antwort |
|---|---|---|---|
| B1 | Häufigkeit je Jahreszeit (z. B. Herbst mehr Regen und Nebel, Sommer mehr Sonne, Winter Schnee)? | ⭐ ja, eigene Tabelle je Jahreszeit · eine Liste für alle | **ja, je Jahreszeit** (Werte schlägt Claude vor) |
| B2 | Wie lange soll ein Wetter halten? | ⭐ wie heute (10–60 Min.) · länger (halber bis ganzer Spieltag) · kürzer | **wie heute (10–60 Min.)**; zusätzlich: **ein Spieltag = 60 Minuten** echte Zeit (statt 40; `DayLengthMinutes`) |
| B3 | Sinnvolle Abfolgen (klar → bewölkt → Regen → Sturm → abklingen) statt freiem Würfeln? | ⭐ ja, Übergänge mit Wahrscheinlichkeiten · freies Würfeln reicht | **ja, Abfolgen** (Regen nach Bewölkung, Sturm nur aus Regen, dann abklingen) |
| B4 | Tageszeit-Einfluss: Nebel eher morgens/abends, Gewitter eher nachmittags? | ⭐ ja · nein | **ja** |
| B5 | Wie lange dauert eine Jahreszeit (Spieltage)? Wechselt sie im Slice? | ⭐ Slice bleibt Herbst, Wert vorbereiten · Wechsel schon im Slice | **Slice bleibt Herbst**, Länge einstellbar vorbereiten |
| B6 | Gleiches Wetter überall oder pro Gebiet (Gebirge Schnee, Tal Regen)? | ⭐ überall gleich im Slice, Gebiete mit den Temperatur-Zonen später · pro Gebiet sofort | **überall gleich**, Gebiete später mit Temperatur-Zonen |

## Block C – Was bewirkt das Wetter im Spiel?

| Nr. | Frage | Auswahl | Antwort |
|---|---|---|---|
| C1 | Nässe am Körper: Kleidung wird nass, trocknet am Feuer/unter Dach, nass = kälter? | ⭐ ja · nur Temperatur-Abzug wie heute | **ja**: Nässe-Wert am Spieler, nass = kälter + schlechtere Isolation, Symbol |
| C2 | Sicht: Nebel/Starkregen verkürzen die Sicht von Gegnern und Tieren (Schleichen leichter)? | ⭐ ja, in Paket 7 mit der KI · nein | **ja, mit Paket 7** |
| C3 | Geräusche: Regen/Sturm übertönen Schritte (Schleichen)? | ⭐ ja, später mit Schleichen · nein | **ja, später mit Schleichen** |
| C4 | Tiere: verstecken sich bei Regen/Sturm, andere bei Nacht? | ⭐ P1 · im Slice | **P1** |
| C5 | Landwirtschaft/Pflanzen: Regen gießt Felder, Dürre ohne Regen? | ⭐ P1 · im Slice | **P1** |
| C6 | Wasser: Regen füllt Fässer/Eimer (Trinkwasser)? | ⭐ ja, einfaches Regenfass · nein | **ja, Regenfass** (baubar, füllt sich im Freien bei Regen) |
| C7 | Feuer: soll Regen auch Fackeln in der Hand löschen? Unterstand schützt? | ⭐ wie heute (Hand-Fackel bleibt an, sonst aus ohne Dach) · Hand-Fackel geht auch aus | **wie heute** (Hand-Fackel bleibt an) |

## Block D – Sehen und Hören

| Nr. | Frage | Auswahl | Antwort |
|---|---|---|---|
| D1 | Regen-Spritzer am Boden: wie wichtig? | ⭐ gemeinsam im Niagara-Editor fertig machen (ca. 20 Min., du schaust zu) · später · weglassen | **gemeinsam im Niagara-Editor fertig machen** |
| D2 | Pfützen: nur glänzender nasser Boden wie heute oder echte Pfützen in Mulden? | ⭐ wie heute · echte Pfützen (mehr Aufwand) | **wie heute** |
| D3 | Schnee: liegt er mit Höhe (Fußspuren) oder nur als weiße Schicht wie heute? | ⭐ Schicht wie heute im Slice · Höhe + Spuren P1 | **Schicht wie heute**, Höhe + Spuren P1 |
| D4 | Wetter-Geräusche: Regen auf Dach anders als im Freien, Wind, Donner mit Verzögerung? | ⭐ ja · nur ein Regen-Geräusch | **ausführlich** (Regen unter Dach anders, Wind nach Stärke, Donner verzögert) |
| D5 | Regen auf der Kamera (Bildschirmtropfen): behalten, schwächer, abschaltbar? | ⭐ behalten + Grafik-Einstellung „aus“ · weg | **behalten + Grafik-Einstellung „Bildschirmtropfen: Aus/An“** |

## Block E – Steuerung, Anzeige, Einstellungen

| Nr. | Frage | Auswahl | Antwort |
|---|---|---|---|
| E1 | Wettervorhersage im Spiel? | ⭐ indirekt (Himmel zieht zu, Wind frischt auf, Wirt erzählt) · Anzeige im Menü · keine | **indirekt** (Himmel, Wind, Wirt, Tiere) |
| E2 | Anzeige oben rechts („Tag 1, 12:07 – Regen“): so lassen, nur Symbol, oder ganz weg (nur sehen)? | ⭐ Symbol + Temperatur, Text weg · so lassen · ganz weg | **Ziel: Symbol + gefühlte Temperatur**; bis zum Slice-Ende zusätzlich die volle Anzeige wie heute (zum Testen) |
| E3 | Darf Schlafen das Wetter beeinflussen (am Morgen neues Wetter)? | ⭐ ja, neuer Wurf beim Aufwachen · nein | **ja, beim Aufwachen neu bestimmen** (Abfolge + Tageszeit) |
| E4 | Grafik-Einstellungen fürs Wetter (Regen-Dichte, Volumen-Nebel, Wolken-Qualität)? | ⭐ eine Stufe „Wetter-Effekte: niedrig/hoch“ · einzeln | **eine Stufe „Wetter-Effekte: niedrig/hoch“** + Einzelschalter Lumen, Bildschirmtropfen |
| E5 | Admin/Host-Befehle für Wetter auch im fertigen Spiel (Server-Einstellung „kein Regen“, „immer Tag“)? | ⭐ ja, Host-Optionen · nein | **ja, Host-Optionen** beim Erstellen der Welt (Wetter-Häufigkeit, Sturm an/aus, Tageslänge) |

## Block F – Reihenfolge

| Nr. | Frage | Auswahl | Antwort |
|---|---|---|---|
| F1 | Was zuerst? | ⭐ 1. Häufigkeit je Jahreszeit + Abfolgen, 2. Sturm + Wind, 3. Spritzer gemeinsam, 4. Gewitter · andere Reihenfolge | **Claudes Vorschlag:** 1. Jahreszeit-Tabellen, Abfolgen, Tageszeit, bewölkt, Regenstärke, 60-Min-Tag · 2. Wind + Sturm · 3. Spritzer gemeinsam · 4. Nässe, Regenfass, Geräusche, Einstellungen · 5. Gewitter (P1) |
| F2 | Gehört Wetter-Ausbau in den Slice oder nach Paket 7 (Kampf)? | ⭐ Häufigkeit/Abfolgen jetzt (klein), Sturm/Gewitter nach Paket 7 · alles jetzt | **teilen:** Schritt 1 (Steuerung) jetzt, Sturm/Nässe/Regenfass usw. nach Paket 7 |
