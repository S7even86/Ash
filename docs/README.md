# Landkarte der Unterlagen

Zuerst hier nachsehen, dann gezielt einzelne Dateien öffnen. Große Dateien nur abschnittsweise lesen.

## Ordner

| Ordner | Was drin ist | Wann öffnen |
|---|---|---|
| `konzept/` | Spielkonzept V1 (md + docx) | Grundsatzfragen zum Spiel |
| `superpowers/specs/` | Entwürfe je Kapitel (`*-design.md`) | bevor ein Kapitel gebaut oder geändert wird |
| `superpowers/plans/` | Umsetzungspläne je Paket/Kapitel | beim Bauen eines Pakets; viele sind fertig |
| `decisions/` | feste Entscheidungen 0001–0011 (0011: UMPS als Grundlage, vorläufig; Umzugsplan `superpowers/specs/2026-11-04-umps-umzug-design.md`, Hersteller-Doku auf Deutsch `reference/umps-doku.md`, Discord-Tutorials `reference/umps-discord-tutorials.md`) | wenn eine Grundsatzfrage schon entschieden sein könnte |
| `proposals/` | Interface-Vorgaben (HUD, Fenster, Fassung 2), Content-Struktur, Crafting-Seiten | beim Bau von Oberfläche und Crafting |
| `anleitungen/` | Editor-Anleitung (wo man was einstellt), Rückweg zur Sicherung 15.10. | Bedienfragen im Editor |
| `reference/` | Nachschlagewerke: ESRPG, Lizenzen, Mesh-Quellen, Sichtungen, Einbau-Notizen | Fakten zu Paketen, Assets, Fremdsystemen |
| `analysis/` | Berichte, Übergaben, Kapitel-Notizen, Sichtungen, Stand-Dateien (nach Datum) | Verlauf und Begründungen nachlesen |
| `tests/` | Abnahme, Wochen-Checklisten, Handtests, Bilder, Testseiten | beim Prüfen und Abnehmen |
| `brainstorming/` | erste Ideensammlung 28.09. | selten |
| `fab-library/` | Exporte der eigenen Fab-Bibliothek (CSV/JSON) | prüfen, was gekauft ist |
| `concept-art/` | Konzeptbilder | Optik |
| `archiv/` | Abgelöste Unterlagen (alte Roadmaps 02.10./08.10., alte Fertig-Zeilen aus STAND, `stand-alt/` alte Stand-Dateien, `bogen/` Berichte des abgeschlossenen Bogen-Kapitels). Ältere Berichte verweisen teils noch auf den alten Ort in `analysis/` | selten |

## Lebende Dokumente (werden laufend gepflegt)

