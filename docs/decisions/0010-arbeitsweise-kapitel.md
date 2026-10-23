# 0010 – Arbeitsweise: Kapitel zuerst, ein Chat pro Kapitel

Entschieden: S7even, 17.10.2026 (Fragerunde im Chat „Dokumentstruktur und Kontextoptimierung“).

## Ausgangslage
Die Roadmap vom 08.10. sah feste Pakete bis zum Slice vor. Tatsächlich liefen zuletzt vier bis fünf Kapitel-Chats gleichzeitig. Paket 8 und die Pakete 9–12 blieben liegen, Handtests und Entscheidungen stapelten sich, mehrere Chats arbeiteten an denselben Blueprints.

## Entscheidungen
1. **Kapitel zuerst.** Erst werden die Grundsysteme auf Crimson-Desert-Niveau gebracht, danach wird der Slice daraus zusammengesetzt. Die Reihenfolge steht in `docs/STAND.md`.
2. **Zwei Stränge.** Ein Kapitel baut im Editor, ein zweites bereitet ohne Editor vor (Fragerunde, Entwurf, Sichtung). Ist das erste fertig, rückt das zweite nach.
3. **Handtest als Tor.** Kein neues Bau-Kapitel beginnt, solange der Handtest des vorigen fehlt. Alte Handtests werden nebenher abgearbeitet.
4. **Ein Chat pro Kapitel.** Er schreibt seinen Abschluss nach dem Skill `unterlagen-ablage` und wird danach archiviert. Langlebige Themen-Chats gibt es nicht mehr.
5. **Eine Stand-Liste.** Offene Punkte stehen nur in `docs/STAND.md`. Die claude-mem-Arbeitslisten sind geschlossen und werden nicht mehr benutzt. Unter „Fertig“ bleiben nur die letzten 14 Tage.
6. **Archiv-Umzug** fertiger Unterlagen nach `docs/archiv/` beim Wechsel vom Bogen- zum Schwert-Kapitel.

## Folgen
- Die alte Regel „ein Bau-Strang + ein Test-Strang“ aus der Roadmap 08.10. ist durch Punkt 2 und 3 ersetzt.
- Neue Waffen und Werkzeuge folgen dem Skill `neue-waffe-werkzeug`.

## Nachtrag 23.10.2026
Die Kapitel-Reihenfolge steht seit 23.10. nicht mehr in `docs/STAND.md`, sondern in `docs/ROADMAP.md` (Abschnitt „Phase 1: Kapitel“). STAND.md bleibt die einzige Liste offener Punkte. Abgleich auf Zuruf: Skill `projekt-aktualisieren` (Entwurf `docs/superpowers/specs/2026-10-23-projekt-aktualisieren-design.md`).
