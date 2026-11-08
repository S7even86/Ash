# Werkzeuge Teil 1: Beile, Spitzhacken, Messer – Entwurf

Animations-Kapitel 3. Entscheidungen von S7even (15.10.) stehen in `docs/archiv/vor-umps/analysis/2026-10-15-kapitel-werkzeuge.md` (Punkte 1–11,
B1–B20, S0–S4, M1–M16); dieser Entwurf übersetzt sie in Bauteile. Quelle aller Animationen: Simple Survival Animation Pack, schon als
`_MH` in `Bewegung/MH` umgerechnet (kein Umrechnen nötig).

## 1. Ziel und Umfang

- Beile (Stein, Kupfer, Eisen, Stahl), Spitzhacken (Stein, Kupfer, Eisen, Stahl) und Messer (Messer, Kupfer, Eisen, Stahl) bekommen
  Paket-Animationen; die Jess-Zeilen `Tool_Hatchet(_Hit)`, `Tool_Pickaxe(_Hit)` und die Messer-Nutzung von `Tool_Stone(_Hit)` sind
  danach unbenutzt.
- Häuten per E am Kadaver mit eigener Animation.
- Werkzeuge gehen nicht mehr an die Halterung.
- Nicht dabei: Scharfer Stein, Hämmer, Schaufeln, Feldhacken, Gießkanne, Angel, Zünder (eigene Runden). Baum zittert, Kerbe, Staub,
  Funken bei Erz, Kadaver-Aussehen → Ressourcen-Kapitel.

## 2. Steuerung

| Eingabe | Beil | Spitzhacke | Messer |
|---|---|---|---|
| Klick, Ziel hoch/gerade | `1H_Attack_01` → Kombo `_02` | `2H_Attack_01` → Kombo `_02` | `1H_Attack_01` (Stich) |
| Klick, Ziel tief | `1H_Attack_03` | `2H_Attack_03` | wie hoch |
| Klick geduckt | `1H_Crouch_Attack_01` | `2H_Crouch_Attack` | `1H_Crouch_Attack_01` |
| Taste halten | `Wood-Chopping` Start → Loop → End | `Mining_Loop`, Ende `Mining_Idle` | – (wie Klicks) |
| Klick im Sprint | abbremsen + normaler Hieb | dito | dito |
| Alt | Ausweichen/Rolle normal, bricht Hieb ab | dito | dito |
| E am Kadaver | – | – | Häuten (Messer nur im Inventar) |

- Ohne Ziel: Hieb ins Leere, kostet Ausdauer (heutiger Wert). Im flachen Wasser stehend erlaubt, beim Schwimmen/Tauchen gesperrt.
- Höhe: kurzer Strahl vor der Figur; trifft er einen Rohstoff unter Hüfthöhe → „tief“, sonst „hoch“.
- Spitzhacke (S4): nach dem ersten Hieb bleibt die Zweihand-Haltung (`2H_Idle` im Oberkörper) bis 8 s ohne Hieb oder Loslaufen.

## 3. Aufbau

**Ansatz:** wie der Faustkampf – Werkzeug-Hiebe sind Nahkampf-Schläge mit Treffer-Marke, nicht mehr ESRPGs Hit/Miss-Werkzeugweg.
ESRPGs `TraceDealDamage_Server` gibt Bäumen Holz-Schaden (`WoodcuttingDamage`), Steinen Erz-Schaden (`MiningDamage`) und Figuren
Grundschaden (seit Paket 7c für die Kampfaxt erprobt). Damit stimmen Ertrag, fremder Rohstoff mit minimalem Ertrag (Punkt 8),
Qualitätsstufen und Notwaffe (B5/M2) ohne neue Rechnung.

- **Neuer Baustein `AC_AshWerkzeug`** (Muster `AC_AshKampf`): Weiche in `ItemMainInteraction` für Haltung `Tool` (statt ESRPG
  `TryToolInteraction`), Kombo-Schritt, Halten-Zustand (Start/Loop/End), Höhen-Wahl, Spitzhacken-Haltezeit; Server entscheidet,
  Abspielen über ESRPGs `FindInteractionPlayData` → `TryPlayMontageorAnimation`.
- **Zeilen** in `DT_AshAnimations_Player`: `Werkzeug_<Beil|Hacke|Messer>_{Hoch1,Hoch2,Tief,Geduckt}`, `Werkzeug_Beil_Halten_{Start,Loop,End}`,
  `Werkzeug_Hacke_Halten_{Loop,End}`, `Haeuten`, `Haeuten_Geduckt`. Jede Zeile eine **eigene Kopie** (`..._Seq_<Werkzeug>_MH`, Kopie-Regel).
