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
| 1 | Bogen abschließen (Handtest, Runde 4: Feuer-/Giftpfeile) | baut, Handtest offen |
| 2 | Schwert-Kampf auf Faust-Niveau (erster Lauf des Skills neue-waffe-werkzeug) | bereitet vor (Fragerunde ohne Editor) |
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

- **Kampf-Grundlage: Gerüst kaufen oder eigener Bau?** (S7even 19.10., Chat „Vorlage“): S7even gefallen die Bogen-Animationen nicht (Gliedmaßen verdreht, läuft nicht rund); 11 Fab-Gerüste/Pakete gesichtet, Kandidaten mit Koop-Replikation nur Hyper Combat Framework v4 (5.0–5.8, 59–186 €) und ACF V4 (C++/GAS, 371–530 €); DCS und AARPG fallen wegen Einzelspieler raus → [Sichtung](analysis/2026-10-19-kampfgeruest-sichtung.md). Umrechner-Probe (3 Archer-Clips, 4 Fassungen, `Tools/umrechner_probe.py`): unser Umrechner und Epics automatischer Weg liefern dieselben Posen, der Unterarm-Drall steckt in der Quelle – **der Umrechner ist nicht die Ursache** → [Probe](analysis/2026-10-19-umrechner-probe-arme.md). S7even: am schlimmsten Zielen/Spannen (linke Hand zu hoch, Pfeil aus dem Nichts und dreht sich, Sehne nicht an der Hand, Arm ungespannt durchgestreckt) → Prüfteile `check_bogen.py eingriffe_*`: **Ursache ist das Archer-Paket ohne Bereit-Haltung** (schon „zielen“ ist die Ankerhaltung, der Sehnen-Griff streckt den Arm auf 180°); Zielen/Spannen braucht eine Vorlage mit Bereit/Ziehen/Halten/Lösen (Sparrow, Mocap oder Essential Bow and Arrow, Kauf) → [Probe, Nachtrag](analysis/2026-10-19-umrechner-probe-arme.md). **S7even hat Essential Bow and Arrow gewählt und gekauft; 19.10. mittags als ganzes Paket nach `Ash/Content/Vendor/EssentialBowAndArrow` umgezogen (2121 Dateien, Prüfung sauber) → [vendor-migrationen](reference/vendor-migrationen.md). Beispiel-Charakter abgeguckt → [essential-bow-abgucken](reference/essential-bow-abgucken.md); Plan in 6 Aufgaben (Umrechnung Stil A, Sehne/Pfeil, Anim-Zeilen, AC_AshBogen mit neuem Zustand Nachladen, Neigung/Kamera, Handtest) → [Plan](superpowers/plans/2026-10-19-bogen-essential-zielen.md). S7even 19.10.: gezielt Stil A, Schnellschuss auf Linksklick Stil C (wie die Demo), Bogen-Schlag auf die Nahkampf-Taste. **Aufgabe 1 fertig:** 109 Clips (A stehend/geduckt, C stehend, Zielversatz-Posen, Leerlauf) mit `RTG_AshManny_To_MH` nach `Bewegung/MH/EssentialBow` umgerechnet, Ellbogen auf 3° an der Quelle, Drall max 9° (keine Umverteilung nötig), Vergleichsbilder `Ash/Saved/UmrechnerProbe/EB_Vergleich.png`. **Aufgabe 2 fertig:** Griff-Sockel `AshGrip_Bow_*` um 37–40° auf die Essential-Spannhaltung A gedreht (`check_bogen.py zuglinie_essential`, Finger auf der Zuglinie 0,0 cm; geduckt 2,8 cm, Hüftschuss C 12 cm wegen gekipptem Bogen), Zugweg je Bogen neu (`StringFull` Hunter 69,6 / Wood 72,8 / Long 69,6 / Legend 71,3 cm). Hinweis: in der Zielhaltung A ist die Zughand schon 52 cm hinter der Ruhelage, die Sehne folgt dem Finger (Biegung 0,73) – wie im Paket. Pfeil-Lage erst nach Aufgabe 3 prüfbar. **Aufgabe 3 fertig** (`bogen_setup.py essential_zeilen`): Zielversätze `AO_AshEssential_Aim/Draw_St/Cr` (je 9 Posen, Gier ±85–90°, Neigung ±75–85°, gemessen), 17 Zeilen `Ash_Bogen_Ess_*` (ZielAn/Ziel/Spannen/Halten/Schuss/Nachladen/ZielAus St+Cr, Schnell_Spannen/Halten/Schuss Stil C) in DT_AshAnimations_Player, Töne Sehne/Schuss; Archer-Zeilen bleiben. ABP-Knoten und Ablauf kommen in Aufgabe 4. **Aufgabe 4 gebaut** (`add_bogen.mjs essential essential_abp`, `bogen_setup.py essential_werte`): Zielen = Aim_Begin → Ziel-Schleife mit sichtbarem Pfeil, Spannen 0,5-s-Clip auf 1 s gedehnt → Halte-Schleife, Lösen = Release, **neuer Zustand 6 Nachladen** (ab 0,6 s Reload_Back, Pfeil nach 0,5 s wieder da, nach 1 s zurück ins Zielen oder gesenkt), **Zustand 7 Schnellschuss** (Linksklick ohne Zielen, Stil C, halbe Spannzeit); Bogen-Schlag nicht mehr auf Linksklick; Sehnen-Griff `SehneHand` 0 und Ellbogen-Beugung 0; Zielversatz im ABP nach `AshBogenGespannt` zwischen Zielen- und Ziehen-Satz; Sehne folgt dem Finger auch beim Zielen/Schnellschuss. Prüfungen grün: kern, ess_ablauf (neu), eingriffe_bild (zielend 74°/70 cm, gespannt 60°/90 cm wie die Quelle), sehne 0,0 cm, pfeil_lage 9°. **Aufgabe 7 (S7even 19.10.: „F-Taste, Fackel auf T, Nahkampf wie im Paket mit Kombos“) gebaut, wartet auf Editor-Neustart:** Fackel `AshLight` auf T, neue Aktion `AshNahkampf` = F (DefaultInput.ini); Bogen-Kombo B1–B5 jetzt Essential `Attack_01..05` (Rate 1,3, Treffer-Marken 0,3–0,6 s, Wurzelweg 40 cm, Kombo-Fenster 0,77–1,46 s; `kampf_setup.py marken/werte/einstieg`, `mh()` kennt `UE5_`-Clips); AC_AshBogen `BgSchlag` (Server) ← Ereignis `BgServerSchlag` ← `BgSchlagTaste`; Figur `AshNahkampfTaste`. **Nach dem Neustart fertig:** Tasten-Knoten F in der Figur, `BgServerSchlag` Run on Server + Reliable; beim Zielen kein Schlag (wie bisher). Prüfungen grün: `schlag` (B1→B2→B3, Puppe 90→55, 91 cm zurück), `schlag_kombo_ziel` (Attack_01 holt mit der Zughand am Kopf aus – Paket-Stil, Handtest entscheidet), `schlag_lauf` (Oberkörper-Fassung, Tempo bleibt), `ess_ablauf`, `kern`. Lehre: nach einem Editor-Neustart startet der MCP-Server nicht von selbst → `ModelContextProtocol.StartServer` per Python-Konsole; `ash_rpc.mjs` braucht den Ereignis-Knoten im sichtbaren Graphbereich (hier nach y 900 verschoben). **Handtest S7even 19.10. nachmittags, drei Befunde gebaut:** (1) Linksklick ohne Zielen = **Schuss-Kombo wie im Paket** (AC_AshKampf Rollen 16–18 = Attack_10/13/14, Pfeil zur Paket-Marke 0,34/0,16/0,15 s Animationszeit, `BgSchussKombo`, Kern `BgPfeilAbschuss`; Zustand 7 Schnellschuss ungenutzt); (2) **Nahkampf-Kette wie im Paket**: B1–B5 = Attack_01/02/05/07/09_RM2 (09 = Rückwärtssalto, 1,9 m hoch, 1,3 m zurück), Taste F; (3) **Bogen-Lage** aus der Paket-Geometrie: Griff-Sockel am Griffpunkt des Pakets (12 cm verschoben, Wurfarm-Rolle 20° gedreht), danach 10,6° auf die Zuglinie, Zugweg neu (Hunter 78,5 / Wood 87,2 / Long 79,6 / Legend 79,0), **Melee-Versatz** `SchlagVersatz` (Griff rutscht bei den Schlägen 26 cm den Bogen hinab, wie im Paket). Prüfungen grün: schlag, sehne, kern, eingriffe_bild, ess_ablauf (Schuss-Kombo). **Aufgabe 5 gebaut:** Prüfteil `neigung` (Bogen- gegen Kamera-Neigung −20/0/+20°) zeigte 0° Mitführung – der Zielversatz lag im Graphen vor dem Kanal UpperBody, den die Montagen überschreiben; jetzt Zielversatz am Graph-Ende (`add_bogen.mjs ao_ende`: ApplyMeshSpaceAdditive vor der Ausgabe, Alpha `AshZielAlpha` beim Zielen/Spannen, alte Stelle auf Alpha 0) → Abweichung 0–3°. Schulterkamera beim Zielen unverändert (ESRPG Player_Bow: Versatz 0/40/0, Arm 75 cm); Bilder `Bild_Neigung_*`. Handtest S7even: „schießt Pfeile, aber Rückmeldung fehlt wie im Paket“ → Schuss-Kombo mit Sehne an der Zughand (ABP_AshBogenBiegen liest `SchussRolle`), Schuss-Tönen an der Paket-Marke (Attack_10/13/14), Mündungs-Effekt `P_ShootingPulse` des Pakets am Pfeilstart und starkem Kamera-Ruck; `ess_ablauf` grün. **Schuss-Kombo gegen das Paket abgeglichen (19.10. abends, Sitzung „Schuss-Kombo-Feedback“; Paket gelesen: BP_ThirdPersonCharacter, AnimBP_EssentialBow_UE4 mit Zustandsautomat Range Combo, BP_Projectile):** Tempo Paket 1,0 / Ash war 1,3 → 1,0 (`kampf_setup.py SCHLAG_RATE_SCHUSS`); nächster Schuss im Paket ab 20 % des Clips (isAttack und Time-Remaining-ratio < 0,8 = 0,5 s), Ash war ab 40 % (0,77 s) → ab 20 % (`WEITER_AB_SCHUSS`, Fenster 0,5–1,9 s); Wurzelweg Paket 0/0/41 cm, Ash war 0/0/20 → 0/0/41 (`SCHRITT_CM S`); Drehung: im Paket feuert jeder Kombo-Zustand beim Eintritt ResetAttack → SnapRotation (0,4 s hart zur Kamera), Ash drehte im Stand gar nicht → `AshBogenDrehen` folgt der Kamera bei AC_AshKampf.Schlag 16..18 (540°/s); Pfeil-Schweif: Paket P_Trail fest am Projektil, Ash keiner → P_Trail am Kombo-Pfeil (`BgSchussKombo`, SpawnEmitterAttached, nur Server-Sicht wie der Mündungs-Effekt; Variable `LetzterPfeil`); Pfeil-Marken jetzt 0,34/0,16/0,15 s (Tempo 1,0). Gleich gelassen, weil schon wie im Paket: Überblendung 0,2 s, Mündungs-Effekt P_ShootingPulse 0,5, Pfeil weg beim Schuss/wieder da beim nächsten Rollenstart (Paket: nach 0,7 s), Oberkörper im Lauf. Nicht angefasst: Pfeil-Tempo (Paket 5000, Ash 8880), Kamera (Paket ohne Zielen Versatz 10/80/25, Arm 300, FOV 90; Ash ESRPG Player_Bow 0/40/0, Arm 75 – Handtest-Entscheidung offen), kein Hit-Stop im Paket. Prüfungen grün: ess_ablauf (Prüfzeiten an die Marken angepasst), schlag, kern. Lehre: DSL-Name `Class|Actor|GetRootComponent` (nicht Actor|… oder Transformation|…), `Actor|GetComponentbyClass`; ein fehlgeschlagener write_graph_dsl leert die Funktion → Schritt neu laufen lassen. **Handtest S7even: Linksklick dreimal ohne Zielen – die Figur dreht sich bei jedem Schuss zur Kamera, der zweite Schuss geht schon 0,5 s nach dem ersten los, der dritte macht einen 41-cm-Ausfallschritt, jeder Pfeil zieht einen weißen Schweif; fühlt es sich noch zu langsam oder zu hektisch an, nur `WEITER_AB_SCHUSS` bzw. `SCHLAG_RATE_SCHUSS` ändern.** **Offen: Handtest (Kamera-Versatz nach Bild entscheiden; Schweif auch für den gezielten Schuss?), Aufgabe 6 (Aufräumen: Archer-Zeilen, Zustand 7, Handtest-Liste).**

