# Gegner-KI verbessern – gesammelte Punkte (S7even 11.10.2026)

Alles aufgenommen, noch nichts entschieden oder gebaut. Reihenfolge-Vorschlag: 1 → 2 → 3, dann 10/11 zusammen mit dem Animations-Kapitel.
Bezug: Banditen (7b, `AC_AshBandit`), Wolf (7d), Regel „Gegner nur in Spielernähe“.

| # | Punkt | Kern |
|---|---|---|
| 1 | Sicht und Gehör | Sichtprüfung der Banditen ist unzuverlässig (offener Punkt). Sichtkegel mit Entfernung, Dunkelheit, Schleichen/Ducken, Lärm lockt an |
| 2 | Zustände | Wache/Patrouille → misstrauisch → Suche → Kampf → Rückzug → zurück ins Lager |
| 3 | Zusammen kämpfen | 1–2 greifen an, andere umkreisen; Bogenschütze mit freier Sicht (Streuung der Schützen offen); Anführer ruft Verstärkung |
| 4 | Reaktion auf Spielerverhalten | Block wird umgangen/gebrochen, Dauerrollen wird gekontert, jeder Angriff telegraphiert |
| 5 | Navigation | Navmesh im neuen Tal prüfen, Hänge/Zäune/Wasser, Bandit am Fluss |
| 6 | Tiere eigenständig | Wolf: Rudel, Flucht vor Fackel, Jagd; Rehe scheuen |
| 7 | Tag/Nacht-Alltag | Wachen nachts am Feuer, Schlafende im Lager, Patrouille tagsüber |
| 8 | Leistung | Ferne Gegner nur grob, nahe voll |
| 9 | Prüfwerkzeuge | Debug-Ansicht (Zustand, Sichtlinie, Ziel) und Tests je Rolle |
| 10 | **Mehr Animationen nutzen** | z. B. Wolf hat mehr Animationen als heute genutzt (heute 8); Quellen: Lager `AnimalVarietyPack`, `QuadrapedCreatures`, Motifect, Kampfpakete |
| 11 | **Verschiedene Angriffe für alle Gegner** | Tier und Mensch je mehrere Angriffe (leicht/schwer, Sprung, Biss/Kratzer, Wuchtschlag, Stoß, Fernkampf), abwechselnd gewählt, jeder mit eigener Ankündigung, Reichweite, Schaden und Ausweichverhalten |

## Hinweise zu 10 und 11
- Angriffsauswahl je Gegnertyp als Tabelle (Daten, nicht im Blueprint): Name, Animation, Reichweite, Schaden, Abklingzeit, Ankündigung, Gewicht, Bedingung (Abstand, Leben, Rolle). So lässt sich ohne Umbau erweitern.
- Wolf als erster Fall (Paket 7d): Biss, Sprung, Umkreisen, Rückzug bei Verletzung. Banditen danach: Nahkämpfer, Schütze, Anführer je eigene Angriffe.
- Animationen kommen aus dem Animations-Kapitel (Auswahl der Sichtung); Spieler-Animationen nur über `DT_AshAnimations_Player`, Gegner über ihre eigenen Tabellen.
- Fairness: jeder Angriff hat Ankündigung (Ausholen, Ton), damit Rolle und Parieren funktionieren.