- **`STAND.md` – wo das Spiel steht, was offen ist, was auf S7even wartet (einzige Stand-Liste)**
- **`ROADMAP.md` – Ziel, Kapitel-Reihenfolge mit Stand, Phasen bis zum Slice und danach**
- `superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md` – Weg zum spielbaren Stand auf UMPS (Meilensteine M0–M2, Abhängigkeiten, Wege mit Für und Wider)
- `anleitungen/editor-einstellungen.md` – Editor-Anleitung (groß, über die §-Nummern lesen)
- `reference/lager-lizenzen.md` – Herkunft und Lizenz jedes übernommenen Pakets
- `reference/esrpg-v4-doku.md`, `esrpg-v5-doku.md`, `esrpg-intern.md`, `esrpg-community-wissen.md` – ESRPG, in eigenen Worten
- `reference/mesh-quellen.md` (+ `-fab`, `-platte`, `-web`) – woher Modelle kommen
- `reference/tier-pakete.md` – alle Tier-Pakete mit Ort, Format, Animationen und Lizenz
- `reference/musik-quellen.md` – alle Musik-Quellen mit Ort, Laufzeit und Lizenz
- `superpowers/specs/2026-10-31-stall-gehege-design.md` – Stall, Gehege, Trog und Anlocken
- `superpowers/specs/2026-11-02-ressourcen-stein-erz-design.md` – Stein/Erz und Kadaver (Kapitel 3): Stein-Fehler, Stufen-Abbau, Fragen; Plan `superpowers/plans/2026-11-02-ressourcen-stein-erz.md`
- `reference/schaden-werte.md` – alle Schadens-, Rüstungs- und Haltbarkeitswerte mit Quelle, Formel-Kette, Widersprüche (Kapitel 8); Entwurf `superpowers/specs/2026-11-02-schaden-eine-stelle-design.md`
- `analysis/2026-10-31-truhen-puppe-bericht.md` – drei Truhen, Kleiderpuppe, Stößel, Topf-Sperre (Kapitel 16)
- `analysis/2026-10-30-tiere-einbau-bericht.md` – eingebaute Tiere, Verhaltensgruppen, offene Punkte
- `tests/2026-10-09-abnahme.md` – Abnahme-Stand des Slice
- `tests/2026-10-21-offene-handtests.md` – alle offenen Handtests auf einen Blick
- `tests/2026-10-31-truhen-handtest.md` – Truhen, Puppe, Stößel, Topf-Sperre, Symbole (Kapitel 16), Seite `tests/seiten/truhen-handtest.html`
- `tests/2026-10-31-stationen-entscheidungen.md` – Vorschläge zu Kessel, Mühlstein, Pressfass, Bienenwachs, Seite `tests/seiten/stationen-entscheidungen.html`
- `tests/2026-10-29-lagerfeuer-kochtopf-handtest.md` – Lagerfeuer mit Kochtopf (Kapitel 16), Seite `tests/seiten/lagerfeuer-kochtopf-handtest.html`
- `tests/2026-10-29-schneiderbank-handtest.md` – Schneiderbank (Kapitel 16), Seite `tests/seiten/schneiderbank-handtest.html`
- `asset-inventory.md` – wo Vorlagen und Assets auf den Platten liegen
- `esrpg-changes.md` – Änderungen an der ESRPG-Vorlage
- `setup-checkliste.md` – Einrichtung eines Rechners

## Themen → Datei

