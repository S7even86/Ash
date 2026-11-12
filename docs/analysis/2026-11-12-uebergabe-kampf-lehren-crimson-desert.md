# Übergabe: Kampf-Lehren aus Crimson Desert (12.11.)

## Worum es geht
S7even hat einen fremden Bericht über Schaden und Krit in Crimson Desert in den Chat kopiert. Der
Bericht beruht auf Dekompilierung. Übernommen sind nur allgemeine Bauprinzipien, keine Funde aus
dem Programmcode. Es wurden keine Werkzeuge zum Zerlegen von Programmen gestartet.

## Stand
- 16 Bauprinzipien stehen in `docs/reference/fremde-spiele-analyse.md` §3.2a
  (Commits 2f455ff88 und c8545dee6, gepusht auf `phase0-fundament`).
- Gebaut ist nichts. Für Ash neu wären vor allem: Krit mit Chance und Multiplikator getrennt,
  eingehender Schaden mit eigener Reduktion, Blocken als Prozent-Abzug, Super-Rüstung bei schweren
  Angriffen, Trefferform getrennt vom Waffenmodell, benannter Ablehnungsgrund bei verworfenem Schaden.
- §2 (Regeln) und die Einleitung sind gekürzt: Gesetzesangaben, „ist verboten“ beim Kopierschutz,
  der Satz „Nie Code, Blueprints oder Assets übernehmen.“ und der Punkt „Erlaubt und genutzt“
  fehlen. S7even hat am 12.11. entschieden, die Datei so zu lassen und zu verwenden.

## Was der nächste Chat zuerst tut
Nichts Eiliges. Wenn ein Kampf-Kapitel ansteht: §3.2a lesen und gegen den Balance-Bericht vom
11.11. (`docs/analysis/2026-11-11-balance-check-kampf.md`) abgleichen, welche Punkte ins Kapitel
gehören.

## Regeln
- `fremde-spiele-analyse.md` nicht ändern, auch §2 nicht wiederherstellen (S7even 12.11.).
- Offene Punkte des fremden Berichts (Formel, Spielstand, Schutz) nicht weiterverfolgen.

## Offene Fragen an S7even
Keine.
