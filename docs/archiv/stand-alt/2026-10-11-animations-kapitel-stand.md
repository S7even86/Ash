> **Ersetzt durch [docs/STAND.md](../STAND.md) (17.10.2026).** Nur noch Verlauf, hier nichts mehr eintragen.

# Animations-Kapitel – Stand 11.10.2026

S7even 11.10.: „lass uns zuerst animation machen“ – das Kapitel kommt **vor** Paket 8. Heute: GASP-Probe, Bestandsaufnahme
aller Animationen, Sichtung mit Karten im Lager.

## 1. GASP-Probe (Motion Matching für die Bewegung)

Bericht: [2026-10-11-gasp-probe-bericht.md](2026-10-11-gasp-probe-bericht.md). Zweig `spike-gasp`.

- Gebaut: Probe-Figur mit versteckter GASP-Puppe, Umrechner auf den MetaHuman, Ducken, GASP-Drehung.
- Gemessen: Bildrate gleich (76–86 zu 78–88), Füße am Boden, Rolle/Hieb/Trinken laufen.
- Handtest S7even: Einsinken/Fuß behoben, „Duck- und Schleich-Animation von GASP gut“, schief/rückwärts → Drehung umgebaut (noch nicht im Play geprüft).
- Vorläufige Empfehlung: **GASP ja, als Mischform** (altes `ABP_Jess_MH` behalten, nur Beine/Grundbewegung von GASP), wenn Koop und Ich-Sicht bestehen.

## 2. Bestandsaufnahme

- Seite **Ash Animationen**: https://claude.ai/artifact/UGmH2MZuwK89GPKGnaNrEF (Benutzt / Quellen / Was fehlt / Bogen / Fragen).
- 1065 Animationen erreichen Ash heute (Spieler 449, davon 201 in Nutzung; Banditen auf Jess 468; Tiere 64; Untote 39; Wolf 8).
- Werkzeuge: `Tools/archiv-altes-ash/anim_inventory.py` (headless), `anim_inventory_sort.py`, `build_anim_overview.py`.
- Entscheidungen S7even: **Schusswaffen fallen ganz weg** (auch ESRPG-Reste), **Gießkanne bleibt** (Farming).

## 3. Neue Pakete im Lager (11.10.)

Lizenzen: [lager-lizenzen.md](../reference/lager-lizenzen.md) „Nachtrag 11.10.2026“. Einsortiert headless (`Tools/archiv-altes-ash/lager_sort_many.py`), neu gespeichert, Material-Scan sauber.

| Paket (Vendor/…) | Quelle | Animationen | Lizenz |
|---|---|---|---|
| ArcherySystem (Third Person Archery) | Fab | 265 (+5 Bogen) | ✅ |
| ActorCore_Sample_Motions | Fab | 26 | ✅ |
| CharacterEmotes | Fab | 68 | ✅ |
| DeadBodies_Poses_nikoff | Fab | 30 | ✅ |
| DynamicFalling | Fab | 10 | ✅ |
| Free_Crawl_Animation | Fab | 10 | ✅ |
| ArcherAnimsetPro | Platte F: | 657 (51 für Bogen mit Knochen) | ❓ Nachweis fehlt |
| OpenWorldLocomotion | Platte F: | 432 | ❓ |
| OpenWorldAnimset | Platte I: | 413 | ❓ |
| OrcaGamesFullAnimBundle | Platte F: | 377 | ❓ |
| Bow_MocapAnimPack | Platte F: | 236 | ❓ |

Nicht übernommen: Adventure Game Animset (Dateien verschlüsselt/unlesbar, Kopie in `AshLager/Saved/Nicht_ladbar`), übrige Pakete auf F:/I: ohne Nachweis, WeTransfer-Datei (Raubkopie-Hinweis). 17 Fab-Pakete hat der Launcher nicht ins Projekt gelegt (Liste im Lizenz-Nachtrag).

## 4. Sichtung

