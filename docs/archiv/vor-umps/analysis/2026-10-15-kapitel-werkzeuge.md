# Kapitel Werkzeuge (Animations-Kapitel 3) – Fragen-Runde

Eigener Chat „Handwerkstools“ (15.10. abends). Erst Fragen, **nichts bauen**, bis S7even freigibt.
Reihenfolge der Animations-Kapitel (S7even 14.10., `specs/2026-10-13-grundbewegung-gasp-design.md` §8):
Bewegung → waffenloser Kampf → **Werkzeuge** → Einhand → Bogen → Zweihand. Dort steht auch: jede Gruppe bekommt einen eigenen
vollständigen Satz, auch Stehen/Laufen/Drehen.

## Entscheidungen (S7even 15.10.)

1. Holz hacken + Abbauen: **Klick = ein Hieb**; **Taste gedrückt halten = Hiebe als Schleife** (S7even 15.10. ergänzt).
2. Werkzeuge kommen vorerst **nicht an die Halterung** – nur Waffen.
3. **Jede Werkzeuggruppe einzeln**, nacheinander.
4. **Jess wird komplett abgelöst** – alle `Tool_*`-Zeilen der Reihe nach.
5. Ablauf je Gruppe nach dem Muster des Chats „Animation Grundbewegung Crimson Desert“ (unten).
6. Reihenfolge: **Beile zuerst**, danach Spitzhacken (Rest offen).
7. **Eine gemeinsame lockere Trage-Haltung für alle einhändig getragenen Werkzeuge** (Beil, Spitzhacke, Hammer …); nur Hieb/Arbeit
   ist je Gruppe eigen. Wird mit den Beilen gebaut.
8. **Jedes Werkzeug baut auch fremde Rohstoffe ab, aber nur mit minimalem Ertrag** (S7even 15.10., ersetzt „kein Ertrag“).
9. **Animations-Quelle = Simple Survival Animation Pack komplett** (S7even 15.10.).
   Ernte-Animationen darin: `AS_BH_Wood-Chopping_Start/Loop/End`, `AS_BH_Mining_Idle/Loop` (je nur stehend, eine Höhe).
   Geduckt (S7even 15.10.): `AS_2H_Crouch_Attack` = geduckt hacken/abbauen (zweihändig, Beil + Spitzhacke),
   `AS_1H_Crouch_Attack` = geduckter Hieb einhändiger Werkzeuge, `AS_BH_Crouch_Skinning` = geduckt häuten (Messer).
10. **Animations-Zuordnung (S7even 15.10.):**

    | Lage | Spitzhacke (zweihändig) | Beil (einhändig, „gleiche Aufteilung nur 1 Hand“) |
    |---|---|---|
    | hoch / gerade | `AS_2H_Attack_01` → Kombo mit `AS_2H_Attack_02` | `AS_1H_Attack_01` → Kombo mit `AS_1H_Attack_02` |
    | nach unten (tief) | `AS_2H_Attack_03` **oder** `AS_BH_Mining_Loop` (im Editor vergleichen) | `AS_1H_Attack_03` |
    | geduckt | `AS_2H_Crouch_Attack` | `AS_1H_Crouch_Attack_01` |

    Beide auch als **Schleife bei gehaltener Taste**. Die Attack-Animationen nutzt schon der Waffen-Kampf → Werkzeuge bekommen
    **eigene Kopien** (Regel Kombo-System: NextAnim steckt in der Animation). **Beil, Taste gehalten = `Wood-Chopping` Start → Loop → End** (S7even 15.10.: „als Loop benutzen“).
    **Spitzhacke, Taste gehalten = `AS_BH_Mining_Loop`** (`Mining_Idle` als Ruhepose am Ende); tief per Klick = `AS_2H_Attack_03`.

