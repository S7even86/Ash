# Bilanz Chat „Animationen“ (13.–14.10.2026)

Auftrag S7even 17.10.: „Speichere das Gelernte, deine Fehler, deine Änderungen, geklärte und offene Punkte aus der Sitzung.“
Ergänzt die Übergabe `docs/archiv/vor-umps/analysis/2026-10-13-animationen-uebergabe.md`. Stand der offenen Punkte: 14.10. – der Bogen wurde seitdem im
Chat „Bogen-Kapitel“ (17.10., Weg C, eigener Bogen) weitergebaut; dortiger Stand geht vor (`docs/reference/bogen-dateien.md`).

## 1. Gebaut (alle auf `phase0-fundament`, nichts gepusht)

| Bereich | Was | Wichtigste Commits / Dateien |
|---|---|---|
| Halterungen | Werkzeuge mit Stiel nach oben (`KOPF_OBEN = False`), 48 Gegenstands-Sockel neu | `0a90a9868`, `Tools/bewegung_setup.py` |
| Testgelände | Waffen-Tische Hüfte/Rücken nach Halterungs-Art, Schilder | `c2d66bddf`, `Tools/archiv-altes-ash/place_waffen_tisch.py` |
| Prüfwerkzeuge | Bildserie in Zeitlupe (`zieh_serie_bew`), Nahaufnahmen, Kontroll-Kette Bogen | `be039d258`, `Tools/archiv-altes-ash/check_gasp_bewegung.py` |
| Zieh-Animationen gesucht | 52 Kandidaten aus 9 Paketen ins Lager, vermessen, Sichtungskarte + Übersichtsseite | `ac11581f1`, `2a1fc9bc3`, `743d2a5d4`, `880e1127c`, `Tools/archiv-altes-ash/lager_zieh_vermessen.py`, `Tools/archiv-altes-ash/lager_zieh_karte.py`, `docs/reference/zieh-animationen-quellen.md` |
| Bogen-Satz | Paket nach Ash, Umrechner, 82 Animationen, Mischräume, Haltung 4, Drehung, Tempo, Zielen, Schuss, Ziehen/Wegstecken, Prüfungen | `e5be37af0` … `791d5ccbd`, Plan `docs/superpowers/plans/2026-10-13-bogen-animationen.md` |
| Bogen-Korrekturen | DefaultSlot im Bogen-Zweig, Luft/Drehsperren/Tempo, Finger (Mittelhand), Root Lock, Pfeil an die Hände, Zoom nur rechte Taste | `ddb9d32a5`, `569e71dce`, `8d78f9fbe`, `35d59fac2` |
| ESRPG | `UpdateCamera`: Zielkamera nur noch über ShouldAiming | `35d59fac2`, `docs/reference/esrpg-lehren.md` |
| Lager | Free100Animations eingelagert, 22 Doppel gelöscht | `b150b19a0` |
| Doku | Bogen-Dateiliste, Umrechner-Vergleich, Übergabe, Lizenz-Abschnitt „vor Release klären“ | `docs/reference/bogen-dateien.md`, `umrechner-vergleich.md`, `lager-lizenzen.md` |

## 2. Entscheidungen

- Werkzeuge hängen mit dem Stiel nach oben. Bögen kommen ans Kapitel-Ende (später vorgezogen auf S7evens Wunsch).
- Bogen: ganzer Satz, Weg A (bereit gesenkt / zielen gespannt), immer zur Kamera drehen (außer Sprint), Schulterkamera, rechte Taste halten,
  Linksklick allein zoomt nicht.
- Zieh-Animationen: Fab/Festplatte nutzen, Lizenzen erst vor Release klären (Herkunft in `lager-lizenzen.md`).
- DCS-Pakete (Bundle, Magic, Archery): nicht nehmen (zweites Rahmenwerk, Archery „KI nicht erlaubt“). BCD-Bundle: später fürs Kampf-Kapitel.
- Free100Animations: „wir nehmen die, die sind gut“ → Quelle für Überlebens-Handlungen und Magie.
- Neuer Chat beginnt bei den Grundbewegungen, erster Schritt Umrechner-Vergleich (am 14.10. dort erledigt: automatischer Umrechner gleitet ~10 % weniger).

## 3. Gelernt

- **Wurzelweg prüfen:** Bow-Pack-Laufen ist nicht in place → ohne Force Root Lock lief das Modell aus der Kapsel (S7evens Hinweis). Tempo der
  Mischraum-Proben aus dem Wurzelweg nehmen, nicht aus dem Standfuß (Standfuß-Messung lag ~10 % zu niedrig).
