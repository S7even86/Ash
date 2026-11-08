# Waffen-Halterungen (Ziehen/Wegstecken am Körper) – Brainstorm-Notizen

Stand 13.10.2026 (Brainstorm läuft, noch kein abgesegneter Entwurf). Quelle: Chat Animationen mit S7even, 12./13.10.

## Wunsch (S7even)

- Ohne Waffe in der Hand: Taste in der Aktionsleiste → Figur greift je nach Waffenart an den Rücken oder an die Halterung,
  die Waffe erscheint und wird in die Hand genommen.
- Waffenwechsel: alte Waffe an Rücken/Halterung (je nach Art), gleichzeitig wird die neue genommen und erscheint.
- Heute fehlt bei manchen Waffen die Zieh-Animation (vermutlich Bogen + Werkzeuge: laufen über ESRPGs Armhaltung = Haltung 3,
  das Paket sieht „bloße Hand“).

## Entscheidungen bisher

| Frage | Antwort S7even |
|---|---|
| Sichtbar am Körper? | Ja: max. **2 an Halterungen (Hüfte)** und **1 auf dem Rücken**, jeweils die zuletzt benutzten |
| Welche Waffe wohin? | Hüfte: Schwert, Beil, Messer/Dolch, Spitzhacke, Hammer (einhändig). Rücken: Speer, Zweihänder, Stangenwaffe, Bogen. **Fackel nie am Körper.** Im Spiel in den **Einstellungen abschaltbar** („Waffen am Körper zeigen“) |
| Wechsel-Ablauf | **Wegstecken, dann ziehen, flott** (beide Paket-Bewegungen beschleunigt, zusammen ca. 1,2 s) |

## Entwurf Teil 1 (vorgelegt, S7even: „Ändern“ – Änderungswunsch noch offen)

1. Komponente `AC_AshHolster` (Ablage-Vorschlag `/Game/Ash/Systems/Combat/`): Hüfte links, Hüfte rechts, Rücken; merkt sich die
   Waffe je Platz (für Mitspieler übertragen); am Körper nur das Modell aus dem Gegenstands-Blueprint.
2. Waffenart → Platz wie oben, zuletzt benutzte.
3. Ziehen: Paket-Bewegung (Hüfte/Rücken); erst im Griff-Moment verschwindet die Waffe an der Halterung und erscheint in der Hand.
4. Wechsel: Wegstecken (Waffe erscheint im Ablege-Moment an der Halterung), direkt danach Ziehen; ~1,2 s.
5. Bogen/Werkzeuge bekommen auch die Zieh-Bewegung (Werkzeuge Hüfte, Bogen Rücken), danach ihre bisherige Haltung.
6. Einstellung „Waffen am Körper zeigen“ an/aus.

Offen: Was S7even an Teil 1 ändern will; Teil 2 (Prüfungen, Koop); danach schriftlicher Entwurf → Plan.

Paket-Grundlage: Simple Survival Animation Pack hat nur Ziehen/Wegstecken einhändig (`AS_Equip_BH-To-1H`, `AS_Unequip_1H-To-BH`)
und zweihändig (`…2H…`), je auch geduckt; keine eigene Wechsel-Bewegung.