### Beile
- B1: ~~zweihändig~~ → **Beil hackt einhändig** (Zuordnung Punkt 10, S7even 15.10.).
- B2: Stehen/Laufen: Beil hängt **locker in einer Hand an der Seite**; erst zum Hacken greift die zweite Hand dazu.
- B3 (für das Beil überholt durch Punkt 10, für die Spitzhacke offen): **Hackhaltung bleibt:** 1. Klick = zweite Hand greift zu (Start) + Hieb, weitere Klicks = nur Hiebe (Schleife);
  nach einigen Sekunden ohne Klick oder beim Loslaufen lässt die Hand los (Ende) – wie die Faust-Kampfhaltung (8 s).
- B4: Klick ohne Baum = **Hieb ins Leere**, kostet Ausdauer, gibt nichts.
- B5: Der Hack-Hieb **trifft auch Gegner** (etwas Schaden, Beil als Notwaffe) – **keine eigene Kampf-Kombo**.
- B6: **Alle Beil-Stufen gleiche Animation, gleiches Tempo**; bessere Beile geben nur mehr Holz pro Hieb (wie heute).
- B7: Treffer am Baum, in diesem Kapitel: **Holz-Ton + Späne** und **Kamera-Stoß**. Baum zittert, Blätter/Material, Kerbe im Stamm →
  **Ressourcen-Kapitel** (Roadmap Schritt H, dort vorgemerkt; S7even will dort alles nochmal anpassen).
- B8: Wählen in der Schnellleiste = **kurze Greif-Bewegung zur Hüfte/zum Gürtel**, dann Beil in der Hand (keine sichtbare
  Halterung); Weglegen umgekehrt.
- B9: Laufen mit Beil = **eigene lockere Werkzeug-Trage-Haltung** (Arm hängt entspannt, Beil baumelt leicht), getrennt von der
  späteren Einhand-Waffen-Haltung.
- B10: Beil-Treffer am Gegner **wirkt wie ein leichter Faustschlag**: Treffer-Reaktion je Richtung, kleiner Rückstoß, Blut,
  Kamera-Stoß, Treffer-Ton Klinge auf Fleisch (S7even korrigiert 15.10.).
- B11: **Ausweichschritt und Rolle normal**, Beil bleibt in der Hand; ein laufender Hieb wird abgebrochen.
- B12: Geduckt klicken = **geduckt hacken** – `AS_1H_Crouch_Attack_01` (Punkt 10).
- B13: **Ausdauer pro Hieb wie heute**; genaue Werte im Kapitel Ausdauer-Management (dort vorgemerkt).
- B14: **Ich-Sicht:** beide Arme + Beil beim Hieb sichtbar (wie Faust in Ich-Sicht), **Kamera folgt leicht dem Schwung**.
- B15: Hieb-Töne der Figur: **Luftzug** (Schwung-Ton wie Faust) **+ gelegentlicher Anstrengungslaut** (Human Vocalizations).
- B16: Beil auf Stein/Erz: **Funken + Klirr-Ton, minimaler Ertrag** (korrigiert S7even 15.10.), Beil nutzt sich **etwas stärker** ab.
- B17: **Griff je Beil stellt Claude ein**, S7even prüft im Handtest und meldet Korrekturen.
- B18: Klick im Sprint = **abbremsen + normaler Hieb** (kein Lauf-Angriff).
- B19: **Im flachen Wasser stehend hacken erlaubt**; beim Schwimmen/Tauchen kein Hieb.
- B20: Beil bekommt **auch einen tiefen Hieb** (liegender Stamm/Klotz/Stumpf), Wahl automatisch nach Höhe wie S3 – `AS_1H_Attack_03` (Punkt 10).

### Spitzhacken
- S0: **Alle Beil-Regeln B1–B19 gelten sinngemäß** (Stein/Erz statt Holz). Nur Unterschiede werden gefragt.
- S1: Treffer am Stein/Erz, in diesem Kapitel: **Stein-Ton + Splitter** und **Kamera-Stoß** (wie B7). Staubwölkchen, Funken bei
  Erz und alles Weitere am Stein → **Ressourcen-Kapitel** (dort vorgemerkt).
