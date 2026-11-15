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
- Sechs Vorschläge für Kapitel 8 stehen im Entwurf „Schaden an einer Stelle“ §5
  (`docs/superpowers/specs/2026-11-02-schaden-eine-stelle-design.md`, Commit 5662fa986), noch nicht
  entschieden.
- Sechs kleine Kampf-Ideen stehen in `docs/STAND.md` unter „Geparkt“ (Commit 33678e1c4).
- §2 (Regeln) und die Einleitung sind gekürzt: Gesetzesangaben, „ist verboten“ beim Kopierschutz,
  der Satz „Nie Code, Blueprints oder Assets übernehmen.“ und der Punkt „Erlaubt und genutzt“
  fehlen. S7even hat am 12.11. entschieden, die Datei so zu lassen und zu verwenden.

## Was der nächste Chat zuerst tut
Nichts Eiliges. Der Bau-Chat für Kapitel 8 legt S7even die Vorschläge aus §5 des Entwurfs
zusammen mit den offenen Fragen 1 und 2 vor. Das Schwert-Kapitel nimmt Super-Rüstung und
„Treffer nur im Animations-Fenster“ mit.

## Regeln
- `fremde-spiele-analyse.md` nicht ändern, auch §2 nicht wiederherstellen (S7even 12.11.).
- Offene Punkte des fremden Berichts (Formel, Spielstand, Schutz) nicht weiterverfolgen.

## Offene Fragen an S7even
Keine.

## Aus STAND übernommen (15.11.2026)

- **Kampf-Ideen aus Crimson Desert (S7even 12.11.):** (1) Regler für die Stärke des Kamerastoßes in den Einstellungen. (2) Fallende Dinge wie gefällte Bäume verletzen erst ab einer Mindest-Wucht. (3) Tote Spieler im Koop nehmen beim Zusehen keinen Schaden und teilen keinen aus (bei Tod und Grab prüfen). (4) Kombo-Stufe als Schadensfaktor in `ash_schaden.csv`. (5) Pfeil trifft Ziel, Boden und Wasser mit eigener Wirkung (im Wasser Spritzer statt Pfeilbruch). (6) Treffer-Effekt und Klang je Material (Skill game-feel). [Übergabe](analysis/2026-11-12-uebergabe-kampf-lehren-crimson-desert.md).

- **Kampf-Lehren Schaden und Krit (12.11.):** 16 Bauprinzipien aus einem fremden Crimson-Desert-Bericht übernommen, ohne dessen Dekompilier-Funde weiterzuverfolgen. Nichts gebaut, [§3.2a](reference/fremde-spiele-analyse.md), [Übergabe](analysis/2026-11-12-uebergabe-kampf-lehren-crimson-desert.md). Datei bleibt laut S7even so, wie sie ist (§2 gekürzt). Sechs Vorschläge für Kapitel 8 im [Entwurf §5](superpowers/specs/2026-11-02-schaden-eine-stelle-design.md).
