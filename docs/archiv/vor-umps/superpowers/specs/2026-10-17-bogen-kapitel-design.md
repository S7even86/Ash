# Bogen-Kapitel: eigener Bogen auf Faust-Niveau – Entwurf

Stand 17.10.2026. Entscheidungen S7even (17.10., Fragerunde im Chat „Waffen“). Vorgänger: Bogen-Animationen 13.10.
(`2026-10-13-bogen-animationen-design.md`, gebaut und geprüft; Übersicht `docs/reference/bogen-dateien.md`). Ablauf „Neue Waffe“
(Anleitung §41.3) und Kampf-Schritte je Waffe gelten. Stil: Crimson Desert (Wucht, geerdet, wenig Anzeigen).
S7even zieht den Bogen vor das Einhand-Kapitel (Reihenfolge vom 14.10. war Einhand → Bogen).

## Ziel

Der Spieler bekommt einen eigenen Bogen statt des ESRPG-Bogens: flüssig in Bewegung, spürbar beim Spannen und Treffen, mit Bogen-Schlag,
Spezialpfeilen und zwei Bogen-Fähigkeiten, in Schulter- und Ich-Sicht, im Koop gleich sichtbar. Fünf Runden, nach jeder ein Handtest.

## Entscheidungen (17.10.)

| Nr. | Frage | Entscheidung |
|---|---|---|
| 1 | Umfang | alle vier Bereiche (Gefühl, Fehler, Bewegung, Ich-Sicht) + Fähigkeiten aus dem Archery-Paket |
| 2 | Reihenfolge | wie beim Faustkampf: Fehler → Bewegung → Gefühl → (Fähigkeiten) → Ich-Sicht |
| 3 | Tempo | gesenkt normal schnell, beim Zielen langsam (Bogen-Satz) |
| 4 | Drehung | mit Bogen in der Hand **immer** zur Kamera, auch gesenkt (bleibt wie 13.10.) |
| 5 | Bogen-Schlag | Linksklick ohne Zielen; kein Schuss aus der Hüfte |
| 6 | Spannen | stufenlos bis voll (~1 s) + Zittern nach ~4 s voll gespannt |
| 7 | Pfeil im Gegner | bleibt sichtbar stecken, landet bei Tod in der Beute |
| 8 | Ich-Sicht | erst Vergleichsbilder (3 Varianten), dann Wahl |
| 9 | Bauweg | **Weg C**: ESRPG-Bogen für den Spieler ganz ersetzen |
| 10 | Banditen | behalten vorerst den ESRPG-Bogen (bis Gegner-/KI-Kapitel) |
| 11 | Animationen | alle aus `Bow_MocapAnimPack` (Mischräume, Aim Offsets usw.) |
| 12 | Abgucken (Third Person Archery) | Bogen biegt sich + Köcher, Zeitlupe beim Zielen, Spezialpfeile + Pfeilregen |
| 13 | Zeitlupe im Koop | allein echte Zeitlupe, mit Mitspieler nur „Fokus“ für den Schützen |
| 14 | Spezial | Feuerpfeil, Giftpfeil, Pfeilregen, Mehrfachschuss |
| 15 | Auswahl | beim Zielen Mausrad = Pfeilart, Taste R = Schussart |

Nicht im Kapitel (abgewählt oder später): Flugbahn-Vorschau, „kann nicht treffen“-Anzeige, Schadenszahlen, Schnellfeuer,
Zielen per Umschalten, schwere Bogen-Schläge (`Bow_Melee0x_Hard`), Ausdauer-Kosten fürs Spannen (Ausdauer-Kapitel), Banditen-Bogen.

## Aufbau (Weg C)

