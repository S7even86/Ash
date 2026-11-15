# Prompt: fehlende Enshrouded-Angaben für Ash

Stand 15.11.2026. Zum Weitergeben. Antwort bitte als Markdown-Datei nach `G:\ReaAnalyse\nachfrage-antwort.md`. Gehört zum [Plan 1:1-Übernahme](../superpowers/plans/2026-11-15-enshrouded-daten-uebernehmen.md).

---

Ich brauche für mein Spiel genaue Angaben zum Fähigkeitsbaum von Enshrouded (Version 1.0, Build 1287369). Die Zahlenwerte je Rang habe ich schon aus `G:\ReaAnalyse\skillsystem-skeleton\data\skills_export.json`. Mir fehlt, **was** jeder Wert bewirkt, und alles, was nicht in den Spieldaten liegt. Bitte nichts raten: Wo etwas nicht herauszufinden ist, „unbekannt“ schreiben und kurz sagen, warum.

## Teil A – im Spiel nachsehen (Fähigkeitsbaum öffnen, Tooltips lesen)

1. **Für diese 33 Knoten** je eine Zeile: interner Name | Name im Spiel (Englisch) | Tooltip-Text wörtlich (Englisch) | Wert je Rang laut Tooltip | Vorgänger-Knoten (wovon er abhängt) | Kosten je Rang in Punkten.
   Der Wert in Klammern ist das, was ich in den Daten gefunden habe. Stimmt er mit dem Tooltip überein, reicht „passt“.

   | Interner Name | Wert aus den Daten |
   |---|---|
   | Warrior/Brute | 18 % |
   | Warrior/TitanEdge | 10 % / 16 |
   | Warrior/HeavyHanded | 10 % / 1 / 3 |
   | Warrior/Slasher | 1 / 22 % |
   | Warrior/VigorousDeflection | 6 / 1 |
   | Warrior/BloodRage | 24 |
   | Warrior/Athlete | −6 % / 9 % |
   | Warrior/Veteran | 15 |
   | Warrior/HeavyPlates | 1 / 3 % |
   | Ranger/DaggerMastery | 1 / 12 % |
   | Ranger/Sniper | 8 % |
   | Ranger/Marksman | 7 % / 10 % |
   | Ranger/BackstabMastery | 7 % / 34 % |
   | Ranger/FatalPrecision | 8 % / 5 % / 3 |
   | Ranger/Puncture | 18 / 14 % |
   | Ranger/SilentStride | ohne Zahl |
   | Ranger/Runner | ohne Zahl / −5 % |
   | Ranger/Airborne | 5 % |
   | Ranger/SnakeEater | 6 |
   | Generic/PowerParry | 3 / 2 / 2 % |
   | Generic/InnerFires | 15 |
   | Generic/Saviour | 7 |
   | Generic/WellRested | 2 |
   | Generic/Lumberjack | 12 |
   | Generic/Prospector | 20 |
   | Generic/Mason | 2 |
   | Mage/HealingRevive | 5 % |
   | Mage/Arsonist | 10 % |
   | Mage/Iceman | 12 % |
   | Mage/MassDestruction | 8 % |
   | Mage/Healer | 3 / 1 |
   | Mage/ManaCurrents | 4 % / 1 / ohne Zahl |
   | Mage/FireResistance | 2 % |

2. **Punkte:** Wie viele Fähigkeitspunkte gibt es je Stufe? Gibt es Punkte aus anderen Quellen (Flammen-Stufe, Aufträge)? Höchststufe?
3. **Erfahrung:** Wie viel Erfahrung braucht Stufe 2, 5, 10, 15, 20, 25 (am Stufenbalken ablesen)? Woher kommt Erfahrung (Töten, Entdecken, Herstellen, Bauen)?
4. **Grundwerte einer frischen Figur ohne Ausrüstung** (Charakterfenster): Leben, Ausdauer, Mana, Rüstung. Dazu Werkzeugschaden der ersten Axt und ersten Spitzhacke, wenn angezeigt.
5. **Neu ordnen (Respec):** Was kostet es, wo geht es?
6. **Ein Bild des ganzen Baums**, damit ich sehe, welche Knoten nah beieinander liegen. Nur zum Ansehen, wird nicht übernommen.

## Teil B – nur mit den Analyse-Werkzeugen (REA), falls möglich

7. **Attribut-Kennungen auflösen:** Die Effekte zeigen auf Attribut-GUIDs, deren Name im Ressourcenstream nicht steht (`ENSHROUDED_SKILLSYSTEM_DOKU.md` §5.5). Bitte für diese Kennungen (erste 8 Zeichen) den Attribut-Namen aus der Namensliste `value_names.json` finden, z. B. über die Programme im Impact-Graph, die exe oder die UI-Daten:
   `fca91d03` (Brute), `d726b25c` (Slasher), `5a94862e` (DaggerMastery), `55ad3c40` (BackstabMastery), `eb41f096` (FatalPrecision), `fd89ddc4` + `fef1c1e7` (Marksman), `9270071b` (Sniper und Athlete – gleiches Attribut?), `a9ff4527` (Athlete), `df6499b9` (Runner), `ca80878f` (Veteran und 4 weitere), `63a55553` (InnerFires, Puncture), `a674dd0d` (Puncture, Bash), `ca13269f` (SnakeEater), `3d48af99` (PowerParry, HeavyPlates), `3821f261` (PowerParry, WellRested, VigorousDeflection), `8b21159f` (Saviour, FireResistance), `adab0e0a` (8 Knoten, u. a. HeavyHanded, FatalPrecision), `e76e6920` (TitanEdge, BloodRage), `b4744190` (Lumberjack), `cd4672e5` (Prospector), `07480895` (Arsonist), `7a6c6db4` (Iceman), `a1b8403c` (HealingRevive).
8. **Baum-Layout und Kosten:** Liegen Position, Vorgänger und Kosten der Knoten irgendwo außerhalb des Ressourcenstreams (exe, UI-Layout, Lokalisierung)? Wenn ja: Tabelle Knoten | Vorgänger | Kosten.
9. **Erfahrungskurve und Punkte je Stufe**, falls in den Daten zu finden (ergänzt Teil A Punkt 2–3).

## Form der Antwort

- Eine Tabelle je Teil, Englisch für Spielnamen und Tooltips, sonst Deutsch.
- Bei jeder Angabe vermerken: **[im Spiel gesehen]**, **[aus Daten belegt]** oder **[unbekannt]**.
- Keine Spielstände ändern, nichts ins Spiel einschleusen, keine Online-Sitzung mit fremden Spielern stören.