- **Karten im Lager** (`/Game/Sichtung/`), gebaut von `Tools/archiv-altes-ash/sichtung_karte.py`, Index `AshLager/Saved/sichtung_karte.json` (Nummer → Paket/Pose/Name/Pfad):

  | Karte | Figuren |
  |---|---|
  | L_Sichtung_1_GASP | 1872 |
  | L_Sichtung_2_Kampf | 1804 |
  | L_Sichtung_3_Bewegung | 1277 |
  | L_Sichtung_4_Tiere | 330 |
  | L_Sichtung_5_Rest (`Tools/archiv-altes-ash/sichtung_karte_rest.py`) | 1199 Einträge, 1047 Figuren: Pakete weg 216, Schusswaffen 127, Doppelte 146, Mischräume 244, Montagen 134, kleine Pakete 233, Hilfsdateien 97, ohne Modell 2 |

  Pakete alphabetisch, Reihen immer in derselben Reihenfolge (1 Stehen … 17 Tod, 18 Sonstiges), leere Reihen weg. Kontrolle `Tools/archiv-altes-ash/sichtung_karten_pruefen.py`: 0 Fehler.
- **Von den Karten genommen** (Dateien bleiben im Lager): [animations-sichtung-entfernt.md](../reference/animations-sichtung-entfernt.md) – Pakete weg (S7even: Motifect Magic/Locomotion, Free Crawl, Character Emotes, Bitpart) 216, Schusswaffen 127, Doppelte nach Namen 146.
- **Inhalts-Doppelte:** Vorschlag (655, vor allem „InPlace“-Kopien in Archer Animset Pro) liegt in `sichtung_karte.json` → `doppelt_vorschlag`, **nicht angewendet** (S7even filtert selbst). Lehre: Fingerabdruck braucht Wurzel + Wirbelsäule, sonst Falschtreffer.
- **Sichtungsseite** mit 189 Plätzen je Haltung und Kartennummern: https://claude.ai/artifact/Nu47JhNtveDTYKsKt3tAzb (Urteile im Seiten-Speicher, Sammlungen `urteile`, `topf`). Bisher: Schwert · Stehen → Fantasy Characters „Warrior Idle“.

## 4b. Kaufkandidaten auf Fab

12 Angebote geprüft: [fab-animationspakete-2026-10-11.md](../reference/fab-animationspakete-2026-10-11.md).
Empfehlung: erst Sichtung, dann RBStudio „100+ Survivors“ (15,92 €) als Test; MotionCapify, Scorpneo (Werkzeuge) und Open World Animset nicht kaufen.

## 5. Offen / nächste Schritte

1. Sichtung weiter: S7even nennt Pakete „weg“ / Nummern je Platz; ich trage ein und ziehe Karten + Seite nach.
2. Ash-Karte mit den heutigen MetaHuman-Animationen (`sichtung_karte.py ash`), ohne Schusswaffen.
3. GASP-Probe zu Ende: Drehung + Ich-Sicht + Koop im Play, Mischform bauen, Fußschritt-Brücke, Bericht abschließen.
4. Fragen an S7even: Herkunft/Lizenz der Motifect-Pakete (jetzt aus der Sichtung raus) und von MCO Mocap; Kaufnachweise für die ❓-Pakete; ob entfernte Pakete auch aus dem Lager gelöscht werden sollen (bisher nein).
5. Danach: Detailplan für die Teilprojekte Bewegung, Waffen-Sätze, Einzel-Aktionen (Liegen, Trinken am Ufer), Gegner.

## 6. Vorgehen Schritt für Schritt (S7even 11.10. spät)

Eins nach dem anderen: erst **Stehen**, dann Bewegen (was die Steuerung braucht), dann Joggen/Rennen, Ducken usw.
Vor dem Bewegen die GASP-Frage klären (GASP bringt einen ganzen Satz Gehen/Joggen/Ducken mit).