**Neu, nur für den Spieler:**
- **`AC_AshBogen`** (Komponente an der Figur, Muster wie `AC_AshHolster`/`AC_AshDodge`): Zustand *bereit / zielen / spannen /
  gespannt / Schlag*, Spann-Anteil 0–1, Zielrichtung, gewählte Pfeilart und Schussart, Abklingzeiten. Spann-Anteil, Zustand und
  Zielrichtung (Gier + Neigung) sind repliziert – behebt „Gäste sehen keine Gier“. Schuss und Schlag entscheidet der Server
  (Server-Aufruf mit Zielrichtung und Spann-Anteil), Montagen gehen an alle.
- **`BP_AshPfeil`**: eigenes Geschoss (nicht mehr Kind von ESRPG `BP_Projectile_Arrow`). Übernimmt die Regeln aus Paket 7c (steckt in
  der Wand, Bruch 10 %/25 %, 600 s liegen, aufheben als Gegenstand der richtigen Pfeilart) und die Pfeilarten-Faktoren der
  Werkzeug-Leiter (Holz, Eisen 1,5, Stahl). `BP_AshArrowProjectile` bleibt für die Banditen.
- **`Tools/ash_tables/ash_boegen.csv`**: je Bogen Spannzeit, Kraft (Schadens-Faktor), Pfeil-Tempo. Start: alle vier gleich
  (`Weapon_Bow`, `Ash_Bow_Hunter`, `Ash_Bow_Long`, `Ash_Bow_Legend`).

**Bleibt ESRPG** (gehört nicht zum Bogen): Inventar, Schnellleiste, Pfeil-Abzug, Haltbarkeit (−1 je Schuss), Schadens-System mit
Erfahrung (Fernkampf), Status-Effekte, Halterung/Ziehen (`AC_AshHolster`, Art 4).

**Weiche:** Bogen in der Hand → rechte/linke Taste (und beim Zielen Mausrad/R) an `AC_AshBogen`, sonst ESRPG wie bisher (Muster der
Werkzeug-Weiche). Eintrag in `docs/archiv/esrpg/esrpg-changes.md`. Haltung 4 kommt aus `AC_AshBogen` statt aus der Namensprüfung „bow“ (die
dreifache Namensprüfung entfällt). Der ESRPG-Bogen bleibt im Projekt, gelöscht wird er erst mit dem Banditen-Umbau (ESRPG-Abbau 0009).

## Runde 1 – Kern und Fehler

- **Bedienung:** rechte Taste halten = zielen (Schulterkamera wie heute), langsames Gehen mit Bogen-Satz. Beim Zielen linke Taste halten =
  spannen, loslassen = Schuss. Loslassen unter 0,25 Spannung = kein Schuss, kein Pfeil verbraucht. Rechte Taste loslassen beim Spannen =
  Abbruch. Spann-Anteil wirkt schon als einfacher Faktor auf Tempo und Schaden (Feinheiten Runde 3).
- **Bewegung gesenkt:** Beine aus der normalen Bewegung, Tempo wie ohne Waffe, Figur zur Kamera gedreht (Entscheidung 4), Oberkörper ab
  `spine_01` = `Bow_Patrol_Act_Idle01`. **Erster Schritt der Runde:** Bildserie seitwärts/rückwärts bei Lauftempo mit der normalen
  Bewegung. Sieht sie schlecht aus, entscheidet S7even den Ersatz (z. B. Bogen-Satz schneller abspielen).
- **Zielen:** Beine `BS_AshBogen_St/Cr`, Zielhaltung `AO_AshBogen_St/Cr` (geduckt jetzt mit `AO_Cr`), Tempo `AshBogenTempo` 200 cm/s.
- **Sprint:** `Bow_Sprint`; geduckt mit gesenktem Bogen = normale Duck-Bewegung + Bogen-Oberkörper (behebt „geduckt sprinten spielt
  stehendes Bow_Sprint“).
