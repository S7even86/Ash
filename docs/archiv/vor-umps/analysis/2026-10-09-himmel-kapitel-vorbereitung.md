# Himmel-Kapitel – Vorbereitung (09.10.2026, Abend)

Auftrag S7even 09.10.: Himmel-Kapitel vorbereiten (nur Text, kein Editor). Grundlage: Abnahme-Notizen zum Sonnenuntergang,
`Tools/setup_dvs*.py`, `Tools/archiv-altes-ash/add_dvs_driver.mjs`, Fab-Bibliothek (`docs/fab-library/fab_library_2026-10-06.csv`), Wetter-Fragerunde
(`2026-10-02-fragenkatalog-wetter.md`). Nichts gebaut.

## 1. Was du bisher gesagt hast

- 02.10.: „Die Nacht soll wie Nacht aussehen, paar Sterne … etwas ohne Fackel sehen.“
- Abnahme Sonnenuntergang (02.10. und 09.10.): „Mond sieht noch immer aus wie Sonne und der Himmel sieht aus wie am Tag,
  langsamerer Übergang wirkt realistischer.“ – „Gefällt mir noch immer nicht. Wir müssen den Himmel in einem separaten Kapitel
  neu machen bzw. anpassen.“
- 07.10.: Wetter und Regen ganz am Ende neu machen. 08.10.: Das Tal wird am Schluss neu gebaut.

## 2. Was heute gebaut ist

| Teil | Was es tut |
|---|---|
| `BP_AshDVS` (Kind von Dynamic Volumetric Sky, Fab) | Sonne, Mond, Sterne, Wolken, Himmelslicht. Lichtwerte hochskaliert (Sonne ×1200, Mond ×15, Sterne ×600), Belichtung je Tageszeit angehoben. |
| `BP_AshSkyDriver_DVS` (Kind des MGE-Treibers) | stellt die DVS-Uhr auf unsere Uhr, macht Wolken/Licht bei Bewölkung dichter/dunkler; die MGE-Tageszeit läuft weiter nur für die Tal-Geräusche. |
| Höhennebel | ein Nebel-Actor je Karte, vom Treiber für Bodennebel und Wetter gestellt. |
| Uhr | 24 Spielstunden = 60 Minuten (Welt-Einstellung 30/60/90). Eine Spielstunde Dämmerung dauert also 2,5 echte Minuten. |
| Lumen | an (abschaltbar in den Einstellungen). |

## 3. Warum es nicht überzeugt (Befund)

1. **Zwei Lichtwelten passen nicht zusammen.** DVS rechnet mit sehr kleinen Lichtstärken (Sonne 10 Lux), ESRPG-, MGE- und
   Brushify-Materialien, Fackeln und Laternen sind für eine Sonne um 12 000 Lux gebaut. Wir haben das mit Faktoren und
   angehobener Belichtung überbrückt.
2. **Die automatische Belichtung macht die Nacht hell.** Die Kamera passt sich wie ein Auge an: Je dunkler die Szene,
   desto stärker hellt sie auf. Deshalb sieht die Nacht „wie Tag in Blau“ aus. Gegen diese Anpassung arbeiten wir heute mit festen
   Grenzwerten je Tageszeit, das bleibt Flickwerk.
3. **Der Mond ist technisch eine zweite Sonne.** Er ist ein gerichtetes Licht mit Scheibe am Himmel, dieselbe Art wie die Sonne.
   Ohne eigene Mondscheibe (Textur, Größe, kühle Farbe) und deutlich schwächeres, bläuliches Licht wirkt er wie eine Sonne.
4. **Die Dämmerung ist kurz.** Der Sonnenstand folgt der Uhr gleichmäßig; Dämmerung und „blaue Stunde“ bekommen keine extra Zeit.

Der Kern ist Punkt 1 und 2. Solange die Lichtwelten nicht stimmen, bleibt jede Himmels-Lösung ein Nachjustieren.

## 4. Was wir schon haben

**In der Engine (UE 5.8, ohne Kauf):** Sky Atmosphere (physikalischer Himmel, Sonnenauf- und -untergang), Volumetric Clouds
(Wolkenschicht, die vom Licht durchleuchtet wird), Sky Light mit Echtzeit-Aufnahme, Exponential Height Fog mit Volumen-Nebel,
Local Exposure, Belichtungskurven, Plugin „Sun Position Calculator“ (Sonnenstand nach Datum und Breitengrad).

**In der Fab-Bibliothek (laut Liste vom 06.10., Lizenz und 5.8-Tauglichkeit vor Einbau prüfen):**

