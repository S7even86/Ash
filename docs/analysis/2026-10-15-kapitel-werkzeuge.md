# Kapitel Werkzeuge (Animations-Kapitel 3) – Fragen-Runde

Eigener Chat „Handwerkstools“ (15.10. abends). Erst Fragen, **nichts bauen**, bis S7even freigibt.
Reihenfolge der Animations-Kapitel (S7even 14.10., `specs/2026-10-13-grundbewegung-gasp-design.md` §8):
Bewegung → waffenloser Kampf → **Werkzeuge** → Einhand → Bogen → Zweihand. Dort steht auch: jede Gruppe bekommt einen eigenen
vollständigen Satz, auch Stehen/Laufen/Drehen.

## Entscheidungen (S7even 15.10.)

1. Holz hacken + Abbauen: **jeder Klick ein Hieb** (wie heute), nur neue Animationen.
2. Werkzeuge kommen vorerst **nicht an die Halterung** – nur Waffen.
3. **Jede Werkzeuggruppe einzeln**, nacheinander.
4. **Jess wird komplett abgelöst** – alle `Tool_*`-Zeilen der Reihe nach.
5. Ablauf je Gruppe nach dem Muster des Chats „Animation Grundbewegung Crimson Desert“ (unten).
6. Reihenfolge: **Beile zuerst**, danach Spitzhacken (Rest offen).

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