**Schritt 1 – Stehen** (entschieden): nur Grundhaltung ohne Gegenstand (Gegenstands-Haltungen später bei den Waffen-/Werkzeug-Sätzen);
eine Haupt-Haltung, nach ein paar Sekunden Stillstand gelegentlich eine Variation; Stil ruhig, leicht wachsam.
Auswahl in zwei Runden: (1) Lager-Karte `/Game/Sichtung/L_Sichtung_Stehen` (`Tools/archiv-altes-ash/sichtung_auswahl.py`, gleiche Nummern wie
die großen Karten): 21 Haupt-Haltungen + 13 Variationen, S7even nennt Favoriten; (2) nur Favoriten auf den MetaHuman umrechnen,
neben der heutigen Ash-Haltung zeigen, endgültig wählen.

**Entschieden 11.10. spät (S7even: „mach alles gasp“):** Die ganze Bewegung kommt von GASP – Stehen (GASP Nr. 10, Unterbrechungen Nr. 4–9
als Variationen), Gehen, Joggen, Rennen, Ducken, Drehen, Start/Stopp. Keine Auswahl aus anderen Paketen mehr dafür; nur prüfen, ob es gut
aussieht, und Lücken ergänzen (z. B. Schwimmen). Waffen, Werkzeuge und Aktionen bleiben eigene Schritte. Weg: Mischform (Kopie `ABP_Jess_MH`,
darin GASP-Grundbewegung). Bedingung bleibt: Koop und Ich-Sicht bestehen.

## 7. Nachtbau GASP-Mischform (12.10.)

Gebaut und in der Spielfigur: [Nachtbericht](2026-10-12-gasp-mischform-nachtbericht.md). Offen: Koop-Prüfung mit 2 Fenstern, Handtest-Seite
https://claude.ai/artifact/VW6jJMwgx7PcquhUnCCkym, Fragen Armbrust / Probe aufräumen.

## 8. Kurswechsel 12.10. morgens: eigenes Bewegungssystem statt GASP

Handtest der Mischform (S7even): Rennen „wie ein Kinderspiel“ – zu viel Schwung, 20° Vorlage (gemessen: GASP selbst 19°, Umrechnung
verstärkt nichts), Arme übertrieben, Fußstil gefällt nicht. Nach dem Oberkörper-Fix (nur Arme aus ESRPG) bleibt es GASPs Stil.
**Entscheidung S7even: eigenes Bewegungssystem** – klassische Mischräume mit selbst ausgesuchten Animationen (Sichtung), kein Motion
Matching. GASP-Animationen dürfen als einzelne Animationen weiter benutzt werden (z. B. Ducken, das ihm gefiel). Die GASP-Mischform
bleibt im Spiel, bis das eigene System steht; Rückweg Tag `vor-gasp-mischform`.
Erste Auswahl-Karte: `/Game/Sichtung/L_Sichtung_Rennen` (23 Kandidaten Joggen/Rennen + Sprinten).

## 9. Eigene Bewegung gebaut (12.10. mittags)

S7even kaufte das **Simple Survival Animation Pack** (Demo-Karte „gutes Gefühl, Kamera gut“) und wählte **Weg 2**: alle 681
Animationen auf den MetaHuman umgerechnet, keine Puppe mehr. Die Demo-Steuerung des Pakets ist jetzt `ABP_AshBewegung` und läuft
als Linked Anim Graph im Körper. Dazu kommen Ducken je Haltung, Haltung je Gegenstand, Fußschritte, Tempo und Kamera wie in der Demo.
Play-Prüfungen bestanden: stehen, ducken, laufen, Bogen-Haltung, Kampf, Wasser, Souls-Drehung, Tod, Schritte, Ich-Sicht.
Aufbau und Lehren: [bewegung-einbau.md](../reference/bewegung-einbau.md). Offen: Koop-Prüfung, Handtest, Anlaufen/Stoppen/Drehen,
Fuß-Ausgleich an Hängen.

## 10. Teilprojekt A „Ash-Figur“ gebaut (12.10. nachmittags)