| Thema | Datei |
|---|---|
| Bewegung, GASP | AGLS v2 (Klettern, Überspringen, Schwimmen aus dem Patreon-Paket): Entwurf `superpowers/specs/2026-11-02-agls-nutzung-design.md`, Plan `superpowers/plans/2026-11-02-agls-bewegung.md`; `reference/gasp-einbau.md`, `reference/bewegung-einbau.md`, `superpowers/plans/2026-10-15-bewegung-runde-b.md`, Abschluss `analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md`, Bilanz `analysis/2026-10-15-chat-bewegung-faust-bilanz.md` (Fehler, Lehren, Offenes 13.–15.10.) |
| Umrechnen (Retarget) | `reference/umrechner-vergleich.md` (Füße, 14.10.), `analysis/2026-10-19-umrechner-probe-arme.md` (Arme/Hände: Umrechner nicht die Ursache; `Tools/umrechner_probe.py`) |
| Kampf-Gerüste kaufen? | `analysis/2026-10-19-kampfgeruest-sichtung.md` (11 Fab-Gerüste, Koop/5.8/Bogen, Kandidaten Hyper CF v4 und ACF V4) |
| UMSE (Nachfolger von UMSP) – Neustart? | `analysis/2026-10-23-umse-sichtung.md` (Umfang, Abgleich mit Ash, Urteil: kein Neustart, fünf Referenz-Stellen) |
| Download-Ordner: 17 Pakete, Neustart oder direkte Verwendung | `analysis/2026-10-23-downloads-sichtung.md` (Moore, ACF Ultimate, Combat Game Sample, Anim-Pakete, Betten, UDS, Sensei; Koop-Prüfung über Namens-Spuren; Verwendung je Kapitel; Nachtrag 27.10.: Gesamtkatalog nach Kategorien, Neuzugänge 24.–26.10. mit Rangfolge, Dubletten) |
| Animationen sichten und kaufen | `reference/animations-sichtung-entfernt.md`, `reference/fab-animationspakete-2026-10-11.md` (12 Fab-Kaufkandidaten), Anleitung §39 (Sichtungskarten) |
| Bogen | **Abschluss Essential-Zielen** `analysis/2026-10-19-bogen-essential-abschluss.md` (19.–20.10.: Gebaut, Entscheidungen, Lehren, Offen), Handtest-Befunde `tests/2026-10-20-bogen-essential-handtest-befunde.md`, `analysis/2026-10-19-sichtung-boegen-pfeile-halter.md` (Lager-Karte 10: alle Bögen, Pfeile und Halter im Besitz, mit Herkunft und Dreiecken), `superpowers/plans/2026-10-19-bogen-essential-zielen.md` (Zielen/Spannen neu mit Essential Bow), `reference/essential-bow-abgucken.md` (Paket abgeguckt: Clips, Ablauf, Skelett), `superpowers/specs/2026-10-17-bogen-kapitel-design.md`, `superpowers/specs/2026-10-18-bogen-archer-bewegung-design.md` (Bewegung aus Archer Animset Pro), `archiv/bogen/2026-10-18-bogen-archer-nachtbericht.md`, `archiv/bogen/2026-10-19-bogen-nachtbericht.md` (Nacht 19.10.: Wegstecken, Pfeil, legendärer Bogen, Aufheben, Schießstand, Unterarm-Drall), `reference/bogen-dateien.md`, `reference/archery-abgucken.md` (Third Person Archery: Pfeilregen, Heat Vision, Zielhilfe, ohne Editor ausgelesen), `tests/bogen-kapitel-handtest.md`, `tests/2026-10-18-bogen-einstellrunde.md` (jeder Bogen, Köcher, Ziehen/Wegstecken mit Wechsel-Marken, Haupt-Animationen im Animationsfenster), `archiv/bogen/2026-10-17-bogen-morgenbericht.md`, `archiv/bogen/2026-10-17-bogen-chat-abschluss.md`, `analysis/2026-10-13-sitzung-animationen-bilanz.md` (Bogen-Grundsatz 13.–14.10.: Gebaut, Fehler, Lehren), `analysis/2026-10-13-animationen-uebergabe.md` |
| Bauen (Kapitel 6) | `superpowers/specs/2026-10-27-bauteile-house-forge-design.md`, Läden und Stall-Türen mit E `superpowers/specs/2026-11-01-fensterlaeden-mit-e-design.md`, Plan `superpowers/plans/2026-10-27-bauteile-house-forge.md`, Vorab `analysis/2026-10-28-bauteile-vorabpruefung.md`, Bericht `analysis/2026-11-02-bauteile-abschluss.md`, Handtest `tests/2026-10-28-bauteile-handtest.md`, Anleitung §58 (Entwurf Bauteile: House Forge Primitiv/Holz/Stein, im Entwurf 131, heute 125 Teile, Weg A über ESRPG-Bauen, später ablösbar), Bildbogen `tests/seiten/bauteile-sichtung.html` (63 Formen, `Tools/build_bauteile_sichtung.py`, Fotos `sichtung_bauteile_bilder.py`, Lager-Karte 14 `lager_ressourcen_karte.py bauteile`), `superpowers/plans/2026-10-10-paket-8-bauen-speichern.md` (Flagge, Speichern, Koop-Laden; eigenes Kapitel) |
| Kleidung (sichtbar am Körper) | `superpowers/specs/2026-10-25-kleidung-design.md` (Fragerunde 24./25.10.: Körper/Beine/Füße, ROG + Lederrüstung MetaHuman, Bauteile + Ausblend-Maske, Leinen-Unterkleidung), `superpowers/plans/2026-10-25-kleidung.md` (7 Aufgaben; Stand im Plan), `tests/2026-10-25-kleidung-handtest.md` (18 Punkte, Seite mit Urteils-Knöpfen), Anleitung §53 (Kleidung: Bauteile, Zuordnung, Masken, neues Stück), Lager-Sichtungskarte 12 (`Tools/lager_ressourcen_karte.py kleidung`, Fotos `sichtung_kleidung_bilder.py`, Seite `build_kleidung_lager_sichtung.py`) |
| Charakter-Erstellung (vor Spielbeginn) | `superpowers/specs/2026-10-25-charakter-erstellung-design.md` (Entwurf Weg 1: Datensatz, Tabellen, AC_AshFigur, Figur-Datei, Fenster mit Vorschau, zwei Teile), `superpowers/specs/2026-10-26-charakter-erstellung-frau-design.md` (Frau: Körper, Köpfe, Kleidung, offene Fragen), `analysis/2026-10-26-charakter-erstellung-uebergabe.md` (Übergabe 26.10. spät: Stand, erste Schritte, Regeln), `superpowers/plans/2026-10-25-charakter-erstellung-teil1.md` (Plan Teil 1, Aufgaben 0–5 gebaut 25./26.10.), `superpowers/specs/2026-10-26-charakter-erstellung-teil2-design.md` (Entwurf Teil 2: Haut-Auflagen Narben, Tätowierungen, Sommersprossen, Alter, Schmutz), `superpowers/plans/2026-10-26-charakter-erstellung-teil2.md`, `superpowers/plans/2026-10-27-charakter-tattoos.md` (Plan Tattoos: drei Zeilen, Farbe, mehr Motive) (Plan Teil 2, Aufgaben 1–4 gebaut 26.10., Aufgabe 0 Server-Ereignis offen), `tests/2026-10-26-charakter-erstellung-handtest.md` (Handtest 22 Punkte), Anleitung §55, `analysis/2026-10-25-charakter-erstellung-vorbereitung.md` (Fragerunde, Palette-Probe, Stand Figurwahl) |
| Schwert (Kapitel 2) | `superpowers/specs/2026-10-21-schwert-design.md` (Fragerunde 21.10.: Einhand, Eisen/Stahl/Endstufe, linke Hüfte quer, Parade mit Konter; Paket nach den Demos), `superpowers/plans/2026-10-21-schwert.md` (Teil 1: Gegenstände, Hüft-Halter, Werte, Rezepte), `reference/9cg-schwert-animationen.md` (gekauftes Animationspaket, Inhalt und Messung), `superpowers/plans/2026-10-23-schwert-teil2.md` + `analysis/2026-10-23-schwert-teil2-nachtbericht.md` (Teil 2 Kampf, Anleitung §50), `tests/schwert-handtest.md` (Handtest Teil 1), `superpowers/plans/2026-10-24-anim-testfigur.md` + `tests/2026-10-24-anim-testfigur-handtest.md` (Test-Figur mit 18 Animationssätzen, Anleitung §51), `superpowers/plans/2026-10-25-schwert-ps-bewegung.md` (Bewegung, Steuergefühl und Kombos aus Powerful Sword + 9CG-Sprint nach Ash, Befunde aus der Lager-Figur, Anleitung §52.2), `tests/2026-10-25-lager-schwert-figuren-handtest.md` (Lager-Schwertfiguren), `reference/zieh-animationen-quellen.md` |
| UMPS-Umzug U2 (Aufräumen, Ordner, Namen, Testkarte) | Bericht `analysis/2026-11-04-umps-u2-bericht.md` (Urteile, Umzug, CoreRedirects, Lehren), Handtest `tests/2026-11-04-umps-u2-handtest.md` |
| UMPS-Umzug U3 (Gegenstände, Rezepte, Stationen, Hausteile) | Plan `superpowers/plans/2026-11-05-u3-umrechnung.md` (geteilt in U3a Gegenstände und U3b Bauen, Antworten S7even, Umrechnung, vorhandene Skripte), Liste `analysis/2026-11-05-u3-nicht-umgezogen.md` (was nicht umzieht, mit Grund; Skript `Tools/ash_tables/u3_umfang.py`), Bericht U3a `analysis/2026-11-05-umps-u3a-bericht.md`, Handtest `tests/2026-11-05-umps-u3a-handtest.md` (Seite `tests/umps-u3a-handtest.html`), Skripte `Tools/ash_tables/u3_*.py` |
| Bäume, Holz | `superpowers/specs/2026-10-16-baeume-faellen-design.md`, `tests/baeume-faellen-handtest.md`, `analysis/2026-10-16-waldtest.md` (Wald-Leistung, Wind-Schatten) |
| Farming (Kapitel 15) | `superpowers/specs/2026-10-28-farming-design.md`, Plan `superpowers/plans/2026-10-28-farming.md` (16 Aufgaben in drei Teilen, Probe Kindklassen zuerst) (Fragerunde 28.10.: Kern, Ash-Tiefe, neue Pflanzen; ESRPG-Anbau ausgelesen mit Fehlerliste; Werte in Spieltagen) |
| Essen, Feld, Kochen | `superpowers/plans/2026-10-27-essen-umzug.md` (Umzug Lager → Ash: was wohin, Feldpflanzen-Stufen, Stationen, Quellen und Rezepte), Handtest `tests/2026-10-27-essen-umzug-handtest.md` (Seite `tests/seiten/essen-umzug-handtest.html`); Nährwerte und Verderben `reference/essen-werte.md`; Bericht `analysis/2026-10-28-essen-umzug-bericht.md` (Fortsetzung A–E ohne S7even); Lager-Karte `L_Sichtung_13_Essen`, Entscheidungen im Bericht (Abschnitt Entscheidungen und Anhang) |
| Rohstoffe, Pflanzen | `analysis/2026-10-16-kapitel-ressourcen.md`, Stein/Erz und Kadaver (Kapitel 3) `superpowers/specs/2026-11-02-ressourcen-stein-erz-design.md` + Plan `superpowers/plans/2026-11-02-ressourcen-stein-erz.md`, `analysis/2026-10-17-pflanzen-rohstoffe-einbauplan.md`, `tests/2026-10-17-pflanzen-handtest.md`, `analysis/2026-10-17-ressourcen-chat-abschluss.md`, `analysis/2026-10-16-ressourcen-sichtung.md` (Sichtungskarten, Gratis-/Kauf-Vorschläge), `reference/ressourcen-sichtung-*.md`, Rohstoff-Katalog (Auswahl ESRPG-Ersatz) `superpowers/plans/2026-10-12-rohstoffe-katalog.md` + Skripte `Tools/rohstoffe/` (suche, fab_suche, seite_bauen, blender_entwuerfe) |
| Werkzeuge | `analysis/2026-10-15-kapitel-werkzeuge.md`, `superpowers/plans/2026-10-15-werkzeuge-beil-hacke-messer.md`, Abschluss + Nachtrag `analysis/2026-10-16-werkzeuge-teil1-abschluss.md`, Griff-Sockel Anleitung §45 |
| Fab-Einkauf, Sale-Sichtung | `tests/seiten/fab-sale-2026-10.html` (Seite), `Tools/rohstoffe/fab_sale_seite.py` + `fab_sale_*.json` (Daten 14.10.), `reference/lager-lizenzen.md` |
| Waffen am Körper ohne Durchdringen | `reference/waffen-am-koerper-ohne-durchdringen.md` |
| Kampf | `superpowers/plans/2026-10-14-unbewaffneter-kampf.md`, `superpowers/plans/2026-10-13-kampf-wumms.md`, `reference/treffer-fx-sichtung.md`, `tests/2026-10-25-faust-handtohand-handtest.md` (25.10.: Faust-Clips auf Combat Master Hand-to-Hand, Anleitung §43.1) |
| Schaden, Haltbarkeit (Kapitel 8) | `reference/schaden-werte.md` (Bestandsaufnahme 02.11.), `superpowers/specs/2026-11-02-schaden-eine-stelle-design.md` (eine Tabelle, Schreib- und Prüfskript, vier Fragen) |
| Halterungen (Waffen am Körper), Hinrichtungen, geduckt sprinten | `superpowers/specs/2026-10-13-halterungen-design.md`, `superpowers/plans/2026-10-13-halterungen.md`, `analysis/2026-10-13-chat-animationen-lehren.md` (Abschluss 12.–13.10.), `analysis/2026-10-13-nachtbericht-animationen.md`, `analysis/2026-10-13-teilprojekt-b-vorschlag.md`, Anleitung §41 (Sockel einstellen), §42 (Animationen, Notifies, Sockel) |
| Crafting | `reference/crafting-stationen-rezepte.md`, `analysis/2026-10-05-crafting-leiter.md`, `superpowers/specs/2026-10-05-crafting-stufe1-design.md`, `analysis/2026-10-06-crafting-stufe1-abschluss.md` (Stufe 1: Entscheidungen, zurückgestellte Punkte), `tests/week-09-crafting-checkliste.md` |
| Schmiede, Metall-Stufen (Kupfer–Stahl), Stationsstufen, Schleifstein, Pfeilarten, Bögen-Modelle | `analysis/2026-10-05-crafting-leiter.md` (Abschnitt Werkzeug- und Pfeil-Leiter), `superpowers/plans/2026-10-11-werkzeug-leiter.md`, `superpowers/plans/2026-10-11-kupfer-stufe.md`, `tests/2026-10-17-schmiede-handtest.md`, Bericht `analysis/2026-10-17-asset-wechsel-sitzungsbericht.md` |
| Testkarte V2 (neue Ordnung nach Kapiteln) | `superpowers/specs/2026-10-28-testkarte-v2-design.md`, Plan `superpowers/plans/2026-10-28-testkarte-v2.md` (Bestand der alten L_AshTests 28.10., Räume, Bau-Weg, offene Fragen) |
| Wasser | `superpowers/specs/2026-10-04-wasser-design.md`, `superpowers/plans/2026-10-04-wasser.md`, `tests/week-07-wasser-checkliste.md`, Plugins Riverology/Oceanology: `analysis/2026-10-29-wasser-plugins-bericht.md`, `tests/2026-10-29-wasser-plugins-handtest.md`, Anleitung §61 |
| Himmel und Wetter | `superpowers/plans/2026-10-27-himmel-wetter-uds.md` (Ultra Dynamic Sky, Plan 27.10.), Fragerunden `analysis/2026-10-02-fragenkatalog-wetter.md` und `analysis/2026-10-10-fragerunde-wetter-antworten.md`, alter Stand `superpowers/plans/2026-10-03-wetter-schritt-1.md` |
| Interface | `proposals/2026-10-06-interface-vorgabe-hud.md` (seit 05.11. §1a Lebensanzeige und Schnellleiste für U4a), `proposals/2026-10-06-interface-vorgabe-fenster.md`, Fassungen je Fenster `proposals/2026-10-08-interface-fassung2/` (seit 05.11. mit den UMPS-Fassungen für Inventar, Herstellen, Kiste, Karte, Handel, Menüs), Bauschritte `superpowers/plans/2026-11-05-u4a-schritte.md` und `…-u4b-schritte.md`, Prüfung Texte und Schrift `analysis/2026-10-28-text-schrift-pruefung.md` (Übersetzungslücken, Schreibfehler, Reste der ESRPG-Schrift; behoben), Handtest `tests/2026-10-28-text-schrift-handtest.md` (Seite `tests/seiten/text-schrift-handtest.html`), Prüfung `Tools/check_schrift.py` |
| Noch sichtbare ESRPG-Low-Poly-Modelle | `reference/esrpg-lowpoly-liste.md` (21.10., aus `Tools/lowpoly_liste.py`: Blueprints, Rezept-/Beute-Gegenstände, Testkarte) |
| Fremde Spiele, Stil | `reference/fremde-spiele-analyse.md`, `analysis/2026-10-13-cd-videoanalyse.md` |
| YouTube-Videos auswerten und nachbauen | Skill `.claude/skills/video-analyse/SKILL.md`, Skript `aufbereiten.py` im selben Ordner |
| Symbole Beeren, Pilze, Harz, Kräuter: Nachwahl | Seite `tests/seiten/symbole-auswahl.html` (`Tools/build_symbole_auswahl.py`), Entwürfe `Tools/blender/symbole_entwuerfe.py` |
| Projekt-Pflege (STAND, Roadmap abgleichen) | Skill `.claude/skills/projekt-aktualisieren/SKILL.md`, `ROADMAP.md`, `superpowers/specs/2026-10-23-projekt-aktualisieren-design.md`, `superpowers/plans/2026-10-23-projekt-aktualisieren.md`, Skript `Tools/stand/abgleich.py`, Seite `tests/seiten/projekt-uebersicht.html` |
| Zustände (müde, kalt, verletzt) | `analysis/2026-10-15-kapitel-zustands-haltungen.md` |

## Ablage-Regeln für neue Unterlagen

Die vollständigen Regeln (Ordner, Namen, Gliederung, Routine am Chat-Ende) stehen im Skill `.claude/skills/unterlagen-ablage/SKILL.md`.