- **Schuss:** `Bow_St/Cr_Shoot_Light`, Pfeil liegt beim Spannen an den Händen (`AshBogenPfeil` weiter nutzen).
- **Prüfungen** (`Tools/check_bogen.py`, RED→GREEN, je Runde ≤ 5 Play-Läufe, Bildschirm an): `tempo` (gesenkt ≈ Lauftempo, zielen
  200), `schuss` (Pfeil fliegt, −1 Pfeil, −1 Haltbarkeit), `abbruch` (kein Pfeil verbraucht), `duck` (Cr-Animationen), `pfeilarten`
  und `stecken` auf `BP_AshPfeil` umgestellt, `koop` (2 Fenster: Gast sieht Zielrichtung, Pfeil steckt in beiden Welten ≤ 5 cm gleich).
  Alte Bogen-Prüfungen in `check_gasp_bewegung.py` auf den neuen Weg umstellen; Bogen-Teil von `halter_werkzeug_bew` auf
  `Bow_*_TakeUp` (seit 13.10. alt-rot).
- **Handtest 1.**

## Runde 2 – Bewegung

- **Bogen-Schlag:** Linksklick ohne Zielen, Kombo `Bow_Melee01` → `02_Light` → `03_Light` → `04_Light` → `05_Light` nach dem
  Kombo-Muster des Faustkampfs (Puffer, Abbruch-Punkt, Marken TraceDamage/ContinueAttack). Wenig Schaden, Rückstoß mit den
  Faust-Werten (Abstand schaffen, z. B. gegen den Wolf).
- **Ausweichen:** hinten/links/rechts `Bow_St/Cr_Dodge_B/L/R` (Weg und Ausdauer wie der normale Ausweichschritt), vorn die normale
  Rolle. Ausweichen beendet Spannen.
- **Treffer-Reaktion:** `Bow_St_Hit_Ligjt_*`/`Bow_St_Hit_Hard_*` (4 Richtungen), geduckt `Bow_Cr_Hit_*`. Treffer bricht Spannen ab.
- **Tod:** `Bow_St/Cr_Death_F/B/L/R`, danach wie heute (Grab-Regel).
- **Betäubung:** `Bow_St/Cr_Stun_Start/Loop/End`, wo die Figur heute schon betäubt wird.
- **Drehen auf der Stelle:** im Stand, Kamera > ~70° weg → `Bow_*_Idle_Turn90L/R` bzw. `Turn180` statt Rutschen.
- **Prüfungen:** `schlag` (3er-Kombo trifft Puppe, Rückstoß), `ausweichen` (3 Richtungen, vorn Rolle), `treffer` (bricht Spannen ab),
  `drehen` (90°/180°), Bildserie Tod. **Handtest 2.**

## Runde 3 – Gefühl

- **Spannen:** voll nach der Spannzeit des Bogens (~1 s); Tempo, Reichweite, Schaden wachsen stufenlos von 0,25 bis 1.
- **Starker Schuss:** ab 0,9 `Bow_St/Cr_Shoot_Hard` + Ton „Sehne schwingt nach“; darunter leichter Schuss, leiserer Ton.
- **Töne:** ESRPG-Bogentöne (`/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Ranged/Bow/…`: Pfeil einlegen, Sehne Start/Ende,
  Schuss 1–5, Saitenschwingen), gesteuert von `AC_AshBogen`.
- **Zittern:** voll gespannt > ~4 s → Zielhaltung und Kamera wackeln zunehmend; nach 8 s lässt die Figur ab, Pfeil nicht verbraucht.
- **Kamera-Ruck** beim Loslassen über `BP_AshTrefferStoss` (eigener Faktor, stärker beim starken Schuss). Kein Einfrieren beim Treffer.
- **Pfeil steckt im Gegner:** am getroffenen Knochen, bewegt sich mit, repliziert; höchstens 8 je Gegner (älteste verschwinden); bei
  Tod in die Beute (Bruch-Chance wie heute).