- **Umrechner:** Fuzzy-Zuordnung legt UE4-Finger-Ketten auch auf die MetaHuman-Mittelhand → „gebrochene“ Finger. Mittelhand ohne Quelle.
  Quell-Rigs brauchen die 4 IK-Ziele; Epics `RTG_MH_IKRig` ist MetaHuman→MetaHuman.
- **Mischraum-Zweige im ABP** brauchen einen eigenen `DefaultSlot`, sonst sind Rolle/Sitzen unsichtbar; in der Luft Paket-Zustände.
- **ESRPG-Bogen:** Pfeil hängt an `SK_Bow`/`Bow_Arrow` mit eigener Jess-Spann-Animation; Zielkamera = ShouldAiming ∨ OverriddenAiming;
  Loslassen der rechten Taste schaltet Zielen schon aus (Halten war vorhanden).
- **Editor-/DSL-Fallen:** EventGraph eines ABP nicht neu schreiben (AnimNotify-Ereignisse) – nur anhängen; Cast im ABP behält alten Wert;
  `==` vergleicht Zahlen (Text: `EqualExactly(String)`); Vektor-Rechnung über `FindLookatRotation`/`TransformLocation`; Setter-Argumente
  `(Set… wert ziel)`; Aim-Offset-Knoten nicht per DSL → `BlendspacePlayer(AO)` + `ApplyMeshSpaceAdditive`; `delete_asset` auf referenzierte
  Assets im offenen Editor hängte Ash → überschreiben statt löschen; Gruppen mit Ring-Verweisen gemeinsam löschen (`delete_loaded_assets`).
- **Prüfen:** Zeitlupe über `slomo` am Spieler-Controller, Prüf-Uhr läuft in Spielzeit mit; freie Bahn (`frei_on`/`seit_frei`), sonst läuft
  die Figur in Banditen; Fußrutsch-Messung ist bei Lauftempo grob (normales Laufen 59 %).

## 4. Fehler

1. Fußrutschen 203 % zuerst der Messung zugeschrieben, statt den Wurzelweg zu prüfen – S7even fand den Root Lock.
2. Paket-Animationen ohne Prüfung von Wurzelweg, Retarget-Pose und IK-Zielen umgerechnet (Bogen-Rig ohne IK-Ziele).
3. Bogen-Zweig im ABP am DefaultSlot vorbei gebaut (vom Prüfer gefunden).
4. EventGraph von `ABP_AshFigur` gelöscht/neu geschrieben → zweimal Neuladen nötig; einmal lief der alte Schritt trotz fehlgeschlagener
   Ersetzung weiter (Befehlskette nicht abgebrochen).
5. Skript löschte eine referenzierte Datei im offenen Editor → Ash hing, musste beendet werden.
6. Rücken-Sockel auf „Hand am höchsten“ gelegt → Bogen über dem Kopf (zurückgenommen).
7. Heredoc-/Backslash-Fallen mehrfach; Hilfsfunktionen hinter ihrer Verwendung eingefügt (NameError); einmal Play gestartet, während das
   Lager offen war (0,7 GB frei).
8. Nutzer-Frage nach den Dateipfaden ging in einer langen Nachricht unter; „Halten der rechten Taste“ als fehlend behauptet, obwohl ESRPG es konnte.
9. Starker/geduckter Schuss zugesagt, aber nur der leichte stehende gebaut (im Ledger als Abweichung vermerkt).

## 5. Offen (Stand 14.10.)

- Bogen-Ziehen: greift auf Kopfhöhe (Rücken-Bogen 75–90 cm daneben), hoch und wieder runter, zu schnell – Vorschlag (linke Hand per IK,
  Ziehen bei 0,93 s beenden, Rate 1,0) nicht freigegeben. → seitdem im Bogen-Kapitel (17.10.) neu angegangen, dort prüfen.
- „Pfeil wird nicht richtig angezeigt“ und Schleichen mit Bogen: nach den Korrekturen nicht von S7even bestätigt.
- Schrift „SKY MATERIAL“ am Bogen-Modell: Herkunft unbekannt.
- Zieh-Animationen fürs Schwert/Hüfte: 52 Kandidaten gesichtet, Auswahl durch S7even offen (beste: Essential Sword & Shield Nr. 26, Kubold SnS Nr. 03).
- Free100Animations: Wurzelweg prüfen, umrechnen, einbauen; Lizenz/Quelle eintragen.
- Fremde, nicht von mir geänderte Dateien in `git status` (ESRPG-Bausteine, Karten, `ST_Ash_UI.csv` …) – nicht angefasst.
