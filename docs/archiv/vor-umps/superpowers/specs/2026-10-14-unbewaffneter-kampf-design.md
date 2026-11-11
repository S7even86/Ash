# Unbewaffneter Kampf (Animations-Kapitel 2) – Entwurf

Stand 14.10.2026, Chat „Grundbewegungen“. Entscheidungen von S7even in diesem Chat. Stil-Leitlinie „Crimson Desert“ (wuchtig, flüssig,
kampfbereit). Reihenfolge der Kapitel: [Grundbewegung-Entwurf §8](2026-10-13-grundbewegung-gasp-design.md).

## 1. Ziel und Umfang

Ohne Waffe soll Kämpfen sich wie in Crimson Desert anfühlen. Umfang (S7even):

- **Leichte Kombo** (bis 4 Schläge), **schwere Schläge** (Eröffner + Abschlüsse), **Blocken**, **Parieren** mit Konter,
  **Angriff aus dem Rennen**, **Kampfhaltung** (Fäuste hoch).
- **Nicht:** Griffe/Würfe, Aufladen (später ergänzbar, ohne Umbau), Treffer-Gefühl „Wumms“ (eigenes Kapitel danach,
  Plan `docs/superpowers/plans/2026-10-13-kampf-wumms.md`).

## 2. Steuerung (gilt für alle Waffen, außer Rechtsklick = Zielen beim Bogen)

| Eingabe | Wirkung |
|---|---|
| Links antippen | leichte Kombo L1 → L2 → L3 → L4 |
| Rechts | schwerer Schlag: aus dem Stand/Sprint Eröffner H0, nach Ln der Abschluss Hn (n = 1..3); danach Kette von vorn |
| Links im Sprint | Lauf-Angriff, danach weiter mit L2 (wie heute) |
| Strg halten | Blocken |
| Strg im richtigen Moment (erste 0,2 s) | Parieren → Angreifer taumelt ~1 s, nächster Links = **Konter** (doppelter Schaden) |
| R antippen | Kampfhaltung an/aus |
| C | Ducken (Strg wird dafür freigemacht) |

## 3. Aufbau: eigener Baustein `AC_AshKampf` (Ansatz B)

Ein Ash-Bauteil an der Spielfigur steuert den Kampf selbst; ESRPG liefert nur noch Treffer/Schaden (`BP_Notify_TraceDamage`) und Blocken
(Schadensminderung). Begründung: trägt alle folgenden Waffen-Kapitel, keine weitere Vertiefung in ESRPG (Entscheidung 0009).

- **Kombo-Kette:** Zustand = letzter Schlag (keiner, Ln, Hn, Lauf, Konter). Eingabe → nächster Schlag nach der Tabelle in §2.
- **Eingabepuffer:** Ein Klick während eines Schlags wird gemerkt und im **Weiter-Fenster** des laufenden Schlags ausgeführt; kein Klick
  bis zum Ende des Fensters → Kombo endet.
- **Abbruch-Punkt:** Rolle/Block brechen einen Schlag erst ab diesem Punkt ab (Gewicht).
- **Ausdauer:** je Schlag Kosten aus der Tabelle (ESRPG `ChangeEnergy`); zu wenig Ausdauer → kein Schlag.
- **Montagen** im Kanal `DefaultSlot` (Ganzkörper, Wurzelbewegung erlaubt), Wiedergabe über Server + Verteilung an alle (Muster `AC_AshDodge`).

## 4. Daten: `DT_AshKampf`

Eine Zeile je Waffe und Schlag (`Unbewaffnet_L1` … `_L4`, `_H0` … `_H3`, `_Lauf`, `_Konter`):
Animation, Schadens-Faktor, Ausdauer-Kosten, Weiter-Fenster (von/bis, s), Abbruch-Punkt (s). Neue Waffen = neue Zeilen.
Treffer-Zeitpunkt steckt als ESRPG-Marke `TraceDamage` in der Animation (Werkzeug `bewegung_setup.py marken`-Muster: Schwung-Moment =
schnellste Hand/schnellster Fuß).

## 5. Animationen

- Auswahl durch S7even auf der Lager-Karte `/Game/Sichtung/L_Sichtung_Faust` (89 Kandidaten, Liste `Ash/Saved/faust_sichtung.txt`),
  ganze Paket-Sätze oder einzelne Nummern.
- Benötigt: 4 leichte, 4 schwere (H0 + 3 Abschlüsse), Lauf-Angriff, Konter, Block (Anheben, Halten, Treffer), Parade-Bewegung,
  Kampfhaltung (Fäuste-hoch-Pose bzw. -Schleife).
- Umrechnen auf den MetaHuman mit dem automatischen Umrechner (Standard seit 14.10.), Root Lock nur für Schleifen; Schläge behalten
  Wurzelbewegung (Montage).

## 6. Blocken und Parieren

- Strg halten → ESRPG-Blocken an (Schadensminderung + Ausdauer je Treffer wie heute), Block-Animationen aus §5.
- **Parade:** Treffer innerhalb 0,2 s nach Drücken von Strg → kein Schaden, keine Ausdauer; Angreifer spielt seine schwere
  Treffer-Reaktion (~1 s taumeln, Gegner kann in der Zeit nicht angreifen); Konter-Fenster 1 s.
- Dafür **ein** Eingriff in ESRPGs Schadens-Annahme der Spielfigur (vor dem Abzug: `AC_AshKampf` fragen „Parade aktiv?“), eingetragen in
  `docs/archiv/esrpg/esrpg-changes.md`. Server entscheidet.
- Wölfe: Parade fängt ab, ohne Taumeln (keine passende Animation).

## 7. Kampfhaltung

- R antippen schaltet an/aus; startet automatisch bei Schlag oder Block; endet nach **8 s** ohne Schlag/Block/Treffer (Variable, änderbar).
- Darstellung: Fäuste oben nur am Oberkörper (Kanal ab `spine_01` über der GASP-Bewegung), Beine weiter GASP. Repliziert.

## 8. Mehrspieler

Eingaben lokal, Entscheidung auf dem Server (Ausdauer, Kombo-Schritt, Parade, Konter), Montagen an alle verteilt. Einmal Koop-Prüfung
mit 2 Fenstern (Bildschirm an).

## 9. Prüfungen (Play, 1 Spieler, `check_gasp_bewegung.py`-Muster)

Kombo L-L-L-L (4 Schläge in Folge), L-L-R (Abschluss H2), R aus dem Stand (H0), Lauf-Angriff → L2, Puffer (Klick während L1 → L2 kommt),
kein Weiter ohne Klick, Abbruch erst ab Abbruch-Punkt, Ausdauer-Abzug, Block senkt Schaden, Parade gegen Test-Banditen (kein Schaden,
Bandit taumelt, Konter = doppelter Schaden), Kampfhaltung (R, automatisch, Ende nach 8 s), Strg duckt nicht mehr / C duckt.

## 10. Reihenfolge

1. Vorab: die 3 wichtigen Funde der Grundbewegungs-Prüfung beheben (Start/Wende-Kette fällt auf Jogg-Start zurück, `gasp_abp` überschreibt
   Blendzeiten, Start/Stopp auch beim Seitwärts-Laufen).
2. S7even wählt Animationen auf der Karte.
3. Umrechnen + Marken.
4. `AC_AshKampf` + leichte Kombo + Lauf-Angriff (Strg-Ducken weg).
5. Schwere Schläge (Eröffner/Abschlüsse).
6. Blocken + Parade + Konter.
7. Kampfhaltung.
8. Koop-Prüfung.

Nach jedem Teil Handtest S7even.