- **Marken:** `BP_Notify_TraceDamage` am Schwung-Moment (`peak_hand_time`), in Schleifen je Hieb eine; Schwung-Ton (Spur `AshTon`)
  kurz davor; Stimme wie Faust (gelegentlich).
- **Treffer-Rückmeldung:** Gegner wie leichter Faustschlag (Richtungs-Reaktion, kleiner Rückstoß, Blut, Klinge auf Fleisch) über die
  vorhandenen Faust-Wege. Rohstoff: Holz-/Stein-Ton (`DT_Items` Sounds `Impact_Wood/Rock`) + Späne/Splitter (ESRPGs vorhandene
  Treffer-Effekte, im Handtest prüfen) + Kamera-Stoß (`BP_AshTrefferStoss`, eigener Faktor). Beil auf Stein / Messer auf Stein:
  Funken + Klirren; Spitzhacke/Messer auf Holz: dumpfer Holz-Ton. Werkzeug auf fremdem Rohstoff nutzt sich stärker ab (Faktor).
- **Ich-Sicht:** Arme + Werkzeug sichtbar, Kamera folgt leicht dem Schwung (Faust-Muster).
- **Trage-Haltung:** Einhand-Satz des Pakets (`1H_Idle/Walk/Jog`) – Haltung `Tool` läuft im ABP schon als „einhändig“; nur prüfen.
- **In die Hand nehmen:** Beil/Spitzhacke `Equip_BH-To-1H` (geduckt: `Equip_Crouch_BH-To-1H`), Weglegen `Unequip_1H-To-BH`;
  Messer ohne Bewegung.
- **Halterung:** Werkzeuge aus `ART` (`bewegung_setup.py`), Halter-Prüfungen auf das Schwert umstellen.
- **Häuten:** E am Kadaver → Prüfung „Messer im Inventar“ (statt Hand) → `Haeuten`/`Haeuten_Geduckt` (je nach Schleichen), Messer
  erscheint dabei in der Hand (bestes Messer im Inventar) und verschwindet danach; W/A/S/D oder Treffer bricht ab; Beute nur am Ende;
  Schneide-Töne + etwas Blut. Bessere Messer = mehr/bessere Beute.
- **Messer-Tags** vereinheitlichen: eigene Haltung/Zeilen statt `Tool.Stone`/`Stance.Stone`.

## 4. Mehrspieler

Server entscheidet Hieb, Kombo, Höhe, Häuten-Abbruch und Beute; Montagen über ESRPGs Multicast. Koop-Nachweis im Freundes-Test.

## 5. Prüfungen (Play, `check_gasp_bewegung.py`-Muster)

`werkzeug_hieb_bew` (Klick am Baum → Holz, ins Leere → Ausdauer weniger), `werkzeug_hoehe_bew` (tiefer/hoher Rohstoff → richtige Zeile),
`werkzeug_halten_bew` (Halten → Start/Loop/End, Treffer je Hieb), `werkzeug_fremd_bew` (Beil am Stein → minimaler Ertrag),
`werkzeug_gegner_bew` (Bandit getroffen, Reaktion), `haeuten_bew` (Messer im Inventar, Abbruch, Beute), `werkzeug_halter_bew`
(Beil nicht am Körper), dazu die angepassten `halter_*`-Prüfungen.

## 6. Reihenfolge

1. Halterung ohne Werkzeuge + Prüfungen umstellen.
2. Zeilen, Kopien, Marken (Beil, Spitzhacke, Messer).
3. `AC_AshWerkzeug`: Klick, Kombo, Höhe, geduckt, Sprint, Wasser.
4. Halten-Schleifen + Spitzhacken-Haltezeit.
5. Treffer-Rückmeldung (Töne, Effekte, Kamera-Stoß, Abnutzung, Ich-Sicht).
6. In die Hand nehmen / weglegen.
7. Häuten.
8. Review, Handtest-Seite, Anleitung-Abschnitt, Abschluss.

## 7. Risiken

- ESRPGs `TraceDealDamage_Server` muss Werkzeuge an Rohstoffen genauso behandeln wie die Kampfaxt – zuerst in Aufgabe 2 messen.
- Wood-Chopping/Mining-Schleifen: Wurzelweg messen, ggf. Root Lock.
- `ItemMainInteraction`-Weiche darf Bogen, Waffen und Faust nicht berühren (nur Haltung `Tool`).