- **Einstellungen: Render-Auflösung, Sprache Deutsch/Englisch, Texte vereinheitlichen** (S7even 19.10., Chat „Archery“): Render-Auflösung fertig (f480d959c, Reiter Grafik); Sprache Deutsch/English umschaltbar (fe1281825, wirkt im Spiel, im Editor-Play nur gespeichert; Übersetzungen Tools/sprache, Anleitung §48); Handtest im gepackten/Standalone-Spiel offen; Übersetzungsdateien committet (4ddff021e) → [Plan](superpowers/plans/2026-10-19-einstellungen-render-sprache.md)
- **Bogen-Kapitel** (eigener Bogen, Weg C): Runden 1–3, Biegen, Köcher am Rücken, Kombo, gebeugter Arm, Bögen aus Pflanzenschnur gebaut (17.10.); 18.10. nachts die ganze Bogen-Bewegung auf Archer Animset Pro umgestellt (alle Richtungen, Dreh-Schritte, Anlauf/Stopp, Zielen-Ablauf, Ausweichen, Treffer, Tod, Fallen, Ziehen) → [Nachtbericht](analysis/2026-10-18-bogen-archer-nachtbericht.md); 18.10. tags/abends: je Bogen eigener Hand- und Rücken-Sockel, englisch (`AshGrip_Bow_<Hunter|Wood|Long|Legend>`, `AshHalter_Ruecken_Bow_<…>`), Sehne folgt dem Finger-Sockel `AshString_R` auch im Animationsfenster, Sehnen von Grund- und Langbogen gerichtet, Wechsel-Marken in Ziehen/Wegstecken → Einstellrunde [tests/2026-10-18-bogen-einstellrunde.md](tests/2026-10-18-bogen-einstellrunde.md): **Blöcke A–C fertig (Hand, Rücken, Ziehen/Wegstecken; alle vier Bögen auf der Zuglinie, Zugweg je Bogen `StringFull`), Block D: Unterarm-Drall in 256 Animationen ins Handgelenk verlegt (19.10. nachts)**; Nacht 19.10.: Wegstecken-Haltung, Pfeil auf dem Bogen, legendärer Bogen dicker, Aufheben ohne Gleiten, Schießstand im Raum Schlafen von L_AshTests (Betten jetzt in Später 3) → [Nachtbericht](analysis/2026-10-19-bogen-nachtbericht.md); 19.10. vormittags: Maus beim vollen Spannen wieder frei, Hand beim Zielen an der Sehne (Stellknopf SehneHand), beim Ziehen auf der Zuglinie (Pfeil gerade), Bogen trotz Ellbogen-Beugung gerade; Prüfung `ellbogen` rot seit Archer (150° gespannt); **S7even 19.10. mittags: „richtige Richtung, aber weit weg von gut“ – Zielen/Ziehen wird mit einer anderen Vorlage neu gemacht (S7even wählt sie); Archer hat keine Zielhaltung ohne gezogene Sehne (Hände beim Zielen 67 cm, gespannt 75), der Sehnen-Griff (`SehneHand`, `ellbogen_gegen`) ist nur eine Zwischenlösung und bis dahin an**; offen: Finger verdreht (Screenshot fehlt), Sehne im Spiel auch beim Laufen? Handtest offen, dann Runde 4/5. → [Entwurf](superpowers/specs/2026-10-17-bogen-kapitel-design.md), [Abschluss 17.10.](analysis/2026-10-17-bogen-chat-abschluss.md)