- S2: Spitzhacke auf Baum/Holz: **dumpfer Holz-Ton, minimaler Ertrag** (korrigiert S7even 15.10.), nutzt sich etwas stärker ab (Gegenstück zu B16).
- S3: **Zwei Höhen:** tief (Brocken am Boden, Schlag nach unten) und hoch (Felswand/Erzader auf Brusthöhe); Animationen
  siehe Punkt 10.
- S4: Spitzhacke **einhändig in der gemeinsamen Trage-Haltung**; zum Abbauen greift die zweite Hand dazu und bleibt bis zur Pause
  (B3 gilt für die Spitzhacke).

### Messer
- M1: **Häuten per E am Kadaver**; Messer muss nur im Inventar sein (heute `BP_AshCarcass.RequiredToolTag` = `Ash.Tool.Knife`).
  Figur geht in die Knie, `Skinning` läuft durch, danach Beute. (Vorschlag: aus dem Schleichen heraus `Crouch_Skinning`.)
- M2: Messer in der Hand: **Klick = schneller Stich/Schnitt als Notwaffe** (wie leichter Faustschlag, Einhand-Schlag aus dem Pack),
  keine eigene Kombo.
- M3: **W/A/S/D oder Treffer bricht das Häuten ab**; Beute nur bei vollständigem Durchlauf; neu starten mit E.
- M4: Beim Häuten: **Schneide-Töne**, **etwas Blut**, **Messer erscheint während des Häutens in der Hand** und verschwindet danach.
  **Kadaver ändert sich** (Fell weg) → wie bei Baum/Stein ins **Ressourcen-Kapitel** (dort vorgemerkt).
- M5: Messer-Regeln einzeln (nicht pauschal von den Beilen). Tragen: **gemeinsame lockere Werkzeug-Trage-Haltung**.
- M6: Wählen in der Schnellleiste: Messer **erscheint einfach in der Hand**, ohne eigene Bewegung.
- M7: **Ausweichschritt und Rolle normal**, Messer bleibt in der Hand; ein laufender Stich wird abgebrochen.
- M8: **Ich-Sicht:** Arm + Messer beim Stich sichtbar, **Kamera folgt leicht dem Schwung** (wie Beil).
- M9: Stich-Töne der Figur: **Luftzug + gelegentlicher Anstrengungslaut** (wie Beil).
- M10: **Alle Messer-Stufen gleiche Animation, gleiches Tempo**; bessere Messer geben nur mehr/bessere Beute beim Häuten.
- M11: **Griff je Messer stellt Claude ein**, S7even prüft im Handtest (wie Beil).
- M12: Klick im Sprint = **abbremsen + normaler Stich** (kein Lauf-Angriff).
- M13: Geduckt klicken = **geduckter Stich** `AS_1H_Crouch_Attack_01` (Figur bleibt geduckt).
- M14: **Im flachen Wasser stehend Stich und Häuten erlaubt**; beim Schwimmen/Tauchen gesperrt.
- M15: Messer auf Baum/Stein: **passender Ton** (Holz/Klirren), **minimaler Ertrag** (Punkt 8), Messer nutzt sich **stärker** ab.
- M16: **Stich ins Leere kostet Ausdauer**; Wert wie heute, genaue Werte im Kapitel Ausdauer-Management.

### Bau (S7even 15.10. „erstmal bauen“)
- Trage-Haltung = **Einhand-Satz des Pakets** (`1H_Idle/Walk/Jog`), auch wenn er eher nach Waffe aussieht (ersetzt B9-„getrennt“).
- Entwurf: `docs/archiv/vor-umps/superpowers/specs/2026-10-15-werkzeuge-beil-hacke-messer-design.md`. Wahl automatisch nach Höhe des Ziels vor der Figur.

