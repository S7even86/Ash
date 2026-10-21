# Stand Ash

Hier steht, wo das Spiel gerade steht und was offen ist. Es ist die **einzige** Liste dafür. Einzelheiten stehen in den verlinkten Kapitel-Dateien.

**Pflege-Regeln**
- Jeder Chat trägt am Ende ein, was fertig wurde, was neu offen ist und was auf S7even wartet. Kurz: eine Zeile pro Punkt, dazu ein Verweis.
- Erledigtes von „Offen“ nach „Fertig“ verschieben, nicht doppelt führen. Unter „Fertig“ bleiben nur die letzten 14 Tage, aufgeräumt wird beim Abschluss jedes Kapitels.
- Arbeitsweise seit 17.10. ([Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md)): Kapitel zuerst, ein Kapitel baut im Editor, eins bereitet ohne Editor vor, kein neues Bau-Kapitel ohne Handtest des vorigen, ein Chat pro Kapitel. Neue Ideen kommen nach `brainstorming/`, nicht hierher.
- Letzte Pflege: 17.10.2026 (Zusammenführung aus den alten Stand-Dateien, siehe ganz unten).

## Kapitel-Reihenfolge (S7even 17.10.)

| Nr. | Kapitel | Stand |
|---|---|---|
| 1 | Bogen abschließen (Runde 4 Feuer-/Giftpfeile später, Einzelpunkt 9) | fertig, Handtest abgenommen 21.10. |
| 2 | Schwert-Kampf auf Faust-Niveau (erster Lauf des Skills neue-waffe-werkzeug) | nächstes Bau-Kapitel (Fragerunde ohne Editor vorbereitet) |
| 3 | Rohstoffe Stein/Erz und Kadaver | – |
| 4 | Werkzeuge Teil 2 (Scharfer Stein, Hämmer, Schaufel, Feldhacke, Gießkanne, Angel, Zünder) | – |
| 5 | Ernte-Animationen Axt/Spitzhacke | – |
| 6 | Bauen und Speichern (altes Paket 8) | – |
| 7 | Ausdauer-Management + Haltung „müde“ | – |
| 8 | Kapitel Schaden (alle Werte an einer Stelle) | – |
| 9 | Klettern und Überspringen | – |
| 10 | Eigene Figuren / MetaHuman-Stufen, danach Gegner-KI | – |
| danach | Slice zusammensetzen: Pakete 9–12, Tal neu, Wetter-Zwischenlösung, Politur, Freundes-Test; nach dem Slice Himmel und Wetter | – |

Beim Wechsel Bogen → Schwert: Archiv-Umzug fertiger Unterlagen nach `docs/archiv/` (S7even 17.10., kein Chat aktiv).
Erledigt aus der alten Roadmap (A–E): Sichern, Testkarte, Abnahme bis auf Block 8, Gegenstands-BPs, Pakete 7c–7e. Alte Roadmap: [08.10.](analysis/2026-10-08-gesamtueberblick-roadmap.md)

## Läuft gerade

- **Animations-Ordnung (20.10. nachts, Sitzung „Schuss-Kombo“, Auftrag S7even „Namen passend, Unbenutztes raus, Nachtmodus“):** Inventar aller 2206 Clips/Blend Spaces/Zielversätze unter `Ash/Characters/Animations` (Erreichbarkeit von den Spiel-Wurzeln, Tabellenzeilen in Blueprint-Vorgaben/ESRPG-Tabellen/Skripten): 999 im Spiel, 139 nur über unbenutzte Zeilen, 46 nur in Skripten, 991 unbenutzt. **Gebaut:** 1018 unbenutzte Clips nach `/Game/Ash/_Archiv/Animations/…` verschoben (nicht gelöscht; Liste `Tools/ash_tables/anim_plan_20261020.json`), 27 unbenutzte Archer-Zeilen aus `DT_AshAnimations_Player` gelöscht (414 → 387, Liste in `docs/reference/animationen.md`). **Falle:** zuerst waren 142 Zeilen weg – 115 ESRPG-Standardzeilen (Jump_*, HitReaction_*, Reload_*, Shoot_*, Emote_*, Gegner_Treffer_*) werden von ESRPG-Blueprints und BFL_AshWorld per Namen im Graphen angesprochen, unsichtbar für Vorgaben- und Tabellen-Suche; per Binär-Suche in allen .uasset gefunden, Zeilen und 112 Clips zurückgeholt, 379 benutzte Clips umbenannt nach Schema `A_Ash_<Bereich>_<Aktion>_<Zusatz>` (Bow / BowMove / BowMocap / Fist / Tool / Enemy / Base; `_Crouch`, `_Upper` statt `_Oben`, `_Edit`; `BS_Ash_…`, `AO_Ash_…`, `AM_Ash_…`); Grundbewegung (MH/AS_*, GASP_MH, Retargeted = Motion Matching, 697) behält die Quellnamen. Umbenennung im Editor (`Tools/anim_ordnung_editor.py`, Verweisende wurden dabei gleich gespeichert, keine Umleitungen übrig), Skripte und lebende Docs per `Tools/anim_namen_ersetzen.py` (383 Stellen; Verlaufsdokumente in docs/superpowers, docs/analysis, docs/tests behalten die alten Namen – Zuordnung alt → neu in `docs/reference/animationen.md`), Skripte, die Namen aus Quellnamen zusammensetzen (`kampf_setup.mh`, `bogen_setup.eb_pose`, `check_bogen.sva_anim`, `werkzeug_setup`, `bewegung_setup`), schlagen jetzt in `Tools/anim_namen.json` nach. Zeilennamen (`Ash_Bogen_Ess_*`, `Faust_*`, `Werkzeug_*`) unverändert. Prüfungen nach dem Umbau: ess_ablauf, kern, schlag grün; kombo_ohne_pfeile an das Erstladen (Langbogen-Sitzung) angepasst; `check_combat_anims` ist veraltet (erwartet die Ninja-Treffer von Paket 7a, seit 12.10. durch die Survival-Pack-Clips ersetzt – kein Umbau-Fehler); `check_weapons tabelle` meldet das Holzbogen-Rezept „Start/Holz/1“ statt „Beruf/Holz/2“ = Bogen-Leiter der Langbogen-Sitzung, Prüfung dort nachziehen; `check_gasp_bewegung laufen` bricht ab (Teil hängt an der am 14.10. gelöschten Spike-Figur), Teil `normal` grün (ABP_AshFigur, 52 Bilder/s). Nach der Rückholung erneut grün: ess_ablauf, kombo_ohne_pfeile. **Lehren:** `EditorAssetLibrary.rename_asset` hinterließ hier keine Umleitungen, sondern speicherte die Verweisenden direkt (auch `Vendor/GASP/…/PSD_SM_CMC_Idles` und `MetaHumans/Common/…/metahuman_base_skel`); ABP_AshFigur, ABP_AshBewegung und DT_AshAnimations_Bandit wurden dadurch mitgespeichert. Abgestimmt mit den Sitzungen Langbogen, Werkbank (Blender) und Rezepte: kein Editor-Zugriff von dort während des Umbaus. **Handtest S7even:** Bogen (zielen/spannen/schießen/Kombo), Faust-Kombo, Werkzeuge und Laufen kurz anspielen – alles soll aussehen wie gestern; fehlt eine Animation (T-Pose), Name in `docs/reference/animationen.md` nachschlagen.
- **Nacht-Rest (20.10.):** Werkbank-Sitzung wartet auf „fertig“, um das Blender-Modell zu importieren; Langbogen-Sitzung ebenfalls freigeben.

