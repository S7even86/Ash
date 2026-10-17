# Landkarte der Unterlagen

Zuerst hier nachsehen, dann gezielt einzelne Dateien öffnen. Große Dateien nur abschnittsweise lesen.

## Ordner

| Ordner | Was drin ist | Wann öffnen |
|---|---|---|
| `konzept/` | Spielkonzept V1 (md + docx) | Grundsatzfragen zum Spiel |
| `superpowers/specs/` | Entwürfe je Kapitel (`*-design.md`) | bevor ein Kapitel gebaut oder geändert wird |
| `superpowers/plans/` | Umsetzungspläne je Paket/Kapitel | beim Bauen eines Pakets; viele sind fertig |
| `decisions/` | feste Entscheidungen 0001–0009 | wenn eine Grundsatzfrage schon entschieden sein könnte |
| `proposals/` | Interface-Vorgaben (HUD, Fenster, Fassung 2), Content-Struktur, Crafting-Seiten | beim Bau von Oberfläche und Crafting |
| `anleitungen/` | Editor-Anleitung (wo man was einstellt), Rückweg zur Sicherung 15.10. | Bedienfragen im Editor |
| `reference/` | Nachschlagewerke: ESRPG, Lizenzen, Mesh-Quellen, Sichtungen, Einbau-Notizen | Fakten zu Paketen, Assets, Fremdsystemen |
| `analysis/` | Berichte, Übergaben, Kapitel-Notizen, Sichtungen, Stand-Dateien (nach Datum) | Verlauf und Begründungen nachlesen |
| `tests/` | Abnahme, Wochen-Checklisten, Handtests, Bilder, Testseiten | beim Prüfen und Abnehmen |
| `brainstorming/` | erste Ideensammlung 28.09. | selten |
| `fab-library/` | Exporte der eigenen Fab-Bibliothek (CSV/JSON) | prüfen, was gekauft ist |
| `concept-art/` | Konzeptbilder | Optik |
| `roadmap/` | Roadmap 02.10. (docx) | Gesamtablauf, inzwischen veraltet |

## Lebende Dokumente (werden laufend gepflegt)

- `anleitungen/editor-einstellungen.md` – Editor-Anleitung (groß, über die §-Nummern lesen)
- `reference/lager-lizenzen.md` – Herkunft und Lizenz jedes übernommenen Pakets
- `reference/esrpg-v4-doku.md`, `esrpg-v5-doku.md`, `esrpg-intern.md`, `esrpg-community-wissen.md` – ESRPG, in eigenen Worten
- `reference/mesh-quellen.md` (+ `-fab`, `-platte`, `-web`) – woher Modelle kommen
- `tests/2026-10-09-abnahme.md` – Abnahme-Stand des Slice
- `asset-inventory.md` – wo Vorlagen und Assets auf den Platten liegen
- `esrpg-changes.md` – Änderungen an der ESRPG-Vorlage
- `setup-checkliste.md` – Einrichtung eines Rechners

## Themen → Datei

| Thema | Datei |
|---|---|
| Bewegung, GASP | `reference/gasp-einbau.md`, `reference/bewegung-einbau.md`, `superpowers/plans/2026-10-15-bewegung-runde-b.md` |
| Umrechnen (Retarget) | `reference/umrechner-vergleich.md` |
| Animationen sichten und kaufen | `reference/animations-sichtung-entfernt.md`, `reference/fab-animationspakete-2026-10-11.md` (12 Fab-Kaufkandidaten), Anleitung §39 (Sichtungskarten) |
| Bogen | `superpowers/specs/2026-10-17-bogen-kapitel-design.md`, `reference/bogen-dateien.md`, `tests/bogen-kapitel-handtest.md`, `analysis/2026-10-17-bogen-morgenbericht.md`, `analysis/2026-10-17-bogen-chat-abschluss.md`, `analysis/2026-10-13-sitzung-animationen-bilanz.md` (Bogen-Grundsatz 13.–14.10.: Gebaut, Fehler, Lehren), `analysis/2026-10-13-animationen-uebergabe.md` |
| Bäume, Holz | `superpowers/specs/2026-10-16-baeume-faellen-design.md`, `tests/baeume-faellen-handtest.md` |
| Rohstoffe, Pflanzen | `analysis/2026-10-16-kapitel-ressourcen.md`, `analysis/2026-10-17-pflanzen-rohstoffe-einbauplan.md`, `reference/ressourcen-sichtung-*.md` |
| Werkzeuge | `analysis/2026-10-15-kapitel-werkzeuge.md`, `superpowers/plans/2026-10-15-werkzeuge-beil-hacke-messer.md`, Abschluss + Nachtrag `analysis/2026-10-16-werkzeuge-teil1-abschluss.md`, Griff-Sockel Anleitung §45 |
| Kampf | `superpowers/plans/2026-10-14-unbewaffneter-kampf.md`, `superpowers/plans/2026-10-13-kampf-wumms.md`, `reference/treffer-fx-sichtung.md` |
| Crafting | `reference/crafting-stationen-rezepte.md`, `analysis/2026-10-05-crafting-leiter.md`, `superpowers/specs/2026-10-05-crafting-stufe1-design.md`, `analysis/2026-10-06-crafting-stufe1-abschluss.md` (Stufe 1: Entscheidungen, zurückgestellte Punkte), `tests/week-09-crafting-checkliste.md` |
| Wasser | `superpowers/specs/2026-10-04-wasser-design.md`, `superpowers/plans/2026-10-04-wasser.md`, `tests/week-07-wasser-checkliste.md` |
| Interface | `proposals/2026-10-06-interface-vorgabe-hud.md`, `proposals/2026-10-06-interface-vorgabe-fenster.md` |
| Fremde Spiele, Stil | `reference/fremde-spiele-analyse.md`, `analysis/2026-10-13-cd-videoanalyse.md` |
| Zustände (müde, kalt, verletzt) | `analysis/2026-10-15-kapitel-zustands-haltungen.md` |

## Ablage-Regeln für neue Unterlagen

- Dateiname beginnt mit dem Datum: `JJJJ-MM-TT-thema.md`.
- Entwurf → `superpowers/specs/`, Plan → `superpowers/plans/`, Bericht/Übergabe/Kapitel-Notiz → `analysis/`, Nachschlagewerk → `reference/`, Prüfliste → `tests/`.
- Neue lebende Dokumente oder Themen hier eintragen.