## Bestand

Werkzeug-Gruppen (Gegenstands-BPs, `Tools/item_bps_plan.py`):

| Gruppe | Gegenstände | Zeilen heute (Jess) |
|---|---|---|
| Beile | Stein, Kupfer, Eisen (Metall), Stahl | `Tool_Hatchet`, `_Hit` |
| Spitzhacken | Stein, Kupfer, Eisen (Metall), Stahl | `Tool_Pickaxe`, `_Hit` |
| Scharfer Stein | – | `Tool_Stone`, `_Hit` |
| Hämmer | Holzhammer, Kupfer, Eisen, Stahl | `Tool_Mallet` |
| Schaufeln | Stein, Schaufel, Stahl | `Tool_Shovel`, `_Miss` |
| Feldhacken | Kupfer, Eisen, Stahl | ? |
| Messer | Messer, Kupfer, Eisen, Stahl (Häuten) | ? |
| Gießkanne | – | `Tool_WateringCan` |
| Angel | – | `Tool_FishingRod_Start/_Catch` |
| Zünder | (ESRPG) | `Tool_Detonator` |

Schon auf MetaHuman umgerechnet (Simple Survival Pack, `Bewegung/MH`): `Wood-Chopping_Start/Loop/End`, `Mining_Idle/Loop`,
`Skinning` + geduckt. Im Pack fehlen: Schaufeln, Feldhacke, Angeln, Gießen, Hämmern.

## Ablauf je Gruppe (aus dem Bewegung-/Faust-Kapitel übertragen)

1. **Fragen** an S7even, einzeln → Entscheidungen hier.
2. **Sichtung:** Kandidaten auf einer Sichtungskarte (wie `L_Sichtung_Faust`), S7even wählt Nummern.
3. **Entwurf** (spec) → **Bauplan** (Aufgaben mit Prüfungen zuerst).
4. **Umrechnen** mit dem Standard-Umrechner, Wurzelweg messen, Root Lock bei Schleifen.
5. **Stehen** mit Werkzeug (Grundhaltung, Griff in der Hand).
6. **Bewegen** mit Werkzeug (Gehen/Rennen/Sprinten/Schleichen), **Drehen auf der Stelle**, Anlaufen/Abbremsen.
7. **Arbeits-Hieb:** Zeilen, Treffer-Marke am Schwung-Moment, Tempo, Treffer vs. daneben, Ausdauer.
8. **Rückmeldung („Wumms“):** Töne je Material, Splitter/Funken, Kamera-Stoß.
9. Werkzeug **in die Hand nehmen / weglegen** (ohne Halterung).
10. **Ich-Sicht**.
11. Play-Prüfungen, **Review**, **Handtest-Seite**, **Koop-Nachweis**, Anleitung-Abschnitt, Abschlussbericht.

## Offene Fragen

(werden hier nacheinander beantwortet)


## Stand 16.10.: Teil 1 (Beile, Spitzhacken, Messer) gebaut und geprüft

Abschluss + alle Entscheidungen: `docs/archiv/vor-umps/analysis/2026-10-16-werkzeuge-teil1-abschluss.md`. Offen: Handtest S7even (Seite 9QQ1uR5Y7h6btXQtmgnrC1),
Koop-Nachweis im Freundes-Test. Nächste Werkzeuggruppen (je eigene Fragen-Runde): Scharfer Stein, Hämmer, Schaufeln, Feldhacken, Gießkanne, Angel, Zünder.

## 16.10. Linke Hand am Stiel

Gebaut (IK hand_l, Sockel AshLinks_Hacke/_Hacke_Halten/_Beil_Halten, Startlage aus den Animationen gemessen). S7even: passt erstmal, genaue Einstellung nach dem Slice (Sockel schieben oder linke Hand per Control Rig in der Animation, dann `griff_sockel.py links --neu`).
