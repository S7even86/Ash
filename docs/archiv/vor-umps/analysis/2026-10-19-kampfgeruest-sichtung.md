# Kampfgerüst-Sichtung auf Fab (19.10.2026, Chat „Vorlage“)

Anlass: S7even überlegt, statt des eigenen Kampfsystems ein fertiges Gerüst zu kaufen, weil ihm die bisherigen Animationen nicht
gefallen; bis jetzt gibt es nur den Bogen, der übrige Kampf entsteht ohnehin neu. Harte Bedingungen: Koop-Replikation, UE 5.8,
Nahkampf plus Bogen, Stil bodenständig (Crimson Desert).

## Sichtung

| Gerüst | Koop | UE 5.8 | Nah + Bogen | Preis | Bewertung | Bemerkung |
|---|---|---|---|---|---|---|
| Hyper Combat Framework v4 | ja, voll repliziert | 5.0–5.8 ausdrücklich | ja (Schwert/Speer/Zweihand/Bogen) | 59–186 € | 4,9 (65) | Blueprint, Komponenten, Lyra-Bewegung, vom Hersteller des Multiplayer Survival Template |
| ACF V4 (nur Kampf) | ja | nicht angegeben, Stand 2026 | ja, Bogen-Beispiele | 371–530 € | 4,6 (296) | C++-Plugin auf GAS, GASP-Anbindung, Trefferstopp, Kombo-Graph |
| ACF Ultimate | ja | Stand 17.10.2026 | ja | 742–954 € | 4,9 (118) | ganzes Spielgerüst, zu viel |
| Ninja Combat | unklar | nicht angegeben, Stand Okt. 2026 | ja | 212–318 € | 4,7 (40) | GAS-Plugin nur Kampf; Koop beim Hersteller fragen |
| Flexible Combat System | ja, außer Speichern/Quests | nicht angegeben, Stand Sept. 2025 | getrennt zu kaufen | 212–265 € je Teil | Ranged 4,2 (5) | lange nicht aktualisiert |
| RPG Engine V7 | ja | ? | ja | ? | ? | 50 Systeme in einem, dasselbe Muster wie ESRPG |
| Dynamic Combat System Bündel | nein / unklar (Fab-Seite ohne Angabe, alte Marktplatz-Angabe „nicht repliziert“) | ? | ja | 148–191 € | 4,2 (58) | Demo gefiel S7even; Komponenten-Aufbau |
| Advanced ARPG Combat System | nein (FAQ: Einzelspieler, Mehrspieler von Hand) | 5.1–5.7 | ja | 148–191 € | 4,3 (76) | Animationen nur Vorführmaterial |
| Directional Combat System | ja, voll repliziert | 5.2–5.8 | nur Nahkampf, Richtungsblocken (For Honor) | ? | ? | Stil passt nicht |
| Essential Bow and Arrow Animation Pack (space.bar.anim) | – | – | nur Bogen-Animationen | ? | 4,4 (14) | Asset-Pack mit UE5-Skelett, als Zielen/Ziehen-Vorlage geeignet |
| Archer Animations Pack (9CG) | – | – | Anime-Stil, nur Manny Simple | ? | 5,0 (8) | passt nicht |

Links: Hyper https://www.fab.com/listings/36478bd2-e827-4381-9b82-c3e20a3c59b0 · ACF V4 https://www.fab.com/listings/ca5f015f-4976-4928-84a1-8826954a2a57 ·
ACF U https://www.fab.com/listings/cc258205-8fcf-41e5-9b48-6ec44e46d7eb · Ninja Combat https://www.fab.com/listings/d3f501fd-2dac-4051-a829-1df659dc14ae ·
FCS Melee https://www.fab.com/listings/f5462a75-5941-4da8-a1b5-8f85b95fea7e · FCS Ranged https://www.fab.com/listings/b753efb2-ebdd-4308-8827-40cf33996ee2 ·
RPG Engine https://www.fab.com/listings/0bf78ee0-5e9f-4af7-8d18-693d60b9727e · DCS https://www.fab.com/listings/82994e04-68bb-4434-bf95-763d340a5029 ·
AARPG https://www.fab.com/listings/5704c054-930e-4230-8fc2-5affbc23866e · Directional https://www.fab.com/listings/f106b906-1546-4cd5-ade5-e2de976bf198 ·
Essential Bow https://www.fab.com/listings/0a4e5d50-8ae9-4329-b4d1-85c2e67d3a3c · 9CG Archer https://www.fab.com/listings/455e908c-fcfc-4094-be2c-8883bdc532ee

## Einschätzung
- Ein Einzelspieler-Gerüst (DCS, AARPG) heißt fremden Code nachträglich replizieren: mehr Arbeit als ein eigenes System, das von Anfang an
  für den Server gebaut ist. Deshalb nur Gerüste mit Replikation ernsthaft prüfen: **Hyper Combat Framework v4** (Umfang, Preis, 5.8) und
  **ACF V4** (reifer, aber C++/GAS-Umbau).
- Die Animationsqualität ist vom Gerüst unabhängig: die [Umrechner-Probe](../../../analysis/2026-10-19-umrechner-probe-arme.md) zeigt, dass der
  Umrechner sauber arbeitet; die Störungen entstehen in Quelle oder Laufzeit.
- Jedes Gerüst mit eigenem Inventar/Ausrüstung stößt auf Paket 13 und das Crafting; beim Einbau zu entscheiden.

## Offen (S7even)
- Hyper-Demo anspielen; ACF-Demo (gepackter Build im Discord) anspielen.
- DCS-Autor nach Koop fragen, falls DCS im Rennen bleiben soll.
- Entscheidung Gerüst oder eigener Bau erst, wenn die Störungsquelle der Animationen benannt ist.