- **Einstellungen: Render-Auflösung, Sprache Deutsch/Englisch, Texte vereinheitlichen** (S7even 19.10., Chat „Archery“): Render-Auflösung fertig (f480d959c, Reiter Grafik); Sprache Deutsch/English umschaltbar (fe1281825, wirkt im Spiel, im Editor-Play nur gespeichert; Übersetzungen Tools/sprache, Anleitung §48); Handtest im gepackten/Standalone-Spiel offen; Übersetzungsdateien committet (4ddff021e) → [Plan](superpowers/plans/2026-10-19-einstellungen-render-sprache.md)
- **Bogen-Kapitel** (eigener Bogen, Weg C): Runden 1–3, Biegen, Köcher am Rücken, Kombo, gebeugter Arm, Bögen aus Pflanzenschnur gebaut (17.10.); 18.10. nachts die ganze Bogen-Bewegung auf Archer Animset Pro umgestellt (alle Richtungen, Dreh-Schritte, Anlauf/Stopp, Zielen-Ablauf, Ausweichen, Treffer, Tod, Fallen, Ziehen) → [Nachtbericht](analysis/2026-10-18-bogen-archer-nachtbericht.md); 18.10. tags/abends: je Bogen eigener Hand- und Rücken-Sockel, englisch (`AshGrip_Bow_<Hunter|Wood|Long|Legend>`, `AshHalter_Ruecken_Bow_<…>`), Sehne folgt dem Finger-Sockel `AshString_R` auch im Animationsfenster, Sehnen von Grund- und Langbogen gerichtet, Wechsel-Marken in Ziehen/Wegstecken → Einstellrunde [tests/2026-10-18-bogen-einstellrunde.md](tests/2026-10-18-bogen-einstellrunde.md): **Blöcke A–C fertig (Hand, Rücken, Ziehen/Wegstecken; alle vier Bögen auf der Zuglinie, Zugweg je Bogen `StringFull`), Block D: Unterarm-Drall in 256 Animationen ins Handgelenk verlegt (19.10. nachts)**; Nacht 19.10.: Wegstecken-Haltung, Pfeil auf dem Bogen, legendärer Bogen dicker, Aufheben ohne Gleiten, Schießstand im Raum Schlafen von L_AshTests (Betten jetzt in Später 3) → [Nachtbericht](analysis/2026-10-19-bogen-nachtbericht.md); 19.10. vormittags: Maus beim vollen Spannen wieder frei, Hand beim Zielen an der Sehne (Stellknopf SehneHand), beim Ziehen auf der Zuglinie (Pfeil gerade), Bogen trotz Ellbogen-Beugung gerade; Prüfung `ellbogen` rot seit Archer (150° gespannt); **S7even 19.10. mittags: „richtige Richtung, aber weit weg von gut“ – Zielen/Ziehen wird mit einer anderen Vorlage neu gemacht (S7even wählt sie); Archer hat keine Zielhaltung ohne gezogene Sehne (Hände beim Zielen 67 cm, gespannt 75), der Sehnen-Griff (`SehneHand`, `ellbogen_gegen`) ist nur eine Zwischenlösung und bis dahin an**; offen: Finger verdreht (Screenshot fehlt), Sehne im Spiel auch beim Laufen? Handtest offen, dann Runde 4/5. → [Entwurf](superpowers/specs/2026-10-17-bogen-kapitel-design.md), [Abschluss 17.10.](analysis/2026-10-17-bogen-chat-abschluss.md)

## Wartet auf S7even