- **Wucht:** Gegner zuckt je nach Spannung, voll gespannt taumelt er (Rückstoß-/Taumel-Werte aus dem Faustkampf).
- **Kopftreffer:** ~2× Schaden, ESRPG-Kopftreffer-Ton.
- **Treffer-Töne/-Effekte je Material:** Fleisch (Blut), Holz (Splitter), Stein/Metall (Funken, Abprallen). Fehlende Töne → Liste
  gratis/Kauf an S7even, bis dahin Platzhalter.
- **Bogen biegt sich:** die vier Bogen-Modelle bekommen Knochen (Blender-Skript: Griff, je Wurfarm 2, Sehnen-Mitte); Sehnen-Mitte folgt
  der Zieh-Hand, Wurfarme biegen nach Spann-Anteil. Vorbild: Bogen-Animations-Blueprint im Archery-Paket (`Bow_1_Start/End`).
- **Köcher:** an der rechten Hüfte (Rücken trägt den Bogen), zeigt bis 12 Pfeile mit Spitze der gewählten Art. Modell `SM_Quiver` aus
  dem Archery-Paket (Herkunft in `docs/reference/lager-lizenzen.md`). Halter-Sockel richtet S7even aus (§41.1).
- **Zeitlupe / Fokus:** allein: beim vollen Spannen echte Zeitlupe, höchstens 1,5 s auf 40 %, dann 6 s Abklingzeit. Mit Mitspieler:
  „Fokus“ nur lokal für den Schützen (ruhigeres Bild, gedämpfter Ton, Herzschlag, kein Zittern während des Fokus), Welt läuft normal.
- **Prüfungen:** `spannen` (Faktor wächst stufenlos, Schwelle stark), `zittern` (ab 4 s, Abbruch 8 s), `stecken_gegner` (Knochen,
  höchstens 8, Beute), `kopf`, `zeitlupe` (allein Zeitlupe, mit 2 Spielern keine), Bildserie Biegen + Köcher. **Handtest 3**
  (Testraum „Töne · Schritte · Blut“ in `L_AshTests`).

## Runde 4 – Fähigkeiten

- **Abgucken:** erledigt 18.10. ohne Editor → `docs/reference/archery-abgucken.md` (Pfeilregen-Welle mit Trefferliste, Fokus-Sicht per
  Custom Depth + Post-Process, Hindernis-Sperre, Cable-Sehne, `DelayBeforeGravity`). Nichts kopieren außer den Modellen; Effekte in Niagara.
- **Auswahl:** beim Zielen Mausrad = Pfeilart (Holz/Eisen/Stahl/Feuer/Gift, nur vorhandene), Taste R = Schussart (normal/Mehrfach/
  Pfeilregen, nur freigeschaltete). Kleine Anzeige neben dem Fadenkreuz (Pfeil-Symbol + Anzahl, Schussart). Ohne Zielen bleiben
  Mausrad/R wie heute. Ist R belegt, schlägt der Plan eine Ersatztaste vor (S7even entscheidet).

### Tasten ohne Kollision (Vorschlag 18.10., S7even wählt)

Grundsatz: **Der Bogen bekommt keine neue Taste.** Alles Bogen-Eigene gilt nur, solange die rechte Maustaste gehalten wird (Zielen).
Dann fängt `AC_AshBogen` die Eingaben ab, sonst laufen sie wie bisher. So kann nichts mit Bauen, Fenstern oder Hotbar kollidieren.

| Eingabe beim Zielen | Wirkung | Sonst (ohne Bogen oder ohne Zielen) |
|---|---|---|
| Linke Taste halten / loslassen | spannen / Schuss | ESRPG-Hauptaktion |
| Mausrad | Pfeilart wechseln (nur vorhandene) | Bauen: Höhe/Sockel (`BuildingInput`), Karte: Zoom |
| R | Schussart wechseln (nur freigeschaltete) | ESRPG `Reload` – in Ash ohne Schusswaffen ungenutzt, bleibt |
| Leertaste | Sprung; mit Vorteil „Sprungschuss“ Zeitlupe in der Luft | Sprung |
| Shift | bricht das Zielen ab und sprintet (wie Archery `AllowSprintOverwrite`) | Sprint |
| C | geduckt zielen (gibt es schon) | Ducken |
| Voll gespannt halten | Fokus-Sicht blendet sich von selbst ein (kein Tastendruck) | – |