## Wartet auf S7even

**Handtests**
- Kampf-Grundlage (Chat „Vorlage“ 19.10.): Hyper-Demo und ACF-Demo (Discord) anspielen; die schlimmsten Animations-Stellen im Spiel benennen (Clip, Moment); DCS-Autor nach Koop fragen, falls DCS im Rennen bleiben soll → [Sichtung](analysis/2026-10-19-kampfgeruest-sichtung.md)
- Fab-Sale bis 17.10. 23 Uhr: deine Ja/Vielleicht-Liste (20 Angebote) entscheiden und selbst kaufen; Empfehlung zuerst Kubold Sword Animset, Waffenpaket mit Scheiden, Kampf-/Schwert-Töne, Treffer-Effekte, zwei MetaHuman-Kleidungssets → [Seite](https://claude.ai/artifact/9x6QofJKnaSVteeXrh76zG), Daten `Tools/rohstoffe/fab_sale_*.json`
- **Bogen-Sichtung (19.10., Chat „Bögen im Lager“):** Lager-Karte `/Game/Sichtung/L_Sichtung_10_Bogen` mit 58 Modellen in drei Reihen (Bögen 1–23, Pfeile 24–38, Halter 39–58, blaue Schilder mit Name und Paket) – Nummern nennen (gut / weg / Frage); Fragen dort: LongBow Pack von F: (❌ Lizenz) trotzdem auf die Karte? Autor von Sketchfab `bow_arrow` klären. Befund: nur der Quixel-Scan-Bogen (1) hat Slice-Qualität, einen Rücken-Bogenhalter als Modell gibt es in keinem Paket. → [Sichtung](analysis/2026-10-19-sichtung-boegen-pfeile-halter.md)
- Bogen-Kapitel → Handtest-Seite https://claude.ai/artifact/XgnqXygUepXPDFEwSWqcuu (42 Punkte, neu Gruppe „Archer-Bewegung“ 4.1–4.15; Liste [tests/bogen-kapitel-handtest.md](tests/bogen-kapitel-handtest.md)); Fragen dort: Ausweich-Weite (4.10), Anlauf/Stopp zu träge oder zu lang (4.5/4.6), Rutschen zwischen zwei Richtungen (4.2); danach Tags bogen-r1..r3.
- Handtest k4 (Block-Bruch) aus dem Faustkampf.
- Bäume fällen → [tests/baeume-faellen-handtest.md](tests/baeume-faellen-handtest.md)
- Kupfer-Stufe und Werkzeug-/Pfeil-Leiter: Seite https://claude.ai/artifact/2oHCJoqfi3xZfYTH69YrvK (16 Schritte), vorher Konsole `ke * AshTestBeruf Schmieden 3` + `Holz 3`, Schmelzofen neu bauen; Testkisten stehen (geprüft 17.10.) → [Liste](tests/2026-10-17-schmiede-handtest.md), [Sitzungsbericht](analysis/2026-10-17-asset-wechsel-sitzungsbericht.md) (Chat „Asset-Wechsel“)
- Halterungen: Koop-Test und Menüzeile.
- Handtest 4 Animationen (Halterungen, geduckt sprinten, Kampf, Sitzen, Fragen zu Teilprojekt B; 45 Punkte, noch nicht begonnen) → Seite https://claude.ai/artifact/PheLriAxEX5wEoUhm6dGdR, [Abschluss](analysis/2026-10-13-chat-animationen-lehren.md) (Chat „Animationen“ 12.–13.10.)
- Halter-Sockel der Waffen am Körper selbst ausrichten (Sockel `AshHalter_L_/R_/Ruecken_<Name>`, Vorschau = Spiel) → Anleitung §41.1 (Chat „Animationen“ 12.–13.10.)
- Abnahme Block 8 (Koop in zwei Fenstern, Host beendet Welt, Esc im Standalone, Hammer per Klick) → Abnahme-Seite JymP8Q1RJRocW6vEQ9q8et.
- `L_AshTests` speichern (Wasserfläche, Schwimm-Volumen, Reibung 12).

**Entscheidungen aus den Chats (Abgleich 17.10.)**
- **Eilig:** Fab-Sale-Auswahl (Seite 9x6QofJKnaSVteeXrh76zG, 20 Ja/Vielleicht, ca. 216 €) – Sale endet **17.10. um 23 Uhr**. Kaufen macht S7even. (Chat „Offen“)
- Gegenstands-Vorschläge ESRPG-Item → Ash-Item: Seite 5Nn3ttP3ycgLiMYkZgKKU1 (16 Gegenstände, 61 Vorschläge) mit Nehmen/Vielleicht/Nein bewerten, danach folgt ein Plan. (Chat „Claude RC“)
- Bogen-Ziehen: Vorschlag zur Bewegung (greift auf Kopfhöhe, zu schnell) freigeben oder nicht; vorher im Bogen-Kapitel nachsehen, ob es dort schon gelöst ist. → [Bilanz 13.–14.10.](analysis/2026-10-13-sitzung-animationen-bilanz.md) §5 (Chat „Animationen“)
- Bogen: Pfeil-Anzeige und Schleichen mit Bogen nach den Korrekturen vom 14.10. bestätigen (kann durch das Bogen-Kapitel überholt sein). → [Bilanz 13.–14.10.](analysis/2026-10-13-sitzung-animationen-bilanz.md) §5 (Chat „Animationen“)
- Schwert-Ziehen: Kandidat 26 (ESS) oder 03 (Kubold SnS), 52 Kandidaten gesichtet → [Quellen](reference/zieh-animationen-quellen.md) (Chat „Animationen“)
- Pflanzen-Rohstoffe: Handtest an der Pflanzenreihe im Wald (L_AshTests ist gespeichert) → [Handtest](tests/2026-10-17-pflanzen-handtest.md) (Chat „Ressourcen bearbeiten“)
- Modelle noch offen: Tonkrug, Ort der Ruine, Kleidung, Palisade, altes Bett, Nekromanten-Stab, Name des legendären Bogens. (Chat „Asset-Wechsel“)
- Stimme der Banditen-Rufe; Kaufbelege für zwei Animationspakete. (Chat „Animation Grundbewegung“)
- Soll aus `reference/waffen-am-koerper-ohne-durchdringen.md` ein Skill werden? (Chat „Offen“)
- ARK DevKit auf I: installieren? (Chat „GitHub repository review“)
- Feld „Nummer eingeben → Platz wählen“ auf der Animations-Sichtungsseite gewünscht? (Chat „ESRPG-Inhalte entfernen“)
- Animationspakete kaufen? Empfehlung: zuerst die Sichtungskarten durchgehen, dann RBStudio „100+ Survivors“ (15,92 €) als günstigen Test; Lücken Messer, Tauchen, Sterben mit Kandidaten. Kaufen macht S7even. → [Fab-Prüfung](reference/fab-animationspakete-2026-10-11.md) (Chat „Animationen 11.10.“)
- 17 Commits auf `phase0-fundament` sind noch nicht gepusht (Bogen, Köcher, Pflanzen, Ordnung). Push freigeben?
- Bogen Runde 4: Wahl der Schussarten – (a) Plätze am Bogen + R, (b) zwei Plätze im K-Fenster + R, (c) Schussarten als Felder in der Aktionsleiste 1–9 (Idee S7even, noch unsicher); dazu Auswahl der Fernkampf-Vorteile (Vorschlag Stufen 2–7) absegnen → [Entwurf](superpowers/specs/2026-10-17-bogen-kapitel-design.md) „Tasten ohne Kollision“ / „Fertigkeiten Fernkampf“ (Chat „Archery“ 18.10.)
- Bogen: sollen die doppelten Werkbank-Einträge „(Pflanzenschnur)“ im Namen tragen (bisher zweimal „Jagdbogen“)? (Chat „Waffen“)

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
8. Neues Kapitel Schaden: alle Schadens- und Haltbarkeitswerte an einer Stelle einstellbar.
8a. Halterungen: Zeitpunkt beim Ziehen/Wegstecken (wann die Waffe am Körper verschwindet) und Handposition, nach der Sockel-Runde → [Abschluss](analysis/2026-10-13-chat-animationen-lehren.md) „Offen“

9. Bogen Runde 4: Feuer- und Giftpfeil (Harz und Eisenhut stehen jetzt in den Tabellen), Mehrfachschuss, Pfeilregen – braucht Fertigkeiten (Paket 9); Archery-Projekt ist abgeguckt (18.10., ohne Editor) → [Referenz](reference/archery-abgucken.md); Text „SKY MATERIAL“ auf dem Bogen-Modell entfernen. → [Abschluss 17.10.](analysis/2026-10-17-bogen-chat-abschluss.md) „Offen“
10. Free100Animations umrechnen und einbauen (liegt im Lager, Doppel gelöscht 14.10.; vorher Wurzelweg prüfen, Herkunft in `reference/lager-lizenzen.md`). → [Bilanz 13.–14.10.](analysis/2026-10-13-sitzung-animationen-bilanz.md) §5
11. Koop prüfen: Kommt die Geh-Taste beim Server an (AshServerGehen/AshServerJoggen)?
12. Animal Pack Ultra (wieder im Lager): sichten und den Wurzelweg testen, Lizenz vor Release klären.
13. Crafting-Liste `reference/crafting-stationen-rezepte.md` ist veraltet → `python Tools/build_crafting_list.py "<Datum>"`.
14. Pflanzen Schritt 4: eigene Symbole und Boden-Modelle für Beeren, Pilze, Harz, Kräuter, Flachs, Hanf und Pflanzenschnur (heute Platzhalter). → [Einbauplan](analysis/2026-10-17-pflanzen-rohstoffe-einbauplan.md) §4, §8
15. Rezept-Werkzeug `Tools/build_recipe_info.py`: die 30 Bauteil-Rezepte (`Ash_Recipe_Build_*`) in die Quelle bringen; bis dahin das Werkzeug nicht laufen lassen. → [Abschluss Ressourcen](analysis/2026-10-17-ressourcen-chat-abschluss.md) „Offen“
16. Gift-Zustand für Fliegenpilz (essen) und Giftpfeil – zusammen mit den Tränken. → [Abschluss Ressourcen](analysis/2026-10-17-ressourcen-chat-abschluss.md)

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
