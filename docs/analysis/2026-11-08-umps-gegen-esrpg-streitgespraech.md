# Streitgespräch: UMPS-Ash (H:\ASH) gegen ESRPG-Ash (G:\Game)

Datum: 2026-11-08 · Auftrag S7even: beide Stände vergleichen, zwei Agenten streiten lassen, danach eine finale Fassung · Bezug: [Entscheidung 0011](../decisions/0011-umps-als-grundlage.md), [Roadmap spielbar](../superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md), Berichte U1–U4a

Ablauf: Faktenblatt aus den Unterlagen, dann zwei Agenten („UMPS“ und „ESRPG“) mit je einer Eröffnung und einer Widerlegung, Belege aus den Projektdateien. Beide haben sich in Runde 2 angenähert.

## Ziel
Klären, ob der Umzug auf UMPS (0011) richtig bleibt und welche Absicherungen fehlen.

## Vorteile und Nachteile

### UMPS-Ash (H:\ASH)
| Vorteile | Nachteile |
|---|---|
| Koop, Speichern, Fällen, Farming, Züchten liefen vom ersten Tag (U1 9/9) | Bewegung ohne Motion Matching (State Machines in `ABP_Human`) |
| Begleiter, Schlösser, Körperteil-Schaden, Ofen fertig dabei | Kleidung am MetaHuman wechselt nicht (erst U5) |
| Kaum Low-Poly-Modelle | Ash-Nahkampf erst in U6 (~28 h), Umzug von `AC_AshKampf` unbelegt |
| Kern übernommen und umbenannt (U2 10/10), Klassen direkt änderbar | Ballast verflochten: Strom in jedem Hausteil, Bogen und Inventar an der Feuerwaffen-Gruppe |
| Schnell: ~108 Commits seit 04.11., U1, U2, U3a, U4a gebaut, zwei QA-Runden | Schätzung bis Gleichstand von 16–24 auf 31,5–36,5 Bautage gewachsen (davon ~4,5 T durch spätere Reihenfolge-Wünsche) |
| House Forge passt (beide 300-cm-Raster), U3b ist Fleißarbeit | 197 Rezepte und 251 Gegenstände noch nicht umgezogen |

### ESRPG-Ash (G:\Game)
| Vorteile | Nachteile |
|---|---|
| House Forge 125 Teile, alle Prüfungen grün (02.11.) | ESRPG-Kern fremd, eingefroren, Ersatz wäre Neubau (0009) |
| Stil schon da: `AC_AshKampf`, GASP mit Motion Matching, True First Person | Fenster sind Kind-Klassen eingefrorener ESRPG-Eltern (0008) |
| Kleidung am MetaHuman sichtbar, auch im Koop | Viele Low-Poly-Modelle |
| Einziger Build, den die Tester spielen (03.11.) | Begleiter, Schlösser, Körperteil-Schaden fehlen |
| Karte, Chat, Händler, Fertigkeiten laut ESRPG-Doku vorhanden (ob noch aktiv: ungeprüft) | Seit 04.11. Baustopp |

**Was beide Seiten zugeben:** Steam-Koop mit dem Freund ist in keinem der beiden Projekte geprüft. „Hülle behalten“ (U4a) und „Kind-Klassen“ (0008) sind sich ähnlich, der Unterschied: In H:\ASH gehören die Klassen jetzt Ash und werden direkt geändert.

## Lösung (finale Fassung)
1. **UMPS bleibt die Grundlage.** 0011 gilt. Der ESRPG-Agent hat „UMPS stoppen“ in Runde 2 selbst aufgegeben.
2. **Probe der harten Teile (1–2 Tage), vor U4b.** Sie kommt erst nach den offenen Handtests von U4a und QA (Regel: kein neues Bau-Kapitel ohne Handtest). Inhalt: `AC_AshKampf` in H:\ASH lauffähig, Kleidung am MetaHuman umgebunden, beides im Koop mit zwei Fenstern. GASP wird nur angesehen (wie aufwendig?), nicht gebaut.
3. **Tor bei M1:** M1 spätestens nach rund 21 Bautagen ab M0 (16,5 + 25 %). Nachträgliche Reihenfolge-Wünsche von S7even werden herausgerechnet, sonst misst das Tor Entscheidungen statt Bautempo.
4. **Fällt die Probe durch oder reißt das Tor:** S7even entscheidet neu, beide Wege offen. Kein Mischbetrieb.
5. **G:\Game bleibt bis M2 Tester-Build und Rückfall.** Nichts davon wird abgebaut, bis M2 mit dem Freund über Steam bestanden ist.
6. **Kein Rückholen einzelner UMPS-Teile nach G:\Game** (wäre ein zweites Gerüst, 0011 „Gefahr“).
7. **Ballast (Strom, Feuerwaffen-Gruppe):** stilllegen statt herausreißen, Urteil je Teil wie in 0011.

## Was nicht dazugehört
- Neue Funktionen. Das Tal, das Wetter, die Politur.

## Offene Fragen
1. ~~Probe vor U4b?~~ **Ja (S7even 08.11.)**, [Übergabe](2026-11-08-uebergabe-probe-harte-teile.md).
2. ~~Tor M1?~~ **Ja, rund 21 Bautage ab M0 (S7even 08.11.).**
3. ~~GASP vor oder nach M2?~~ **Vor M2 (S7even 08.11.).** Aufwand schätzt die Probe.