S7even: „komplett weg von ESRPG, alle Animationen tauschen“. Brainstorming → Entwurf `docs/archiv/vor-umps/superpowers/specs/2026-10-12-ash-figur-animation-design.md`,
Plan `docs/superpowers/plans/2026-10-12-ash-figur-animation.md`. Paket-ABP `ABP_AshFigur` ist Chef, Jess-Schicht vorübergehend; Angriffe
(Kombo 1–3), Treffer-Reaktionen, Rolle, Tod aus dem Paket. Prüfungen grün (Kombo, Nahkampf-Schaden, Bogen-Schuss, Laufen, Ducken, Sprung,
Rolle, Wechsel, Bogen-Haltung, Block, Wasser, Souls-Drehung, Tod, Schritte, Kamera, Ich-Sicht). Weiter: B Überlebens-Handlungen, C Ersatz
Bogen/Block/Schwimmen, D Feinschliff.

## 11. Fahrplan ab 13.10. (nach Handtest 2 + 3)

Reihenfolge wie im Entwurf A → B → C → D, dazwischen die Halterungen. Der 4-Schritte-Plan „Kampfgefühl“
(`docs/reference/fremde-spiele-analyse.md` §4) ist eingeordnet, nichts davon ist eine neue Entscheidung.

| Schritt | Inhalt | Kampfgefühl-Schritt (fremde-spiele-analyse §4) | Stand |
|---|---|---|---|
| **A** Ash-Figur | Paket-ABP als Chef, Kombos, Sprint-/Schleich-Angriff, Hinrichtungen, Sitzen, Ziehen im Laufen | **4 Drehen am Schlaganfang** – gebaut als „Kombo lenkbar“ (Handtest 2 Task 3, Drehrate 240 °/s beim Angriff) | fertig; Handtest 3 fertig (`02129af34`, `8f14e8af6`) |
| **A+** Prüf-Nachtrag | Nachweis per Test | **2 Eingabe merken** – ESRPG merkt einen Klick während des Angriffs (`TryContinueAttack`) und löst ihn am Weiter-Fenster ein; Test „Klick vor dem Fenster“ schreiben, nur wenn er fehlschlägt bauen | **erledigt 13.10.**: `kombo_frueh_bew` grün (Klick 0,2 s nach dem ersten → Angriff 2), nichts zu bauen |
| **H** Halterungen | Ziehen/Wegstecken/Wechsel an Hüfte und Rücken, Einstellung | – | **gebaut 13.10. nachts** (Plan `docs/superpowers/plans/2026-10-13-halterungen.md`, 7 Prüfungen + Rückfall grün); offen: Handtest, Menüzeile der Einstellung, Koop-Test |
| **B** Überlebens-Handlungen | Holz hacken, Abbauen, Häuten, Essen, Trinken, Schlafen als Paket-Montagen | – | offen |
| **C** Ersatz für die Jess-Schicht | Bogen, **Block**, Werfen, Schwimmen aus Paketen | **3 Abbrechen** – Ausweichen aus dem eigenen Schlag gibt es (`DodgeAttackCancel` 0,35 s, mit den Paket-Angriffen nachprüfen); **Abbruch in den Block** kommt mit dem neuen Block, dazu aus Crimson Desert: perfektes Blocken/Ausweichen mit Fenster je Schwierigkeit, Block bricht bei leerer Ausdauer, nicht blockbare Angriffe | offen |
| **D** Feinschliff | Anlaufen/Stoppen/Drehen auf der Stelle, Fuß-Ausgleich am Hang, weichere Hände | **1 Wumms bei Treffern** (Treffer-Stocken 0,05–0,1 s, Kamerawackeln, Zucken – mit Schalter Vorher/Nachher) als **erster** Teil von D; **4 Feinschliff** (stärker drehen in den ersten ~0,2 s); Kombo-Zeitleiste im HUD gehört zum Interface | offen |
| **K** Koop-Prüfung | ganze neue Figur mit zwei Fenstern (Bildschirm an) | – | offen, vor dem nächsten Push sinnvoll |

Messmethode für 1–4 (fremde-spiele-analyse §4): kurze Kampfszenen (≥ 60 fps) aus Crimson Desert / Where Winds Meet und Ash
aufnehmen, Claude zerlegt sie Bild für Bild (Treffer-Stocken, Kamerawackeln, Abbruch-Zeitpunkt, Kombo-Abstand, Block-Fenster).
Szenenliste offen.