Belegt und tabu: E (Benutzen), F (Licht), V (Kamera), Q (Mana-Sicht nach dem Erwachen; ESRPG-Emote-Menü liegt seit 18.10. auf F1,
S7even: „erstmal auf F1“),
Tab/I/J/K/M (Fenster), 1–9 (Schnellleiste), Ctrl (Tauchen), G (Reparatur im Werkbankfenster). Frei bleiben X, Z, T, B, N, H, Alt,
mittlere Maustaste, Maustasten 4/5 – nur für spätere Kapitel, nicht für den Bogen.

Ausweich-Variante, falls R nicht gefällt: **mittlere Maustaste** = Schussart (liegt am Mausrad, Daumen bleibt frei), oder Mausrad
mit gehaltenem **Alt** = Schussart. Beide ebenfalls nur beim Zielen.

### Fertigkeiten Fernkampf (Vorschlag 18.10., S7even wählt)

Vorteile hängen an der Fertigkeit Fernkampf (Entscheidung 0002: eine Stufe schaltet automatisch frei, kein Punkt, kein Klick).
Erfahrung gibt jeder Treffer, Kopftreffer doppelt. **Passiv** = wirkt von selbst, keine Taste. **Aktiv** = Schussart, mit R gewählt.

| Stufe | Vorteil | Art | Wirkung | Anlehnung |
|---|---|---|---|---|
| 2 | Ruhige Hand | passiv | Zittern erst nach 6 s statt 4 s, Ablassen nach 10 s | Runde 3 „Zittern“ |
| 3 | Schneller Spanner | passiv | voll gespannt in 0,8 s statt 1 s; Montage-Tempo wie Archery `DrawChangesPlayRate` | Archery Spann-Timeline |
| 4 | Mehrfachschuss | aktiv | 3 Pfeile im Fächer ±8°, je 70 % Schaden, verbraucht 3, 8 s Abklingzeit | – |
| 5 | Sprungschuss | passiv | beim Schuss in der Luft 1 s Zeitlupe (allein) bzw. Fokus (Koop); Archery macht Zeitlupe „nur in der Luft“ | Archery `IsFalling` |
| 6 | Pfeilsparer | passiv | Pfeile aus Holz/Eisen zerbrechen seltener (Bruch-Chance halbiert), mehr Beute aus Kadavern | Runde 3 Bruch |
| 7 | Pfeilregen | aktiv | Zielmarke am Boden ≤ 40 m, nach 1 s 10 Pfeile in 4 m Umkreis, Welle mit Trefferliste, verbraucht 5, 30 s Abklingzeit | Archery Rain of Arrows |
| 8 | Durchschuss | aktiv | voll gespannter Pfeil durchschlägt den ersten Gegner und trifft dahinter weiter (höchstens 2 Ziele, zweiter 50 %); 12 s Abklingzeit | – |
| 9 | Jägerblick | passiv | Fokus-Sicht zeigt zusätzlich Tiere und Spuren in 30 m leicht umrissen (Custom Depth, dezent, kein Wärmebild) | Archery Heat Vision |
| 10 | Weitschuss | passiv | Pfeile fallen später (`DelayBeforeGravity` 0,3 s), Reichweite +25 % | Archery `DelayBeforeGravity` |

Für den Slice reichen Stufen 2–7 (sechs Vorteile, davon zwei aktiv). Durchschuss, Jägerblick und Weitschuss sind Reserve für später.