**Handtests**
- **Sammel-Prüfdokument aller offenen Handtests (21.10.):** [tests/2026-10-21-offene-handtests.md](tests/2026-10-21-offene-handtests.md), Seite https://claude.ai/artifact/4EiJZbZf59Rm9aEpBHDqQY (Urteile im Seitenspeicher, Sammlung `bewertung`) – kurze Tests, Tests mit eigener Liste, Koop, eigenes Spielfenster, dazu vier vermutlich überholte Punkte zum Bestätigen.
- **Werkbank neu (20.10., Blender Variante K):** auf der Testkarte eine Werkbank setzen und prüfen: Vorderseite (Schubfächer) zum Spieler, Rückwand hinten; Größe 181 × 79 × 186 cm passt neben Mörser/Lagerfeuer; nach dem Bauen sichtbar; Holz dunkel genug. Play-Prüfung `check_building_meshes.py` grün (21.10. 00:50, Setzprüfung wahr, 6 Bauteile, 0 Fehler) → Vorschau `Tools/blender/out/SM_AshWorkbench_001_vorschau.png`
- Kampf-Grundlage (Chat „Vorlage“ 19.10.): Hyper-Demo und ACF-Demo (Discord) anspielen; die schlimmsten Animations-Stellen im Spiel benennen (Clip, Moment); DCS-Autor nach Koop fragen, falls DCS im Rennen bleiben soll → [Sichtung](analysis/2026-10-19-kampfgeruest-sichtung.md)
- Fab-Sale bis 17.10. 23 Uhr: deine Ja/Vielleicht-Liste (20 Angebote) entscheiden und selbst kaufen; Empfehlung zuerst Kubold Sword Animset, Waffenpaket mit Scheiden, Kampf-/Schwert-Töne, Treffer-Effekte, zwei MetaHuman-Kleidungssets → [Seite](https://claude.ai/artifact/9x6QofJKnaSVteeXrh76zG), Daten `Tools/rohstoffe/fab_sale_*.json`
- **Bogen-Sichtung (19.10., Chat „Bögen im Lager“):** Lager-Karte `/Game/Sichtung/L_Sichtung_10_Bogen` mit 58 Modellen in drei Reihen (Bögen 1–23, Pfeile 24–38, Halter 39–58, blaue Schilder mit Name und Paket) – Nummern nennen (gut / weg / Frage); Fragen dort: LongBow Pack von F: (❌ Lizenz) trotzdem auf die Karte? Autor von Sketchfab `bow_arrow` klären. Befund: nur der Quixel-Scan-Bogen (1) hat Slice-Qualität, einen Rücken-Bogenhalter als Modell gibt es in keinem Paket. → [Sichtung](analysis/2026-10-19-sichtung-boegen-pfeile-halter.md)
- **Bogen Zielen/Ziehen – neue Vorlage wählen (19.10. mittags):** Sparrow-Probebilder aus `Vendor/ArcherySystem` (8 Posen auf dem Original-Mannequin, ohne Bogen) in `Ash/Saved/BogenRig/Sparrow_Uebersicht_seite.png`/`_vorn.png`; Sparrow hat Zielen mit Hand an der Sehne (`AimingCustom`), Durchziehen (`Primary_Fire_Slow_Altered`, tief `RMB_Drawback`/`RMB_Loop`) und Griff zurück an die Sehne nach dem Schuss (`Fire_Arrow`). Bei Ja: Umrechnen auf die Figur in den neuen Ordner `MH/Sparrow` (dein Ja für den Ordner nötig) → [Nachtbericht](analysis/2026-10-19-bogen-nachtbericht.md)
- Handtest k4 (Block-Bruch) aus dem Faustkampf.
- Bäume fällen → [tests/baeume-faellen-handtest.md](tests/baeume-faellen-handtest.md)
- Kupfer-Stufe und Werkzeug-/Pfeil-Leiter: Seite https://claude.ai/artifact/2oHCJoqfi3xZfYTH69YrvK (16 Schritte), vorher Konsole `ke * AshTestBeruf Schmieden 3` + `Holz 3`, Schmelzofen neu bauen; Testkisten stehen (geprüft 17.10.) → [Liste](tests/2026-10-17-schmiede-handtest.md), [Sitzungsbericht](analysis/2026-10-17-asset-wechsel-sitzungsbericht.md) (Chat „Asset-Wechsel“)
- Halterungen: Koop-Test und Menüzeile.
- Handtest 4 Animationen (Halterungen, geduckt sprinten, Kampf, Sitzen, Fragen zu Teilprojekt B; 45 Punkte, noch nicht begonnen) → Seite https://claude.ai/artifact/PheLriAxEX5wEoUhm6dGdR, [Abschluss](analysis/2026-10-13-chat-animationen-lehren.md) (Chat „Animationen“ 12.–13.10.)
- Halter-Sockel der Waffen am Körper selbst ausrichten (Sockel `AshHalter_L_/R_/Ruecken_<Name>`, Vorschau = Spiel) → Anleitung §41.1 (Chat „Animationen“ 12.–13.10.)
- Abnahme Block 8 (Koop in zwei Fenstern, Host beendet Welt, Esc im Standalone, Hammer per Klick) → Abnahme-Seite JymP8Q1RJRocW6vEQ9q8et.
- `L_AshTests` speichern (Wasserfläche, Schwimm-Volumen, Reibung 12).
- **Werkbereich im Raum Herstellen (19.10.)**: aufgebaut und gespeichert. Selbst ausprobieren: Stationen öffnen, mit Zutaten aus der Kiste herstellen (Eisen/Stahl vorher `ke * AshTestBeruf Schmieden 3`) → Anleitung §49

**Entscheidungen aus den Chats (Abgleich 17.10.)**
- **Eilig:** Fab-Sale-Auswahl (Seite 9x6QofJKnaSVteeXrh76zG, 20 Ja/Vielleicht, ca. 216 €) – Sale endet **17.10. um 23 Uhr**. Kaufen macht S7even. (Chat „Offen“)
- Gegenstands-Vorschläge ESRPG-Item → Ash-Item: Seite 5Nn3ttP3ycgLiMYkZgKKU1 (16 Gegenstände, 61 Vorschläge) mit Nehmen/Vielleicht/Nein bewerten, danach folgt ein Plan. (Chat „Claude RC“)
- Bogen-Ziehen: Vorschlag zur Bewegung (greift auf Kopfhöhe, zu schnell) freigeben oder nicht; vorher im Bogen-Kapitel nachsehen, ob es dort schon gelöst ist. → [Bilanz 13.–14.10.](analysis/2026-10-13-sitzung-animationen-bilanz.md) §5 (Chat „Animationen“)
- Bogen: Pfeil-Anzeige und Schleichen mit Bogen nach den Korrekturen vom 14.10. bestätigen (kann durch das Bogen-Kapitel überholt sein). → [Bilanz 13.–14.10.](analysis/2026-10-13-sitzung-animationen-bilanz.md) §5 (Chat „Animationen“)
- Schwert-Ziehen: Kandidat 26 (ESS) oder 03 (Kubold SnS), 52 Kandidaten gesichtet → [Quellen](reference/zieh-animationen-quellen.md) (Chat „Animationen“)
- Pflanzen-Rohstoffe: Handtest an der Pflanzenreihe im Wald (L_AshTests ist gespeichert) → [Handtest](tests/2026-10-17-pflanzen-handtest.md) (Chat „Ressourcen bearbeiten“)
- Modelle noch offen: Tonkrug, Ort der Ruine, Kleidung, Palisade, altes Bett, Nekromanten-Stab, Name des legendären Bogens. (Chat „Asset-Wechsel“)
- Legendärer Bogen: Rezept erst mit dem ersten Boss (Zutat vom Boss, S7even 19.10.); Vorschlag für die übrigen Zutaten steht im Bogen-Abschnitt. (Sitzung „Bogen-Leiter“)
- **Legendärer Bogen neu bauen (Blender), S7even 21.10.:** „sehr dünn, der Cool Bow hat eine gute Dicke; roter Griff eher schwarz; aufpeppen“. S7even zur 1,5-fach-Fassung im Spiel: „zu dick, vor allem an den Wurfarmen, wuchtig, Schlange kaum zu erkennen“ – `bogen_dicker.py` streckte alles gleichmäßig, auch die Schlange. Neu `Tools/blender/bogen_dicker2.py`: nur das Holz, Zielradius je Stelle (`ziel=<Griff>/<Wurfarm>/<Spitze>` cm, geglättetes Profil, Faktor 1–4), Schlange und Haken nur nach außen mitgerückt. Original: Radius Griff 1,1 / Wurfarm 0,5 / Spitze 0,4 cm; Cool Bow ~1,9. Vorschläge in `Ash/Saved/BogenRig/Legend_Vorschlag/` (nicht im Repo): `Legend_z1.4-1.0-0.7.fbx`, `Legend_z1.7-1.3-0.8.fbx`, `Legend_z2.0-1.6-0.9.fbx` (Stufen 1–3), `albedo_schwarzgriff.png` (roter Griff in der Albedo auf schwarz umgefärbt), Renderbilder `ist_*.png`, `ziel_*.png` (`Tools/blender/bogen_render.py`, beliebig viele Bögen untereinander), Seite https://claude.ai/artifact/Ls3sF9eF4divSjH26rQtn9, KI-Konzeptbild `konzept_ki_1.png` (Ideen: schwarzer Ledergriff, Runen auf den Wurfarmen, Knochen-/Geweihspitzen, Bronzebeschläge). Befund heute: die Zierteile (Line017/018 „Zierranke“, Haken) haben keine brauchbare UV und rendern weiß – beim Neubau neu modellieren oder mit eigenem Material belegen. Einspielen danach wie 19.10.: `bogen_leiter.py legend_dick <F>` + `bogen_setup.py bogen_import neu Legend` + `bogen_griff.py sehne` + Zugweg. S7even 21.10.: „K1 = Konzeptbild nachbauen“ → **neuer Bogen prozedural gebaut** (`Tools/blender/legend_bauen.py`: Holz als Rohr mit UV, Radien Griff 1,9 / Wurfarm 1,5 / Spitze 0,8 cm, Biegung 11,5 + Rückschwung 7,5 cm, 11 Leder-Windungen, 4 Bronzeringe, zweiteilige Knochenspitzen mit Schimmer, Sehne als eigenes dünnes Teil für `bogen_rig.py`; 151 cm; Textur `legend_textur.py`: Maserung + Bronze-Runen, 2048²), Dateien `SM_AshLegendBow_K1.fbx` + `T_AshLegendBow_D.png` in `Legend_Vorschlag/`, Bilder `k1_*.png`, Seite aktualisiert. Fünf Material-Slots (Holz/Leder/Bronze/Knochen/Sehne) – beim Einspielen Materialien in `/Game/Ash/Items/LegendBow` anlegen (S7even vorher fragen, Content-Regel). Wartet auf S7evens Freigabe.
- Stimme der Banditen-Rufe; Kaufbelege für zwei Animationspakete. (Chat „Animation Grundbewegung“)
- Soll aus `reference/waffen-am-koerper-ohne-durchdringen.md` ein Skill werden? (Chat „Offen“)
- ARK DevKit auf I: installieren? (Chat „GitHub repository review“)
- Feld „Nummer eingeben → Platz wählen“ auf der Animations-Sichtungsseite gewünscht? (Chat „ESRPG-Inhalte entfernen“)
- Animationspakete kaufen? Empfehlung: zuerst die Sichtungskarten durchgehen, dann RBStudio „100+ Survivors“ (15,92 €) als günstigen Test; Lücken Messer, Tauchen, Sterben mit Kandidaten. Kaufen macht S7even. → [Fab-Prüfung](reference/fab-animationspakete-2026-10-11.md) (Chat „Animationen 11.10.“)
- Gepusht 21.10. abends: 73 Commits auf `phase0-fundament` (bis fafc40981, Bogen, Köcher, Pflanzen, Ordnung, Essential Bow).
- Bogen Runde 4: Wahl der Schussarten – (a) Plätze am Bogen + R, (b) zwei Plätze im K-Fenster + R, (c) Schussarten als Felder in der Aktionsleiste 1–9 (Idee S7even, noch unsicher); dazu Auswahl der Fernkampf-Vorteile (Vorschlag Stufen 2–7) absegnen → [Entwurf](superpowers/specs/2026-10-17-bogen-kapitel-design.md) „Tasten ohne Kollision“ / „Fertigkeiten Fernkampf“ (Chat „Archery“ 18.10.)
- Bogen: sollen die doppelten Werkbank-Einträge „(Pflanzenschnur)“ im Namen tragen (bisher zweimal „Hartholzbogen“)? (Chat „Waffen“)

**Entscheidungen** (Stand 10.10., noch nicht neu abgeglichen)
- Tags für Interface und Wasser setzen (nach Block 8).
- Render-Auflösung als Einstellung: Stufen oder Schieber?
- ESRPG ablösen: Stufe 0 (Löschrunde 1, 215 MB) jetzt? Stufen 1–2 vor oder nach dem Slice? → [0009](decisions/0009-esrpg-abbau.md)
- Kern-Schleife: Wiedereinstieg am Bett oder Bett + Schlafrolle.
- Wiedereinloggen (Abnahme-Punkt „Spieler nach Wiedereinloggen nicht mehr zusammen“) genauer beschreiben.
- Plan Teil 2: Namen von Dorf und NPCs, Taste für Mana-Sicht, Vision-Bilder, Ruined Crypt ja/nein, Ort der Ruine.
- Deutsche Rezeptnamen; nächste Crafting-Stufen.
- Sketchfab-Auswahl (17 CC-BY-Modelle), Herkunft MCO_Mocap_Basics und Motifect klären.
- Etwa 49 GB alte Sicherungen löschen?
- Ressourcen-Sichtung Stein/Erz: Auswahl offen (Holz ist ausgewählt und gebaut, Karten sind neu gebaut). → [Sichtung](analysis/2026-10-16-ressourcen-sichtung.md)
- **Fab-Sale (endet 17.10. 23 Uhr):** Kauf-Vorschläge Ressourcen prüfen – Esche (Dekogon Ash Trees 31,20 €), Erzadern-Materialien (8,90 €), Shatter Stone als Bruchstufen-Vorlage (22,28 €), MAE Beech Forest (31,20 €). → [Sichtung](analysis/2026-10-16-ressourcen-sichtung.md) §7.3 (Chat „Ressourcen bearbeiten (fork)“)
- Launcher: „Megascans: Chopped Wood“ und „Nordic Coast“ kamen nicht im Lager an – noch einmal hinzufügen oder streichen? Iceland lädt noch, danach kurzer Kartenlauf mit geschlossenem Ash. (Chat „Ressourcen bearbeiten (fork)“)

## Vorgemerkte Einzelpunkte (zu den Kapiteln oben)

1. Ernte-Animationen für Axt und Spitzhacke (empfohlen) → [Abschluss 15.10.](analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md) §5
2. Klettern und Überspringen (GASP-Traversal, Ausstieg aus dem Wasser) → [Runde B](superpowers/plans/2026-10-15-bewegung-runde-b.md) §9
3. Schwert-Kampf auf das Niveau des Faustkampfs bringen.
4. Ausdauer-Management und Haltung „müde“ → [Zustands-Haltungen](analysis/2026-10-15-kapitel-zustands-haltungen.md)
5. Kampf-Wumms: restliche Aufgaben → [Plan](superpowers/plans/2026-10-13-kampf-wumms.md)
6. Werkzeuge Teil 2: Scharfer Stein, Hämmer, Schaufeln, Feldhacken, Gießkanne, Angel, Zünder (jeweils eigene Fragerunde) → [Kapitel Werkzeuge](analysis/2026-10-15-kapitel-werkzeuge.md)
7. Ressourcen Stein/Erz und Kadaver → [Kapitel Ressourcen](analysis/2026-10-16-kapitel-ressourcen.md)
8. Neues Kapitel Schaden: alle Schadens- und Haltbarkeitswerte an einer Stelle einstellbar. **Erinnerung (S7even 21.10.):** Pfeilweite/Pfeiltempo, Kraft und Spannzeit je Bogen liegen bisher nur als drei Werte in `AC_AshBogen` (BogenTempo/BogenKraft/BogenSpannzeit, §47) – im Schaden-Kapitel entscheiden, ob sie an die Bogen-Blueprints (BP_AshBow, HunterBow, LegendBow) wandern; Schussmodul liest sie dann vom ausgerüsteten Gegenstand.
8a. Halterungen: Zeitpunkt beim Ziehen/Wegstecken (wann die Waffe am Körper verschwindet) und Handposition, nach der Sockel-Runde → [Abschluss](analysis/2026-10-13-chat-animationen-lehren.md) „Offen“

9. Bogen Runde 4: Feuer- und Giftpfeil (Harz und Eisenhut stehen jetzt in den Tabellen), Mehrfachschuss, Pfeilregen – braucht Fertigkeiten (Paket 9); Archery-Projekt ist abgeguckt (18.10., ohne Editor) → [Referenz](reference/archery-abgucken.md); Text „SKY MATERIAL“ auf dem Bogen-Modell entfernen. → [Abschluss 17.10.](analysis/2026-10-17-bogen-chat-abschluss.md) „Offen“
10. Free100Animations umrechnen und einbauen (liegt im Lager, Doppel gelöscht 14.10.; vorher Wurzelweg prüfen, Herkunft in `reference/lager-lizenzen.md`). → [Bilanz 13.–14.10.](analysis/2026-10-13-sitzung-animationen-bilanz.md) §5
11. Koop prüfen: Kommt die Geh-Taste beim Server an (AshServerGehen/AshServerJoggen)?
12. Animal Pack Ultra (wieder im Lager): sichten und den Wurzelweg testen, Lizenz vor Release klären.
13. Crafting-Liste `reference/crafting-stationen-rezepte.md` ist veraltet → `python Tools/build_crafting_list.py "<Datum>"`.
14. Pflanzen Schritt 4: eigene Symbole und Boden-Modelle für Beeren, Pilze, Harz, Kräuter, Flachs, Hanf und Pflanzenschnur (heute Platzhalter). → [Einbauplan](analysis/2026-10-17-pflanzen-rohstoffe-einbauplan.md) §4, §8
15. ~~Rezept-Werkzeug `Tools/build_recipe_info.py`: Bauteil-Rezepte in die Quelle~~ erledigt 17.10. (Commit d61fb4ab0), siehe „Fertig“.
16. Gift-Zustand für Fliegenpilz (essen) und Giftpfeil – zusammen mit den Tränken. → [Abschluss Ressourcen](analysis/2026-10-17-ressourcen-chat-abschluss.md)
17. Bogen-Reste (21.10.): Koop-Geh-Taste erreicht den Server nicht (`check_bogen.py koop_gehen` rot; am PC „Replicates“ des Ereignisses AshServerGehen mit AshServerDodge vergleichen); Zucken beim ersten Ausrüsten nur umgangen (`AC_AshHolster.ZiehEin` 0, Quelle des Oberkörper-Sprungs offen); 5.15 Rückmeldung je Kombo-Schuss (Einzelheiten von S7even fehlen); Reste von Zustand 7 beim nächsten Umbau streichen; Legendärer Bogen neu (Blender) und Rezept mit dem ersten Boss; Bogenwerte je Bogen → Punkt 8. **Rote Flugspur (DrawDebugLine) ist zum Testen an** – vor einem Build in `BP_AshPfeil` → Class Defaults → Ash › Pfeil → Spur abhaken (Pfeiltempo seit 21.10. abends 7000).

## Später / geparkt

- Abstand mit Lock-on verändert sich bei der Seitrolle (Handtest 07.10., offen) und Rollen-Feinschliff → Animations-Kapitel; Messharness `Tools/check_dodge_release.py`
- Kampf-Seite Gruppe 5 Rest (Regen in der Ferne, Starkregen, Spritzer-Fotos) erst mit dem Wetter am Schluss → [Seite](https://claude.ai/artifact/7BFFmG3sMHoD9njgYtWoih)
- Lage der neuen Werkzeuge in der Hand (Kupfer-/Eisen-/Stahl-Hacken und -Hämmer, Stahlwerkzeuge, Drehungen nur geschätzt in `Tools/ash_tables/ash_meshes.csv`) im Animations-/Werkzeug-Kapitel einstellen (S7even 12.10.). → [Sitzungsbericht](analysis/2026-10-17-asset-wechsel-sitzungsbericht.md) „Offen“ (Chat „Asset-Wechsel“)
- Pfeilarten und vier Bögen in den neuen Spieler-Bogen (BP_AshPfeil, AC_AshBogen) übernehmen, danach `check_weapons pfeilarten` + `schaerfen` – zugesagt vom Chat „Waffen“ (17.10.). → [Sitzungsbericht](analysis/2026-10-17-asset-wechsel-sitzungsbericht.md)
- Werkzeuge: linke Hand am Stiel fein einstellen erst nach dem Slice; Koop-Test der Werkzeug-Sperre, Häute-Marken und des tiefen Treffers in zwei Fenstern → [Abschluss Werkzeuge, Nachtrag](analysis/2026-10-16-werkzeuge-teil1-abschluss.md)

- Kirschholz (Endgame) erst nach dem Slice.
- Nach dem Slice: Halterungen auf drei Platz-Sockel am Körper + einen Sockel am Waffen-Modell umstellen (S7even 13.10.), und die Belegung nach dem Ausloggen erhalten → [Abschluss](analysis/2026-10-13-chat-animationen-lehren.md)
- Ideen aus Crimson Desert, nichts entschieden: Schärfe + Wetzstein, Lernen durch Zusehen, Feuer auf Materialien, Verbrechen mit Zeugen; perfektes Blocken/Ausweichen je Schwierigkeit, nicht blockbare Angriffe, Kombo-Zeitleiste → [Fremde Spiele](reference/fremde-spiele-analyse.md) §3.2–3.3
- Pflanzen als Foliage malen (Foliage-Typen `FT_AshCollectable_*` sind angelegt) erst beim Tal-Neubau; Farn bleibt Deko.
- Lager aufräumen: an den alten Orten `/Game/Mushrooms`, `/Game/PN_giantReed`, `/Game/PN_MeadowFlowers` liegen noch Umleitungen (nur mit Ja von S7even löschen).
- Animations-Sichtung im Lager: 5 Karten `/Game/Sichtung/L_Sichtung_1..5` (Nummern-Index `AshLager/Saved/sichtung_karte.json`); S7even nennt Pakete/Nummern, die weg sollen, Dateien bleiben im Lager. → [Entfernt-Liste](reference/animations-sichtung-entfernt.md), Anleitung §39
- Gegner-KI verbessern (11 Ideen, nichts entschieden) → [Ideen](analysis/2026-10-11-ki-verbesserung-ideen.md)
- Eigene Figuren ohne ESRPG, alle Menschen als MetaHumans in Qualitätsstufen (entschieden 08.10.), Versuch zuerst an einem Banditen.
- Liegen-Animation für „am Boden“ (MetaHuman hat keine LogoutAnim).
- Politur: Lebensbalken und Lock-on-Markierung der Gegner im Ash-Stil.
- Erfahrungsverlust beim Tod (ESRPG setzt auf den Anfang der Stufe zurück): bleibt erstmal so, bei der Politur erinnern.
- ESRPG-Fenster blitzen kurz auf (Werkbank) → [Widgets ablösen](analysis/2026-10-09-esrpg-widgets-abloesen.md)
- Liste aller noch sichtbaren ESRPG-Low-Poly-Modelle.
- Wasser: eigener BP je Wasserart (Teich, See, Meer …), Angeln.
- Beobachtung 10.10.: Test-Kiste zeigte einmal rohes ESRPG-Inventar, nicht nachstellbar. Falls es wieder passiert: die Schritte davor erfragen.
- Englische Übersetzung.
- Unklar, ob noch offen (Chats „Tests“, „P6“ vom 06.–08.10.): Crafting-Test Gruppe 3 (Stroh, Knochen, Leinen, Kisten, Ställe …) und Gruppe 4 (Wasserbehälter), Handtests Bogenschütze g8/ng8b und Regen-Ringe ws7.
- Davon geklärt (Chat „Level-Ressourcen und Gestaltung“, 17.10.): Der Crafting-Handtest ist ganz abgenommen (10.10., Tag week-09), auch Stroh, Knochen, Leinen und Wasserbehälter; die automatischen Wasserprüfungen sind seit 10.10. alle grün. → [Stand 10.10.](analysis/2026-10-10-stand.md) §1–2
- Crafting-Wünsche aus S7evens Handtest (07.10.): Leinen an der Werkbank soll nur 2 statt 3 Fasern kosten; die Berufs-Erfahrung vor dem Slice noch einmal nachjustieren. → Handtest-Seite Crafting https://claude.ai/artifact/WTedJzwmShXJpgD1Ca9Qui (Notizen bei „Leinen von Hand“ und „Beruf steigt“)
- Crafting Stufe 1: 20 kleine zurückgestellte Punkte (z. B. englische Lern-Meldungen, Leck-Uhr des Trinkschlauchs beginnt jede Sitzung neu, Gießkanne verbraucht auch leere Glasflaschen) → [Abschluss Crafting](analysis/2026-10-06-crafting-stufe1-abschluss.md) „Zurückgestellte kleine Punkte“
- Esche als Baum (Kauf oder Ersatz), Iceland auf die Holz-Sichtungskarte, Black-Cherry-Scheite, sobald ein Bauteil sie braucht.
- Zwei Lager-Texturen zusammenlegen; Logik-Vergleich der Sammel-Sicherung 15.10. nicht fertig.

## Fertig (kurz, neueste oben)

- 21.10. abends: **Bogen-Handtest abgenommen** (S7even: Essential-Bow-Seite 6frJJQJVKNsQGaUDAmjAvS und alter Bogen-Handtest mit 42 Punkten „fertig“, keine neuen Befunde genannt). Kapitel 1 damit abgeschlossen, Kapitel 2 Schwert darf bauen.
- 21.10. **Bogen mit Essential Bow vorerst fertig** (S7even: „wir sind vorerst mit dem Bogen fertig“): Zielen Stil A, Hüftschuss-Kombo, Nahkampf-Kette auf F, Erstladen/Laden, Griff-Sockel von S7even selbst gelegt (dac362f53), Zugweg und Pfeilseite nachgezogen; Schweif sichtbar (P_Trail ist ein AnimTrail-Emitter → BeginTrails über Sockel Trail_01/02 quer zur Pfeilachse, 2c9050a86/d514be5fb), Pfeiltempo 7000 (§47 BogenTempo); Pfeil fliegt natürlich (Schwerkraft 1,0, bei weiten Zielen höher zielen); Ausgleich der Schwerkraft gebaut, aber aus (PfeilFlachBis 0, §47). Verlauf: [Abschluss](analysis/2026-10-19-bogen-essential-abschluss.md), Befunde [tests/2026-10-20-bogen-essential-handtest-befunde.md](tests/2026-10-20-bogen-essential-handtest-befunde.md), Seite https://claude.ai/artifact/6frJJQJVKNsQGaUDAmjAvS. Reste → Einzelpunkt 17.
- 20.10. Eigene Werkbank aus Blender (S7even: Konzeptblätter A–M, Wahl K „Rückwand mit Pflöcken, Ablage, Schubfächer“, realistisch, kein loses Werkzeug): `Tools/blender/make_workbench.py` baut und exportiert `SM_AshWorkbench_001.fbx` (3866 Flächen, Slots Holz/Stamm), `Tools/import_workbench.py` holt es nach `/Game/Ash/Items/Workbench` mit MI_Ash_Holz_Dunkel und Box-Kollision; Bauplan-Eintrag Building_Workbench (Maßstab 1, Kollision ab 10 cm um das ganze Modell, Stützen ±78/±26), BP_AshWorkbench per `setup_building_meshes.py` + `setup_item_bps.py Building_Workbench --force` umgestellt, Werte ohne Play geprüft; ersetzt die Garden Potting Bench × 1,8
- 19.10. Werkbereich im Testgelände: Schmelzofen + Esse, Amboss + Löschtrog + Blasebalg, Schleifstein und Kiste mit allen 53 Zutaten (je voller Stapel) neben Werkbank, Mörser und Lagerfeuer im Raum Herstellen; Prüfung `check_werkbereich.py` grün (Kiste voll, Listen Workbench/Campfire/Furnace2/Mortar/Anvil3, je Station ein Rezept hergestellt). Befund: Fleisch im Lagerfeuer verbrennt nach dem Garen weiter, wenn man es liegen lässt (ESRPG). Weitere ESRPG-Stationen (Mühlstein, Kessel, Presse, Forschungstisch, Wasserspeicher) nicht aufgestellt – ihre Rezepte brauchen ESRPG-Zutaten außerhalb des Slice. → Anleitung §49
- 17.10. Rezept-Werkzeug `Tools/build_recipe_info.py` repariert (Commit d61fb4ab0): die 30 Bauteil-Rezepte stehen in `Tools/ash_tables/ash_recipe_extra.csv`, ihre Werte über die Regel `BUILD`; das Werkzeug darf wieder laufen und erzeugt die committete `ash_recipe_info.csv`. Neu: `python Tools/build_recipe_info.py --pruefen` zeigt Unterschiede, ohne zu schreiben. Neue Rezepte nur in die Extra-Datei, nie direkt in die erzeugte Datei. `check_recipe_info`: 67 statt 98 alte Fehler (veraltete Tabellen-Exporte).
- 19.10. Bogen-Sichtung im Lager: alle Bögen, Pfeile und Halter aus Lager, Ash/Vendor und Platten gesucht, Karte 10 mit 58 Modellen gebaut, GanzSe Free Weapons und UMSP-Köcher/Holzbogen ins Lager geholt, Liste mit Dreiecken/Texturen/Herkunft → [Sichtung](analysis/2026-10-19-sichtung-boegen-pfeile-halter.md)
- 18.10. Bogen-Bewegung aus Archer Animset Pro (Aufgaben 1–5, Commits 617c8da0f, 6c2ea58db, f3c08feee, 8f760dc08, Korrektur nach Abschluss-Prüfung 04af8ff51; Morgen-Korrektur 2b18c82fd: Unterarm, Tempo wie ohne Bogen, Linksklick ohne Zielhaltung; Übergänge flüssig ef5f0a319 (frischer Prüfer, Reste im Bericht); Bogen-Schlag im Laufen nur Oberkörper (Beine laufen weiter); Bogen-Nahkampf ohne Zielhaltung zwischen den Schlägen (dritter Schlag getauscht); 21 Prüfungen grün; seitwärts-Rutschen über Mischraum ohne Raster behoben) → [Nachtbericht](analysis/2026-10-18-bogen-archer-nachtbericht.md)
- 18.10. Emote-Menü von Q auf F1 (`DefaultInput.ini`), Q frei für die Mana-Sicht (S7even: „erstmal auf F1“); wirkt nach Editor-Neustart → Anleitung §47
- 18.10. Third Person Archery abgeguckt (Pfeilregen, Heat Vision per Custom Depth, Zielhilfe, Spann-Timeline, Köcher, Cable-Sehne), aus den Dateien ohne Editor; Mana-Sicht-Idee notiert → [Referenz](reference/archery-abgucken.md)
- 14./15.10. Fab-Oktober-Sale gesichtet (14.400 Angebote per Schnittstelle, 65 Kandidaten gewichtet, Seite mit Urteilen; `Tools/rohstoffe/fab_sale_seite.py`); Animal Pack Ultra wieder im Lager (`Content/Vendor/Animal_pack_ultra`, Lizenz offen) → [Lizenzen](reference/lager-lizenzen.md)
- 13.10. Referenz: Waffen am Körper ohne Durchdringen (vier Wege, Crimson-Desert-Beobachtung, Empfehlung) → [Referenz](reference/waffen-am-koerper-ohne-durchdringen.md); fünf Animations-Vormerkungen in der Gesamt-Roadmap Schritt F
- 07.10. Handtests mit S7even: alle neun Bauobjekte setzbar (Testkarte brauchte Landschafts-Überlappung, `fix_valley_landscape_build.py --map`), Werkbank sichtbar, Messer-Haltung, ESRPG-Bauplan in Kiste 8, Seitrolle läuft ganz durch (Ausblend-Auslöser statt längerer Ausblendzeit; Messung `check_dodge_release.py`), Editor-Drosselung im Hintergrund aus → [Nachtbericht](analysis/2026-10-07-nacht-bericht.md), [Checkliste](tests/week-08-checkliste.md)
- 13.–14.10. Bogen-Grundsatz aus dem Mocap-Paket (Mischräume, Zielen mit rechter Taste, Schuss, Ziehen/Wegstecken), Root Lock, Finger, Pfeil an den Händen, Linksklick zoomt nicht; Werkzeuge mit Stiel nach oben, Waffen-Tische; Free100Animations ins Lager; Lehren und Fehler → [Bilanz 13.–14.10.](analysis/2026-10-13-sitzung-animationen-bilanz.md)

- 13.10. Halterungen umgebaut auf einen Sockel je Waffe und Seite (Vorschau = Spiel), geduckt sprinten (326 cm/s, Ausdauer), Hinrichtungs-Korrekturen, Schlussprüfungen Handtest 2/3, Anleitung §41/§42 → [Abschluss](analysis/2026-10-13-chat-animationen-lehren.md), [Nachtbericht](analysis/2026-10-13-nachtbericht-animationen.md)
- 12./13.10. Werkzeug REA + Ghidra 12.1.4 + Java 21 für exe/dll eingerichtet und getestet; fremde Spiele als Ideenquelle ausgewertet (Crimson Desert: Systeme + Kampf aus Klassennamen; Where Winds Meet: verschlüsselt, nichts; ARK: offizielles DevKit), Regel „nur beobachten, nie entschlüsseln“ (Commit f641c5228) → [Fremde Spiele](reference/fremde-spiele-analyse.md)

- 11.10. Animationen: Bestandsaufnahme, 5 Sichtungskarten im Lager, 11 neue Pakete einsortiert, GASP-Probe (Handtest 2), 12 Fab-Kaufkandidaten geprüft → [Kapitel-Stand 11.10.](analysis/2026-10-11-animations-kapitel-stand.md), [Fab-Prüfung](reference/fab-animationspakete-2026-10-11.md)
- 06.10. Crafting-Liste: alle Stationen mit Start-Rezepten und lernbaren Rezepten aus dem Tabellen-Export, Erzeuger `Tools/build_crafting_list.py` (Commits 7f975f4be, 1f987979b, 19172319b); Neubau nach dem nächsten Export steht unter „Nächste Schritte“ 13 → [Liste](reference/crafting-stationen-rezepte.md)
- 16./17.10. Ressourcen-Sichtung Runden 2–3: Holz-Karte 181, Stein-Karte 266 Modelle (neue Packs hinten, alte Nummern gleich), Liste mit Nanite-Netz, Kollision, Texturgröße, Foliage-Urteil; graue Materialien im Lager behoben (Umleitungen); Baumarten Eiche/Fichte/Buche + Modell-Zuordnung bestätigt → [Nummern](reference/ressourcen-sichtung-karten.md), [Kapitel Ressourcen](analysis/2026-10-16-kapitel-ressourcen.md) §6
- 17.10. Bogen-Kapitel tagsüber: Mocap-Bewegung, Biegen, Köcher am Rücken, Patrouille-Haltung, Kombo, Ellbogen, Pflanzenschnur-Rezepte (Handtest offen) → [Abschluss](analysis/2026-10-17-bogen-chat-abschluss.md)
- 17.10. Pflanzen-Rohstoffe: 23 Sammelpflanzen, Tabellen eingespielt, 4 Pakete aus dem Lager (Handtest offen) → [Abschluss Ressourcen](analysis/2026-10-17-ressourcen-chat-abschluss.md)
- 17.10. Bäume fällen inklusive „Äste weg“ → [Entwurf](superpowers/specs/2026-10-16-baeume-faellen-design.md)
- 16.–17.10. Holzgruppen, Wald-Leistung (Wind-Schatten nur nah, Projekt-Einstellung), Holzteile und Testfläche „Wald“ → [Waldtest](analysis/2026-10-16-waldtest.md)
- 11.–17.10. Kupfer-Stufe, Werkzeug-/Pfeil-Leiter (Stiele, Stahl, Stationsstufen Löschtrog/Blasebalg/Esse, Schleifstein, Pfeilarten), Jagd-/Lang-/legendärer Bogen, Fackel, Siegelkette, Paragon-Ruinenteile; Prüfungen PASSED, gepusht bis 1fcea79ac (Handtest offen) → [Sitzungsbericht](analysis/2026-10-17-asset-wechsel-sitzungsbericht.md)
- 16.10. Werkzeuge Teil 1 inklusive Nachtrag (Griffe selbst eingestellt, gleich lange Stiele, linke Hand, Bewegungssperre, Häute-Marken, englische Namen, Handtest nachgebessert, tiefer Treffer), gepusht bis 92ddc68ca → [Abschluss](analysis/2026-10-16-werkzeuge-teil1-abschluss.md)
- 15.10. Grundgerüst Bewegung + Faustkampf → [Abschluss](analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md)
- 15.10. Schwimmen und Tauchen mit Easy-Swim-Animationen (Auftrieb 1,5, Reibung 12), Sammel-Sicherung mit Rücksprung-Marken `sicherung-2026-10-15-vor-sammel` / `sicherung-2026-10-15`, Bilanz des Chats (14 Fehler, Lehren, Offenes) → [Bilanz](analysis/2026-10-15-chat-bewegung-faust-bilanz.md), [Rückweg](anleitungen/rueckweg-sicherung-2026-10-15.md)
- 15.10. Kampf-Wumms Aufgaben 1–3 (Rückstoß, Taumeln, Blut/Funken), abgenommen
- 13.10. Halterungen (Waffen am Körper)
- 11.10. Pakete 7c (Waffen/Pfeil), 7d (Wolf), 7e (Tod/Grab) zusammengeführt
- 10.10. Gegenstands-BPs zusammengeführt
- 08.10. Interface Paket 13 → [Nachtbericht](analysis/2026-10-08-interface-nachtbericht.md)
- 07.10. Bauteile als Gegenstände, Asset-Leiter Stufe 1
- 06.10. Crafting Stufe 1, Wasser-System
- Pakete 1–5 und Wochen 6/8/9 mit Tags

## Ersetzte alte Stand-Dateien

Diese Dateien sind nur noch Verlauf. Neue Einträge kommen nicht mehr dorthin, sondern hierher:
`analysis/2026-10-01-offene-punkte.md`, `analysis/2026-10-06-offene-punkte-gesamt.md`, `analysis/2026-10-06-uebergabe-offen.md`, `analysis/2026-10-08-gesamtueberblick-roadmap.md`, `analysis/2026-10-10-stand.md`, `analysis/2026-10-11-animations-kapitel-stand.md`.
Viele Einzelpunkte vom 01.–06.10. sind inzwischen vermutlich erledigt. Abgeglichen ist das nicht Punkt für Punkt. Wer einen alten Punkt findet, der noch gilt, trägt ihn hier ein.