**Abgleich 13.10. vormittags** (Vormerkungen S7even in `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md` + offene Punkte aus dem
Chat „Offen“, Handtests 07.10. / `week-08-checkliste.md`):

| Punkt | Herkunft | Stand / Schritt |
|---|---|---|
| Holster und Rückenslot | Vormerkung 1 | **gebaut** 13.10. nachts (H) |
| Geduckt sprinten = schneller schleichen (Paket-Animationen) | Vormerkung 2 | **gebaut 13.10.** (326 cm/s, Ausdauer wie Sprinten); Handtest: Schritte beim schnellen Schleichen |
| Anleitung Animationen bearbeiten/austauschen inkl. Notifies | Vormerkung 3 | **geschrieben**: `docs/anleitungen/editor-einstellungen.md` §42 (42.1–42.7) |
| Eigene Ernte-Animationen Axt/Spitzhacke | Vormerkung 4 | **B** (Vorschlag `2026-10-13-teilprojekt-b-vorschlag.md`: Wood-Chopping, Mining) |
| Kampf flüssiger (Übergänge, Blenden, Kombo-Fluss, Trefferpausen) | Vormerkung 5 | teils (Ausblenden 0,5 s, Eingabe merken grün); Rest **D** (Wumms zuerst) |
| Messer- und Stein-Haltung in der Hand | Offen, Handtest 07.10. | offen → C (Haltung 3 / ESRPG-Arme ersetzen) |
| Eigene Messer-Hieb-Animation | Offen | offen → C/D (Paket hat keine eigene Messer-Reihe; 1H-Angriffe prüfen) |
| Seitrolle mit Lock-on verändert den Abstand | Offen, Kampf-Seite Gruppe 5 „nok“ | offen → C (Messung `Tools/archiv-altes-ash/check_dodge_release.py`) |
| Banditen-Ausholen mit Ton/Animation | Offen (g5) | offen → D |
| Bogensehne bewegt sich nicht | Offen | offen → C (Bogen aus Paketen) |
| Rollen-Feinschliff (Ausblenden/Länge) | Offen + Schlussprüfung Handtest 2/3 | Handtest; Prüfung misst Rolle + Gehen zusammen |

**Übergabe 13.10. aus Chat „Spielkonzept“:** Schritt D1 „Wumms“ neu geplant nach Crimson-Desert-Videomessung – `docs/superpowers/plans/2026-10-13-kampf-wumms.md` (5 Tasks: Rückstoß + Taumeln, Kamera-Schub, Treffer-Ton/Partikel, Stocken nur als Schalter `AshHitStop` (Standard aus), Handtest). Ersetzt das alte „Treffer-Stocken 0,05–0,1 s“. Grundlage `docs/archiv/vor-umps/analysis/2026-10-13-cd-videoanalyse.md`. Bau erst nach S7evens Ja zum Plan und Wahl der Ausführung; nach der Sockel-Runde.

**Vorgemerkt nach dem Slice (S7even 13.10.):** Halterungen bleiben nach dem Ausloggen erhalten – Belegung (Plätze, Modelle) je Spieler im Spielstand speichern und beim Einloggen wiederherstellen, wie n00dHolster es macht (Speichern je Spieler-Name). Heute ist der Körper nach dem Neu-Einloggen leer, bis die Waffen einmal gezogen wurden.

**Entscheidung S7even 13.10.:** Halterungs-Sockel für den Slice **je Waffe am Körper** (49 Sockel `AshHalter_L_/R_/Ruecken_<Name>`, sichtbar einstellbar). **Nach dem Slice** auf „beides“ umstellen: 3 Platz-Sockel am Körper (je Körper/Rüstung) + ein Sockel „Halter“ je Waffen-Modell (Vendor-Modelle: Regel gegen Überschreiben beim Fab-Import nötig); S7evens Lagen werden dabei automatisch umgerechnet.

Überschneidung gefunden: `Tools/ash_tables/apply_combat_anims.py` (Offen, 07.10.) hätte Rolle und Treffer-Reaktionen auf die alten
Animationen zurückgesetzt – seit 13.10. gesperrt (Hinweis im Skript), Quelle ist `bewegung_setup.py aktionen`.