Abgleich Enshrouded (18.10., `reference/fremde-spiele-analyse.md` §3.5): dort ist Mehrfachschuss ein Zufall je Schuss (20 %), nicht wählbar;
„Bee Sting“ (gespannter Bogen bremst den Fall, Schuss gibt Schub, kostet Ausdauer) wäre eine Alternative zu Sprungschuss Stufe 5;
Pfeilart-Wechsel nur mit gezogenem Bogen bestätigt unser Tasten-Muster. Varianten für Stufe 4/5, S7even wählt:
Mehrfachschuss **wählbar mit Abklingzeit** (Vorschlag) oder **Zufall je Schuss ohne Taste** (Enshrouded); Sprungschuss als
**Zeitlupe/Fokus** (Vorschlag) oder **Fall bremsen + Schub gegen Ausdauer** (Enshrouded).
Nicht vorgesehen: Zielhilfe (nur Gamepad), Schadenszahlen, Flugbahn-Vorschau (abgewählt oben).

### Welche Vorteile sinnvoll sind und wie wir begrenzen (Vorschlag 18.10.)

**Sieb:** Ein Vorteil bleibt nur, wenn man ihn beim Spielen *merkt* (keine reinen Prozent-Boni wie Enshrouds Marksman/Sniper), er im
Koop nichts kaputt macht und keine neue Taste braucht. Übrig bleiben für den Slice:

| | Vorteil | warum |
|---|---|---|
| passiv | Ruhige Hand (2), Schneller Spanner (3), Pfeilsparer (6) | spürbar beim Spannen und im Beutel, kein UI |
| passiv | Sprungschuss (5) – Variante Bee Sting (Fall bremsen, Schub, Ausdauer) | Bewegung, passt zum Ausdauer-Kapitel; Zeitlupe gibt es schon über den Fokus |
| aktiv | Mehrfachschuss (4), Pfeilregen (7) | die zwei, die eine Entscheidung im Kampf sind |

Gestrichen oder später: Weitschuss (zu unsichtbar; Reichweite lieber über Bogen-Stufe Jagd/Lang/Legendär), Jägerblick (ins Jagd- oder
Schleich-Kapitel), Durchschuss (Reserve, erst wenn eine dritte Schussart gebraucht wird).

**Begrenzung:**
1. **Passive Vorteile nicht begrenzen.** Sie schalten sich mit der Fernkampf-Stufe von selbst frei (Entscheidung 0002), kein Punkt,
   keine Wahl – das ist der Unterschied zu Enshrouded und spart ein ganzes Fenster. Grenze ist allein die Stufe (Slice: bis 7).
2. **Aktive Schussarten begrenzen, und zwar am Bogen:** jeder Bogen hat Plätze für Schussarten – Jagdbogen 1, Langbogen 2,
   legendärer Bogen 2 + eine eigene (später). R schaltet nur durch *normal + die eingesteckten* Schussarten, nie durch mehr als drei
   Einträge. Freigeschaltete Schussarten steckt man im Fertigkeiten-Fenster (K) beim Bogen ein; ohne freien Platz bleibt die Schussart
   gelernt, aber nicht nutzbar. So bekommt der Langbogen seinen Sinn, und das Wechseln bleibt mit einer Taste bedienbar.
3. Im Slice merkt man die Grenze nur beim Jagdbogen (eine Schussart). Wer Pfeilregen *und* Mehrfachschuss will, braucht den
   Langbogen – ein Grund, ihn zu bauen.
4. Alternative ohne Bogen-Bindung: zwei feste Plätze „Schussart 1/2“ im Fertigkeiten-Fenster für alle Bögen. Einfacher, aber die
   Bögen bleiben austauschbar.