| Paket | Art | Brauchbar für |
|---|---|---|
| Dynamic Volumetric Sky | dynamischer Himmel (heute im Einsatz) | weiterverwenden oder ablösen |
| Cloudscape Seasons (Epic) | Wolken-Voreinstellungen für Volumetric Clouds | Wolkenarten je Wetter und Jahreszeit |
| Clouds Lighting System | Licht in Wolken (Gewitter-Blitze) | Gewitter beim Wetter-Umbau |
| GOOD SKY | Himmel mit Tageszeit | Vergleichskandidat |
| Clouds & Skies, Atmospheric Skybox, Matte Painting Skybox Pack: Chaotic Skies | gemalte Himmelsbilder | ferne Horizont-Schichten, Sturm- und Stimmungshimmel, Menübild |

## 5. Wege

| Weg | Was | Für | Gegen |
|---|---|---|---|
| **A** | DVS behalten, ganzes Projekt auf eine Lichtwelt umstellen (Belichtung fest im Spielbereich, Fackeln/Materialien angepasst), eigener Mond | wenig Neues | DVS bleibt fremdes Paket mit eigener Logik (wie ESRPG) |
| **B** | Eigener Himmel aus Engine-Bausteinen: Sky Atmosphere + Volumetric Clouds (Cloudscape-Voreinstellungen) + eigener Mond (Scheibe, Phasen, kühles Licht) + Sterne/Milchstraße als Himmelsbild, gesteuert von unserem Treiber | volle Kontrolle, eine Lichtwelt, passt zu „ESRPG und Fremdpakete ablösen“ | mehr Arbeit (geschätzt 2–3 Tage) |
| **C** | Gemalte Himmelsbilder (Skybox) mit Überblendung | billig, sehr stimmungsvoll | keine echte Sonnenbewegung, Wolken stehen still |

**Vorschlag:** Erst ein kurzer Vergleich (½ Tag): eine Vergleichskarte mit A und B nebeneinander, je vier Bilder (Mittag,
Sonnenuntergang, blaue Stunde, Mitternacht mit und ohne Mond). Du wählst nach Bildern. C nur als Beimischung (Horizont,
Menübild). Unabhängig vom Weg: zuerst die Lichtwelt festlegen (Punkt 3.1/3.2), weil Fackeln, Feuer und Lumen davon abhängen.

**Reihenfolge im Plan:** Da Wetter und Tal ans Ende kommen, passt das Himmel-Kapitel direkt vor oder zusammen mit dem
Wetter-Umbau. Dann sind Wolken, Regenhimmel und Gewitter in einem Zug gemacht.

## 6. Fragen für die Fragerunde (eine nach der anderen, ⭐ = mein Vorschlag)

| Nr. | Frage | Antworten |
|---|---|---|
| H1 | Welches Spiel trifft deinen Himmel am besten? | ⭐ Witcher 3 · Red Dead Redemption 2 · Valheim · Skyrim · anderes |
| H2 | Wie dunkel ist die Nacht? | ⭐ dunkel, Umrisse bei Mondlicht, ohne Mond fast schwarz (Fackel nötig) · immer etwas sichtbar · stockdunkel |
| H3 | Mond | ⭐ Mondphasen (Vollmond hell, Neumond dunkel) · immer Vollmond · kein sichtbarer Mond |
| H4 | Sterne | ⭐ Sterne + Milchstraße, nur ohne Wolken · nur Sterne · kaum Sterne |
| H5 | Dämmerung | ⭐ länger als heute (Sonnenuntergang + blaue Stunde zusammen etwa 6–8 echte Minuten) · wie heute · noch länger |
| H6 | Jahreszeiten am Himmel | ⭐ Winter: tiefe Sonne, kürzere Tage, kälteres Licht · überall gleich |
| H7 | Wolken | ⭐ ziehen sichtbar, Art je Wetter (Schönwetter-, Schicht-, Gewitterwolken) · ruhig · nur bei Wetter |
| H8 | Etwas Eigenes für Ash? | z. B. feine Asche in der Luft an bestimmten Orten, ein Himmelszeichen zum Siegel, Polarlicht im Norden · nichts Besonderes |
| H9 | Wie viel Leistung darf der Himmel kosten? | ⭐ höchstens so viel wie heute · darf mehr kosten, wenn es deutlich besser aussieht |
| H10 | Wann? | ⭐ zusammen mit dem Wetter-Umbau am Ende · vorher als eigenes Kapitel |
