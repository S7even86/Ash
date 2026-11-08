# Interface-Vorgabe HUD „Hexer-Grundriss“ (Stand 07.10.2026, 11:30, nach zwei Prüfdurchgängen)

Ergebnis der drei Bildrunden vom 06.10.2026 (siehe `docs/archiv/vor-umps/analysis/2026-10-06-brainstorm-interface.md` §10 und
`docs/reference/hud-vorbilder.md`). S7even hat Vorschlag **19 „Synthese A: Hexer-Grundriss“** als Grundlage
gewählt (Seite „Ash Interface Runde 3“, https://claude.ai/artifact/RxBN5sQX6e3k8t2Q1Ci7Yr). Diese Datei ist die
Arbeitsvorgabe für alle HUD-Teile; Fenster und Menüs stehen in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md`
(Teil 1–3, 06./07.10.).

Herkunft der Teile: Anordnung oben links und Quest rechts nach The Witcher 3, Statuskreise nach Conan Exiles,
Gruppenleisten nach Elden Ring, Zahlen an den Werten nach Horizon, Schnellleiste mit Namen nach ARK/Icarus.
Eigene Formen und Symbole, nichts aus einem Spiel kopiert.

Maße in % der Bildschirmbreite (bei 1920 px: 1 % = 19,2 px). Alle Werte sind Startwerte für den Feinschliff im Spiel.

## 1. Anordnung

| Element | Position | Größe | Inhalt |
|---|---|---|---|
| Siegel-Medaillon | links 2,2 %, oben 2,0 % | Ø 5,6 % (108 px) | rundes Eisen-Medaillon mit Siegel-Zeichen; später Rissbild bei geschwächtem Siegel (Idee, offen) |
| Lebensleiste | links 7,4 %, oben 3,6 % | 18 % × 1,4 % (346 × 27 px) | rot, 4 Kerben, Pfeilende rechts; Zahl „72 / 100“ rechts neben der Spitze |
| Ausdauer | links 9,2 %, oben 5,6 % | 10 % × 0,7 % | gelb, Zahl rechts |
| Statuskreise | links 8,4 %, oben 7,0 % | Ø 2,4 % (46 px), Abstand 0,55 % | Reihenfolge fest: Hunger (ocker), Durst (blau), Temperatur (orange), Nässe (eisblau), Müdigkeit (grau-violett, Augenlid-Symbol, schließt sich mit dem Wert aus `AC_AshFatigue`); Füllung von unten nach Wert; kritisch (< 25 %) = roter Schein |
| Zustände | rechts neben den Statuskreisen, gleiche Höhe | Ø 1,6 % je Symbol | runde Eisen-Symbole in fester Reihenfolge Kalt, Erfrierend, Erschöpft, Blutung, danach ESRPG-Standard (z. B. Vergiftet); nur sichtbar, solange der Zustand wirkt; kein eigenes „Nass“, das zeigt der Nässe-Kreis |
| Gruppe | links 2,4 %, oben 10,6 % | Zeile je Mitspieler | Symbol, Name, Leiste 6 % × 0,4 % (grün); max. 3 Zeilen (Koop 4) |
| Kompass | Mitte, oben 1,2 % | 28 % × 2,6 % | 16 Striche, Buchstaben NW N NO (laufend), Marker: Lager, Mitspieler (grün), Grab, Questziel als gestrichelter Kreis („ungefähr“); keine Gegner |
| Meldung | Mitte, oben 4,6 % | eine Zeile | kursiv, blendet nach 4 s aus; nur Dichte „Voll“ |
| Zeit und Wetter | rechts 2,2 %, oben 2,2 % | Pille | „19:40 · Regen“ + Wettersymbol im Kreis; Tag nur im Tagebuch |
| Quest | rechts 2,2 %, oben 8,6 % | max. 26 % breit, rechtsbündig | Titel in Gold, Versalien; Ziel weiß darunter; zweite Quest blass (65 %) darunter, nur „Voll“ |
| Angeheftetes Rezept | rechts 2,2 %, direkt unter dem Quest-Block | eine Zeile, max. 26 % breit, rechtsbündig | Name + Zutaten-Zähler („Steinaxt · 2 von 3 Zutaten“, grün wenn alles da); nur solange ein Rezept angeheftet ist (Werkbank F), nur Dichte „Voll“ |
| Schnellleiste | Mitte, unten 2,2 % | **9 Plätze + 1 Zusatzfeld** (S7even 07.10., 19:50; vorher 6) à 4,2 % (81 px), Rahmen; Tasten 1–9; Zusatzfeld rechts abgesetzt = **Lichtplatz** (S7even 07.10., 20:30: „10ter Platz für Fackel oder sowas“): Fackel, später Laterne; statt Nummer ein Fackel-Symbol, Taste F nimmt das Licht in die Hand und legt es wieder weg (zurück zum vorigen Platz); kein harter Filter im Slice, leerer Platz zeigt blass das Fackel-Symbol | Nummer oben links, Anzahl unten rechts, Haltbarkeit als Strich, Name darunter (nur „Voll“); aktiver Platz goldener Rand |
| Log | links 2,2 %, unten 2,6 % | bis 3 Zeilen | Aufgesammeltes („+ 6× Stein“) und Berufs-Erfahrung („+2 Erfahrung Holz“), blendet aus |
| Werkzeugkasten | rechts 2,2 %, unten 8,6 % | Kasten | Symbol, Name, Haltbarkeitsstrich des gehaltenen Werkzeugs/der Waffe |
| Tasten | rechts 2,4 %, unten 2,6 % | 3 Zeilen | „Aufheben E · Inventar Tab · Karte M“ (Mana-Sicht Q nach dem Erwachen), Taste als Kästchen; kontextabhängig |
| Gegner | über dem Kopf | Name + Stufe, Leiste 6 % × 0,45 % | nur bei Zielerfassung oder Treffer; keine Boss-Leiste oben |
| Zielpunkt | Bildmitte | Ø 0,45 % (9 px) | weißer Punkt mit Schatten, in Ich- und Dritte-Person gleich |
| Hinweis | Mitte, 57 % Höhe | Kasten | Taste im Kästchen + Text („E Zettel aufheben“) |
| Setz-Hinweis | Mitte, über der Schnellleiste | Kasten | nur während der Platzierung eines Bauteils: Name, „noch 5 im Stapel“, Tasten Leer Setzen · R Drehen · Esc Abbrechen, Flaggen-Hinweis in Rot (Ergänzung 07.10.: Hausteile sind Gegenstände, Fenster-Vorgabe §10) |

Frei bleiben: die Bildmitte (außer Zielpunkt/Hinweis/Gegner), der Streifen zwischen Gruppe und Log links, der
Bereich zwischen angeheftetem Rezept und Werkzeugkasten rechts.

### 1a. Lebensanzeige für U4a (S7even 05.11.2026, ersetzt die Zeilen Siegel, Lebensleiste, Ausdauer, Statuskreise und Zustände oben)

Gewählt nach acht Runden auf der Seite „Ash Lebensanzeige“ (https://claude.ai/artifact/PhPC9QhQBxtmYymyZ3taZs, Fassung „Endfassung“, Notiz „mehr Glimmen bei Gefahr, sonst passt es“). Werte aus `BPC_PlayerStatsComponent`.

| Teil | Position und Größe | Farbe | Sichtbar |
|---|---|---|---|
| Siegel | links 2 %, oben 4 %, Ø 6,4 % (vorher 4,4 %, S7even 08.11. „oben links größer“) | Konzept-Siegel A | immer; glimmt kräftig (Schein 1,6 %, pulst 1,4 s) in der Farbe der Gefahr bei Blutung, Gift, Kälte, Hitze oder einem Wert ≤ 25 |
| Lebenslinie | 0,9 % rechts vom Siegel, 20 % × 0,62 %, goldene Endkappe 0,08 % | `#C8382C`, Trefferspur `#EFE9DC` 78 %, zieht 0,7 s nach | immer; Zahl 0,95 % Oswald rechts daneben |
| Ausdauerlinie | darunter, 15,6 % × 0,42 %, Endkappe | `#D9B24A` | immer, keine Zahl |
| Rauten | Reihe unter den Linien, je 2 %, Abstand 1 %, Zahl 0,7 % darunter | Hunger `#B8933C`, Durst `#4F8FD0`, Kälte `#6FB4E8`, Hitze `#E08A3A`, Gift `#8FB36A`, Luft `#9FD3E6`; Füllung = Stand | Hunger oder Durst < 50, Temperatur < 5 °C oder > 32 °C, Gift > 0, Luft nur unter Wasser; pulst ab ≤ 25; Ein- und Ausblenden 0,4 s |
| Zustände | hinter den Rauten, feiner Trennstrich, je Ø 1,75 % | Farbe des Zustands | solange er wirkt |

- Kein Gewicht, kein Schaden, keine Rüstung im HUD (S7even 05.11.); sie stehen im Inventar unter der Figur.
- Ausdauer nicht an der Figur (S7even 05.11.). Keine Statuskreise mehr, Müdigkeit kommt ab U6 als Raute.
- Maße oben links seit 08.11. um rund ein Drittel größer (Stilseite Runde 2, alle Teile im selben Verhältnis). Die Zahl am Leben liegt damit mit 0,95 % wieder über der Untergrenze aus §3.

**Schnellleiste für U4a bestätigt (S7even 05.11.2026, Seite „Ash Schnellleiste“ https://claude.ai/artifact/5wW7xH4atNiytf6unmVUBK, Fassung „Nach der Vorgabe vom Oktober“):** genau die Zeile „Schnellleiste“ in §1 (9 Plätze à 4,2 %, Nummer, Anzahl, Haltbarkeit, goldener Rand, Name darunter, Lichtplatz F abgesetzt), dazu eine Brennleiste unter dem Lichtplatz, solange das Licht brennt. In den Plätzen stehen die **echten Gegenstandsbilder** (Item-Icons aus U3a), keine Strichsymbole. Dieselbe Leiste steht in allen Fenstern an derselben Stelle (Herstellen Fassung 4).

## 2. Dichte

- **Voll** (Standard): alles oben.
- **Schlank** (Einstellung, Seite „Spiel“ in den Einstellungen, Fenster-Vorgabe §17): Meldung, zweite Quest, Platznamen und die fünf inaktiven
  Schnellplätze ausgeblendet; Statuskreise nur bei Änderung oder kritisch; Zahlen bleiben. Zustände bleiben in allen
  Dichten sichtbar, weil sie nur bei Wirkung erscheinen.
- **Aus**: nur Zielpunkt, Hinweis, Gegner. Umschalten über die Einstellung „HUD-Dichte“ (Fenster-Vorgabe §17); ~~ESRPG `ToggleHUD` auf Tab~~ geht seit 07.10. nicht mehr, weil Tab das Inventar öffnet – eine Schnelltaste für „Aus“ ist offen (Vorschlag H, Entscheidung S7even).

## 3. Optik

- **Schrift:** Titel/Zahlen `Oswald` 500, Fließtext `Source Sans 3` 400/600, Erzähltext (Tagebuch, Schlafblende, Slice-Ende, Zettel) `Cormorant Garamond` 400 (alle drei OFL; Umlaute prüfen, Englisch braucht ~30 % mehr Platz, Felder mit Umbruch).
- **Schriftgröße** (in % der Bildschirmbreite, Klammer = 1080p): Grundgröße 1 em = 1,0 % (19 px), darauf beziehen sich die em-Angaben der Fenster-Vorgabe; Zahlen an Leisten 1,0 % (19 px), Quest-Titel 1,15 % (22 px), Quest-Ziel 0,95 % (18 px), Meldung 1,2 % (23 px), Log 0,9 % (17 px), Gegner-Name und -Stufe 0,9 % (17 px), Platznamen und Tastenhinweise 0,8 % (15 px); Untergrenze im HUD 0,8 % = 15 px; die Einstellung „Textgröße“ (Fenster-Vorgabe §17) skaliert die Grundgröße.
- **Farben:** Text `#EFE9DC`, Nebentext `#C9C2B4`, Gold `#D9A84A`, Leben `#C8382C`, Ausdauer `#D9B24A`, Hunger ocker (= Ausdauer-Gelb gedämpft), Durst `#4F8FD0`, Wärme `#E08A3A`, Kälte/Nässe `#6FB4E8`, Erfahrung `#8FB36A`, Kasten `rgba(8,8,10,.6)`, Linie `rgba(255,255,255,.35)`.
- **Leisten:** dunkler Grund, 1 px schwarzer Rand, 1 px heller Innenrand, Füllung mit leichtem Glanz oben; Lebensleiste mit Pfeilende und Kerben; nie dicker als 1,4 %.
- **Text:** ohne Kasten, Schlagschatten `0 1px 2px schwarz`; Kästen nur für Quest-Liste, Werkzeug, Hinweis.
- **Symbole:** eine Linienstärke, weiß, 24er-Raster; Quelle `Craft Resources Icons` (migrieren) oder eigene; keine Emoji.
- **Ton:** kurze Materialklänge (Leder, Eisen, Pergament), kein Piepen.

### 3a. Fensterstil „Schlank“ (S7even 08.11.2026, gilt für alle Fenster)

Gewählt auf der Seite „Ash Oberfläche Stil“ (https://claude.ai/artifact/YPdLRi5Ldsz6RvJ85RyWkF): Runde 1 „Geschmiedet“, Runde 2 Fassung **A3 Schlank**. Gilt für **alle** Fenster, auch die nicht auf der Seite gezeigten: HUD, Inventar, Herstellen, Kisten und Stationen, Hauptmenü, Lobby, Spielstände, Pause mit Hilfe, Einstellungen, Karte, Händler, Credits, Bau-Fenster, Hinweise und Tooltips, Meldungen sowie jedes spätere Fenster. Anordnung und Inhalte bleiben wie in U4a/U4b entschieden; nur die Optik folgt dieser Liste. Maße in % der Bildbreite (1 em = 1 %).

| Teil | Optik |
|---|---|
| Farben | Messing `#C9963E`, Messing hell `#F0CF7A`, Titel `#E6C784`, Text `#ECE4D2`, Nebentext `#B5AB97` (ergänzen die Farben oben; Leben, Ausdauer, Rauten bleiben) |
| Fenster | Grund von `rgba(14,12,11,.8)` oben nach `rgba(8,8,8,.66)` unten, das Spielbild scheint durch; kein äußerer Rand. Innen feine Doppellinie: 0,06 em Messing 55 %, dann 0,28 em dunkel `rgba(12,11,10,.78)`, dann 0,05 em Messing 22 %. Weicher Schatten 2 em, 40 % schwarz |
| Ecken | Zierecke an allen vier Ecken, 2 em groß: Messinglinie mit Rundbogen, feine zweite Linie innen, kleiner Bogen an beiden Enden, Raute in der Spitze, Farbe `#E9C77E` |
| Titel | Großbuchstaben, Sperrung 0,18 em, Farbe `#E6C784`, dunkler Schein; darunter Zierlinie aus Messing 75 %, an beiden Enden ausgeblendet, mit Raute (0,44 em) in der Mitte |
| Fächer | Grund `rgba(10,9,8,.45)`, Linie 0,05 em Messing 32 %; unter der Maus und gewählt: Rand Messing hell, innerer Schein, Fach hebt sich 0,06 em |
| Knöpfe | fast durchsichtig `rgba(10,9,8,.3)`, Linie 0,05 em Messing 55 %, Schrift Messing hell; unter der Maus heller Rand und Schein; Hauptknopf voll Gold (`#ECC777` → `#A8782B`) mit dunkler Schrift |
| Menüband links | Verlauf von 92 % schwarz nach durchsichtig rechts; senkrechte feine Doppellinie (Messing 60 % / 25 %) bei 86 % der Bandbreite; gewählter Eintrag mit Raute davor und feiner Unterlinie (7 em, Messing 65 %) |
| Reiter | gewählter Reiter Messing hell mit kleiner Raute darunter |
| HUD-Linien | feiner Messingsaum um Lebens- und Ausdauerlinie, Endkappe als Raute |
| Öffnen | Fenster ziehen von der Mitte zu den Seiten auf, 0,6 s, Teile gestaffelt je 70 ms |

- **Schriften (S7even 08.11.):** `Cinzel` (OFL) für Fenstertitel, Menüeinträge, Schriftzug und Untertitel im Menüband und den Hauptknopf; Oswald 500 für Knöpfe, Tasten, Werte und Zahlen; Source Sans 3 für Fließtext und Zeilen. Einzelwerte in §3b.
- **Umsetzung:** im U4b-Chat über die Bausteine `WBP_AshWindowFrame` (Fenster, Ecken, Titel), `WBP_AshMenuBand`, `WBP_AshMenuItem` und `WBP_AshSettingRow`, in einem Durchgang; HUD und U4a-Fenster ziehen über dieselben Bausteine nach.

### 3b. Werte je Baustein (A3, zum Einbauen ohne Rückfrage)

Pixel bei 1920 × 1080 (UMG-Bezugsgröße, DPI-Faktor 1,0; 1 % Bildbreite = 19,2 px). Farben als Hex mit Deckkraft in Klammern. Schriften (S7even 08.11.): **Cinzel** für das Große (Fenstertitel, Menüeinträge, Schriftzug ASH, Untertitel im Band, Schrift des Hauptknopfs), **Oswald 500** für das Kleine (Knöpfe, Tasten-Kästchen, Werte, Zahlen), **Source Sans 3** für Fließtext und Zeilen. Cinzel (OFL) führt U4b nach `/Game/Ash/UI/Style` ein, samt Eintrag in `docs/reference/lager-lizenzen.md`. Schatten in UMG ohne Weichzeichnung: Versatz (0, 1), Farbe `#000000` (90 %). Werte mit „abgeleitet“ standen nicht auf der Stilseite und folgen den gezeigten Teilen.

**`WBP_AshWindowFrame`**

| Teil | Wert |
|---|---|
| Grund | senkrechter Verlauf `#0E0C0B` (80 %) oben → `#080808` (66 %) unten |
| Innenlinie 1 | 1 px `#C9963E` (55 %), bündig am Rand |
| Zwischenstreifen | 4 px `#0C0B0A` (78 %) |
| Innenlinie 2 | 1 px `#C9963E` (22 %), also 5–6 px vom Rand |
| Äußerer Rand | keiner |
| Schatten außen | `#000000` (40 %), 38 px weich (Bild `T_AshShadowSoft` als 9-Slice oder weglassen, wenn kein weicher Schatten möglich) |
| Innenabstand | 21 px |
| Ecken | 38 × 38 px, 2 px über den Rand nach außen; eine Textur (SVG unten, als PNG 128 × 128 einführen), für die anderen Ecken gespiegelt (Scale −1) |
| Titel | Cinzel 500, 15 px, Großbuchstaben, Letter Spacing 180, `#E6C784`, Schatten wie oben |
| Titel-Zierlinie | 11 px unter der Schriftlinie, 1 px hoch, volle Breite; Verlauf waagerecht: 0 % `#C9963E` (0 %) → 18 % `#C9963E` (75 %) → 82 % `#C9963E` (75 %) → 100 % (0 %); Abstand zum Inhalt 17 px |
| Titel-Raute | 8 × 8 px, 45° gedreht, mittig auf der Zierlinie, Füllung `#16130F`, Rand 1 px `#F0CF7A` |
| Fach (Slot) | Grund `#0A0908` (45 %), Rand 1 px `#C9963E` (32 %); Maus/gewählt: Rand 2 px `#F0CF7A`, Schein `#D9A84A` (45 %), 1 px nach oben; Übergang 0,15 s |
| Knopf | Oswald 500, 13 px, Großbuchstaben, Letter Spacing 60, Innenabstand 7 / 11 px; Grund `#0A0908` (30 %), Rand 1 px `#C9963E` (55 %), Schrift `#F0CF7A`; Maus: Rand 2 px `#F0CF7A`, Schein `#D9A84A` (40 %); gedrückt 1 px nach unten; Übergang 0,15 s |
| Hauptknopf | Cinzel 600, 13 px, sonst wie Knopf; Verlauf `#ECC777` → `#A8782B` senkrecht, Schrift `#1A130A`, Oberkante 1 px `#FFF0C8` (60 %) |
| Öffnen | 0,6 s; Deckkraft 0 → 1 und Aufdecken von der Mitte (links und rechts gleichzeitig, z. B. Masken-Parameter am RetainerBox 0 → 1); Kurve cubic-bezier(0,3; 0,7; 0,2; 1), als Schlüssel: 0 s = 0, 0,15 s = 0,65, 0,3 s = 0,92, 0,45 s = 0,99, 0,6 s = 1; Kinder gestaffelt, je Index 0,07 s später |

Ecke (oben links; Farbe `#E9C77E`):

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><g fill="none" stroke="#e9c77e" stroke-linecap="round"><path d="M2.5 46V11a8.5 8.5 0 0 1 8.5-8.5H46" stroke-width="2.2"/><path d="M8 46V17a9 9 0 0 1 9-9h29" stroke-width=".9" opacity=".55"/><path d="M2.5 27c6 0 9.5 3.5 9.5 9.5M27 2.5c0 6 3.5 9.5 9.5 9.5" stroke-width="1.3"/><path d="M7 3 11 7 7 11 3 7z" fill="#e9c77e" stroke="none"/></g></svg>
```

**`WBP_AshMenuBand`**

| Teil | Wert |
|---|---|
| Größe | links, volle Höhe, 27 % Breite (518 px); Innenabstand oben/unten 61 px, seitlich 50 px |
| Grund | waagerechter Verlauf `#080808`: 0 % (92 %) → 75 % (80 %) → 100 % (0 %) |
| Doppellinie | senkrecht bei 86 % der Bandbreite, von 7 % bis 93 % der Höhe; links 1 px `#C9963E` (60 %), 4 px Abstand, rechts 1 px `#C9963E` (25 %) |
| Siegel | 88 px breit, oben |
| Schriftzug ASH | Cinzel 500, 63 px, Letter Spacing 200, Verlauf senkrecht `#F6DD9E` → `#C08F3A` (55 %) → `#6E4E1D`, Schatten wie oben; 8 px unter dem Siegel |
| Untertitel | Cinzel 400, 14 px, Großbuchstaben, Letter Spacing 200, `#B5AB97`, 7 px darunter |
| Menüliste | 50 px unter dem Untertitel, 27 px eingerückt, Abstand zwischen Einträgen 19 px |

**`WBP_AshMenuItem`**

| Teil | Wert |
|---|---|
| Text | Cinzel 600, 24 px, Großbuchstaben, Letter Spacing 140, `#C9BFA9` |
| Maus / gewählt | Text `#F0CF7A`, Schatten `#F0CF7A` (35 %) |
| Raute | nur bei Maus/gewählt: 8 × 8 px, 45°, `#F0CF7A`, 22 px links vom Text, 7 px unter der Oberkante |
| Unterlinie | nur gewählt: 134 px breit, 1 px `#C9963E` (65 %), 6 px unter dem Text, links bündig |
| Zusatzzeile | Source Sans 3 400, 12 px, `#B5AB97`, ohne Großbuchstaben |
| Taste (abgeleitet) | Kästchen wie Knopf: Rand 1 px `#C9963E` (55 %), Grund `#0A0908` (30 %), Oswald 500 13 px `#F0CF7A`, Innenabstand 2 / 6 px, 12 px rechts vom Text |
| Übergang | 0,15 s |

**`WBP_AshSettingRow`** (abgeleitet von den Listenzeilen der Stilseite)

| Teil | Wert |
|---|---|
| Zeile | Source Sans 3 400, 15 px, `#ECE4D2`; Innenabstand 7 / 10 px; Trennlinie unten 1 px `#FFFFFF` (6 %) |
| Maus / gewählt | Grund waagerechter Verlauf `#C9963E` (24 %) → (0 %); gewählt: Text `#F0CF7A`, Raute 7 × 7 px `#F0CF7A` 8 px links der Zeile |
| ‹ Wert › | Wert Oswald 500 15 px `#ECE4D2`, Breite fest 160 px mittig; Pfeile ‹ › 15 px `#F0CF7A`, Maus: Schatten `#F0CF7A` (35 %) |
| Schieber | Spur 160 × 4 px `#000000` (45 %) mit Saum 1 px `#C9963E` (45 %); Füllung `#C9963E`; Griff Raute 10 × 10 px `#F0CF7A`; Zahl rechts Oswald 500 15 px |
| Übergang | 0,15 s |

## 4. Abbildung auf ESRPG (für die Umsetzung, Paket 13 bzw. früher)

| HUD-Teil | Quelle | Weg |
|---|---|---|
| Leben, Ausdauer, Zahlen | `UI_CharacterState` (Funktionen `UpdateHealth/Energy`) | Kind-Widget mit neuer Optik, gleiche Werte; Hunger/Durst-Balken ausblenden |
| Statuskreise | `BPI_Player.GetCharacterHunger/Thirst_BPI`, `AC_AshTemperature`, `AC_AshWater` (Nässe) | neues `WBP_AshStatusRings` |
| Gruppe | Spielerliste im GameState, Leben über `BPI_Player` | neues `WBP_AshParty` (nur Client) |
| Kompass | Spieler-Yaw, Marker-Positionen (Lager/Flagge, Mitspieler, Grab, Questziel) | neues `WBP_AshCompass`; ESRPG `UI_Minimap` bleibt aus |
| Zeit/Wetter-Pille | `WBP_AshSurvivalInfo` (heute Text) | umbauen auf Pille mit Symbol (Beschluss Wetter E2); die Müdigkeit aus `WBP_AshSurvivalInfo` wandert in den fünften Statuskreis |
| Zustände | ESRPG `ActiveStatusEffectsBox` in `UI_HUD` | Kind-Widget nur verschoben und umgefärbt, Symbole aus Paket 13 (Plan Teil 2 Task 6) |
| Quest | `UI_ActiveQuests` | Kind-Widget, Titel/Ziel umgefärbt, zweite Quest blass |
| Angeheftetes Rezept | Rezeptzeile aus der ESRPG-Bauplantabelle (`DT_Blueprints`, RequiredItems), Bestand über `BP_ContainerComponent.CheckRequiredItems`/`GetItemList` des Spieler-Inventars (wie `UI_SelectedBlueprintInfo`) | neues `WBP_AshPinnedRecipe`, nur Client; Anheften siehe Fenster-Vorgabe §5 |
| Schnellleiste | `UI_Hotbar` | Kind-Widget: Nummer, Anzahl, Haltbarkeit, Name |
| Log | `PickedItemsBox`, `AddEventMessage` | Position unten links, Serifen-Kursiv raus, Symbol + Text |
| Werkzeugkasten | Ausrüstung über `BPI_Player` | neues kleines Widget |
| Tasten | ESRPG `UI_InteractionSwitcher` + eigene Kontextliste | Kind-Widget |
| Gegner | `UI_WorldCharacterState` | Kind-Widget, nur bei Zielerfassung (`AC_AshLockOn`) |
| Dichte | `BP_AshSettingsSave` (Slot „AshSettings“), neue Variable `AshHudDensity` + Setter in `BFL_AshSettings` | Umschalter in den Ash-Einstellungen (Fenster-Vorgabe §17) |

Regel aus dem Plan bleibt: ESRPG-Logik nicht anfassen, nur Kind-Widgets, Texturen und Materialien.

## 5. Offen (nächste Runden)

1. **Fenster und Menüs:** erledigt 06./07.10. (Inventar 17, Tagebuch 18, Karte 19, Werkbank 20, Spiel-Fenster, Hauptmenü bis Slice-Ende) in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md`; offen bleibt dort nur §20.
2. ~~Dichte als Einstellung oder fest „Voll“.~~ erledigt 07.10. (Menü-Runde, Einstellungen = Vorschlag 8): Dichte ist eine Einstellung (Voll · Schlank · Aus, Standard Voll), Feld `AshHudDensity` im Ash-Slot „AshSettings“, siehe Fenster-Vorgabe §17.
3. Welt-Mana: nur in der Mana-Sicht (Glut-Rahmen) oder dauerhaft klein. → Plan Paket 13 Task 3: nur in der Mana-Sicht (`WBP_AshManaFrame`).
4. Siegel-Risse im Medaillon und Kompass (Idee aus der Ideensammlung).
5. Schriftprobe mit Umlauten im Spiel; Alternative zu Oswald, falls zu „modern“.
6. Zeitpunkt: HUD-Umsetzung in Paket 13 (seit 07.10. das Interface-Paket, Plan `docs/archiv/vor-umps/superpowers/plans/2026-10-07-ash-interface-paket13.md`); die vorher entstehenden Fenster (Berufe, Fertigkeiten) bekommen schon Kasten-, Schrift- und Farbwerte aus Abschnitt 3.