5. **Dritte Variante (Idee S7even 18.10.): Schussarten in der Aktionsleiste 1–9** wie Gegenstände. Bogen in der Hand, Zahlentaste →
   Schussart aktiv und im Feld hervorgehoben, nochmal → normal; Abklingzeit läuft im Feld. Kein R nötig, Grenze ergibt sich aus dem
   Platz in der Leiste, gleiche Bedienung wie später Zauber. Haken: die ESRPG-Leiste wechselt sonst den Gegenstand in der Hand –
   Schussart-Felder brauchen einen Haken im Leisten-Aufruf (Bogen bleibt in der Hand); Zahlentasten beim Zielen nur 1–4 gut erreichbar.

**Entscheidung offen (S7even 18.10.: „noch nicht ganz sicher“).** Bis dahin gilt im Plan R als Platzhalter; die Variante wird vor
Task 16 festgelegt (Task 15b).
- **Feuerpfeil:** Rezept Pfeil + **Harz** (neu, fällt beim Fällen von Fichte/Kiefer mit Chance). Brand-Schaden über Zeit (ESRPG-Status),
  zündet Lagerfeuer und Fackeln an.
- **Giftpfeil:** Rezept Pfeil + **Eisenhut** (neues Kraut, Sammelpunkt wie `Ash_Herb_Yarrow`/`Ash_Herb_Nettle`). Gift-Schaden über Zeit,
  Gegner langsamer.
- **Mehrfachschuss:** Vorteil Fernkampf Stufe 4 (`DT_AshSkillPerks`): 3 Pfeile im Fächer, je 70 % Schaden, verbraucht 3, 8 s Abklingzeit.
- **Pfeilregen:** Vorteil Fernkampf Stufe 7: beim Spannen Zielmarke am Boden, Schuss steil hoch, nach 1 s 10 Pfeile in 4 m Umkreis,
  verbraucht 5, 30 s Abklingzeit.
- Rezepte an der Werkbank (`ash_recipe_info.csv`), Symbole wie gewohnt, Vorteile im Fertigkeiten-Fenster (K).
- **Prüfungen:** `auswahl` (Mausrad/R wechseln, überspringt Fehlendes), `feuer` (Brand, Lagerfeuer an), `gift` (Gift, langsamer),
  `mehrfach` (3 Pfeile, −3), `regen` (Treffer im Umkreis, −5), Abklingzeiten, `koop` (Wirkungen beim Gast sichtbar). **Handtest 4.**

## Runde 5 – Ich-Sicht

- Vergleichsbilder auf einer Auswahlseite: (1) nur echte Haltung, (2) Haltung + sanfter Zoom 90→65, (3) Zoom + Auge hinter der
  Pfeil-Linie; je gesenkt, gespannt, geduckt. S7even wählt.
- Bau nur der gewählten Variante; Prüfung: nichts ragt durch die Kamera, Pfeil landet auf der Bildmitte (Abweichung auf 20 m ≤ 15 cm).
- **Handtest 5**, danach Koop-Nachweis im Freundes-Test.

## Fehler und Ränder

- Keine Pfeile → Spannen geht nicht (kurzer Hinweis-Ton); Pfeilart leer → nächste vorhandene.
- Bogen kaputt (Haltbarkeit 0) → kein Spannen, Schlag geht weiter.
- Bogen wechseln oder wegstecken während des Spannens → Abbruch ohne Verbrauch.
- Schwimmen, Klettern, Sitzen, in der Luft → kein Zielen; Zielen im Sprint beendet den Sprint (Regel bleibt).
- Pfeil im Gegner, Gegner verschwindet (Entfernung, Despawn-Regel) → Pfeile verschwinden mit.
- Zeitlupe: tritt ein Mitspieler während der Zeitlupe bei, endet sie sofort.
- Kein neues Bogen-Modell mit Knochen gefunden/fertig → Bogen bleibt starr (heutiger Stand), Rest läuft.

## Koop

Eingaben lokal, Entscheidung auf dem Server, Zustände repliziert, Montagen an alle. Zwei-Fenster-Prüfungen nur bei eingeschaltetem
Bildschirm, höchstens drei Läufe mit zwei Spielern je Sitzung, Lumen aus.
