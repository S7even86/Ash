# Fragenkatalog Kampf (Paket 7)

Stand: 2026-10-03. Fragerunde mit S7even, eine Frage pro Nachricht, Antworten hier in der Spalte „Antwort“.
Danach: Spec v2 §Kampf und Plan Task 7 anpassen, erst dann bauen.

## Ausgangslage (schon entschieden)

- Spec v2 §Kampf: Dodge (Taste, 20 Ausdauer, 4 Richtungen, 0,3 s unverwundbar, 0,8 s Abklingzeit), Parry (erste 0,2 s
  des Blocks → Angreifer taumelt 1,5 s), Ausdauerkosten je Angriff/Block/Dodge, Regeneration 1 s Pause.
- Tuning: Spieler 100 Leben, **5–6 Treffer** bis zum Tod – Spieler wie normale Gegner (Fragerunde Konzept 1.9).
- Waffen im Slice: Schwert, Axt, Speer, Bogen. **Kein Schild** im Slice (01.10.), Schild/Beidhändigkeit P1.
- Gegner: Bandit Nahkampf, Bandit Bogen, Banditenführer (ESRPG-KI `BT_Human`), Wolf (nachts, Rudel zu 2).
- Tod: Grab/Loot-Bag mit Inventar, angelegte Ausrüstung bleibt am Spieler; Respawn Bett/Dorf ohne Lore.
- Ich-Sicht: schlichtes True First Person (02.10.); in Paket 7 prüfen, ob Schlag-Animationen in der Ich-Sicht gut wirken.
- Ideen aus dem Hyper-Bericht: Lock-on, Trefferreaktion nach Richtung, Block nur von vorn.

## Fragen

| Nr. | Frage | Auswahl (⭐ = Empfehlung) | Antwort |
|---|---|---|---|
| A1 | Wie soll sich Kampf anfühlen? | ⭐ fordernd-fair (ESRPG + Dodge/Parry/Ausdauer, wie Spec) · eher actionlastig · eher hart (Soulslike) | **fordernd, aber fair** (wie Spec) |
| A2 | Zielerfassung (Lock-on) auf einen Gegner? | ⭐ ja, Taste schaltet um · nein | **ja, per Taste** (z. B. mittlere Maustaste) |
| A3 | Treffer-Reaktion nach Richtung (zuckt zur Seite, taumelt nach hinten)? | ⭐ ja · nur ESRPG-Standard | **ja, nach Richtung** |
| A4 | Block nur nach vorn (von hinten trifft immer)? | ⭐ ja · rundum | **nur nach vorn** (etwa 120°) |
| A5 | Kampf in der Ich-Sicht? | ⭐ erlaubt, bei Problemen automatisch Schulter-Sicht im Kampf · immer Schulter-Sicht im Kampf · frei | **erlaubt, sonst automatisch Schulter-Sicht** (Entscheidung nach Test) |
| B1 | Aussehen der Banditen? | ⭐ Fantasy Characters Pack (Rüstungen) · MetaHuman-NPCs · gemischt | **Fantasy Characters Pack** (vorhanden) |
| B2 | Wie klug sollen Banditen kämpfen? | ⭐ Gruppe: umzingeln, Bogenschützen halten Abstand, fliehen bei wenig Leben · ESRPG-Standard | **als Gruppe** |
| B3 | Banditenführer besonders? | ⭐ mehr Leben + ein Spezialangriff (z. B. Ansturm) · nur stärkere Werte | **stärkere Werte + ein Spezialangriff** (z. B. Ansturm) |
| B4 | Wölfe? | ⭐ Rudel zu 2–3, nachts, fliehen bei wenig Leben · wie Spec (2, nachts) | **Rudel 2–3, nachts, kreisen ein, fliehen verletzt** |
| B5 | Banditenlager nach dem Säubern? | ⭐ nach einigen Spieltagen wieder besetzt · bleibt leer (Quest) | **nach einigen Spieltagen neu besetzt** (z. B. 5) |
| C1 | Grab-Regel so lassen (Inventar im Grab, Ausrüstung bleibt)? | ⭐ ja · alles im Grab · nichts verlieren | **so lassen** (Inventar + Schnellleiste ins Grab, Ausrüstung bleibt) |
| C2 | Wo wacht man nach dem Tod auf? | ⭐ eigenes Bett/Schlafrolle, sonst Dorf · immer Dorf | **zuletzt benutztes Bett/Schlafrolle, sonst Dorf** |
| C3 | Koop: Mitspieler wiederbeleben (am Boden liegend)? | ⭐ ja, kurzes Zeitfenster · nein, direkt tot | **ja, etwa 30 s am Boden**, Mitspieler belebt per Halten einer Taste |
| C4 | Koop: Eigenbeschuss (Mitspieler treffen)? | ⭐ aus · an · nur Pfeile | **aus** |
| D1 | Waffen nutzen sich ab und werden repariert? | ⭐ ja, ESRPG-Haltbarkeit + Reparatur an der Werkbank · nein | **ja, Reparatur an der Werkbank** (kostet Material) |
| D2 | Fertigkeit durch Nutzung (Schwertkampf usw.) schon in Paket 7? | ⭐ nein, Teil 2 (Fertigkeiten-Paket) · ja | **nein, später** (Teil 2) |
| E1 | Schadenszahlen über Gegnern? | ⭐ aus (Atmosphäre), Einstellung zum Einschalten · an | **aus, in den Einstellungen einschaltbar** |
| E2 | Lebensbalken über Gegnern? | ⭐ nur beim anvisierten Gegner · immer · nie | **nur beim anvisierten oder gerade getroffenen Gegner** |
| F1 | Was zuerst bauen? | ⭐ 1. Dodge/Parry/Ausdauer, 2. Banditen, 3. Waffen, 4. Wolf, 5. Tod/Grab · andere Reihenfolge | **Bewegung zuerst** (1. Ausweichen/Parieren/Ausdauer/Block/Lock-on, 2. Banditen, 3. Waffen, 4. Wolf, 5. Tod/Grab/Wiederbeleben) |
