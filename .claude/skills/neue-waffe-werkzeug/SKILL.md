---
name: neue-waffe-werkzeug
description: Fester Ablauf für jede neue Waffe und jedes neue Werkzeug in Ash (Schwert, Speer, Bogen, Axt, Hacke, Hammer, Angel …) – von der Fragerunde über Gegenstands-BP, Halter-Sockel, Animationen, Kampf-Schritte bis Handtest und Eintrag in STAND.md. Benutzen, sobald eine Waffe oder ein Werkzeug neu eingeführt, umgebaut oder auf Kampf-Niveau gebracht wird.
---

# Neue Waffe / neues Werkzeug

Immer in dieser Reihenfolge, keinen Schritt überspringen. Bei jedem Schritt im Fortschritt-Protokoll des Plans abhaken.
Grundlage: Anleitung `docs/anleitungen/editor-einstellungen.md` §41.3 (Halterungen), §42 (Animationen), §43 (Kampf ohne Waffen als Vorlage).
Waffen-Themen (z. B. Schwert-Klang) erst im Kapitel der Waffe, nicht vorziehen.

## A. Vorbereitung (mit S7even)
1. **Fragerunde**: eine Frage pro Runde. Fragen: Rolle der Waffe, Stufen und Material, ein- oder zweihändig, Halterung (Hüfte, Rücken, nie am Körper), gewünschtes Gefühl (Vorbild Crimson Desert), welche Animationen aus welchem Paket.
2. **Quellen prüfen**: Für neue Animationspakete den Wurzelweg messen (Root Lock, siehe Gedächtnis `root-lock-pruefen`), Rig und Finger prüfen, die Herkunft in `docs/reference/lager-lizenzen.md` eintragen.
3. **Entwurf** `docs/superpowers/specs/JJJJ-MM-TT-<waffe>-design.md` und **Plan** `docs/superpowers/plans/JJJJ-MM-TT-<waffe>.md` schreiben. S7even gibt beide frei. Vor dem Bau einen Git-Tag `vor-<waffe>` setzen.

## B. Gegenstand (§41.3)
4. **Gegenstands-BP** mit dem Bauteil `AshMesh`: Modell und Griff in der Hand (§34). Werkzeuge: `Tools/item_bps_plan.py` + `setup_item_bps.py`.
5. **Halterung**: Art in die Liste `ART` (`bewegung_setup.py`) eintragen, dann `halterung_daten`, `halter_lage`, `halter_item_sockel` laufen lassen. Das ergibt `AshHalter_L_/R_<Name>` oder `AshHalter_Ruecken_<Name>`.
6. **S7even richtet die Sockel aus** (§41.1). Ihm die Sockel-Namen und das Modell für *Add Preview Asset* nennen. Danach weiter.
7. **Werte, Symbol, Rezept** (`ash_weapons.csv` und Ähnliche), Stufen und Haltbarkeit.

## C. Animationen (§42)
8. Haltung (AshFindPuppet 1H/2H), Ziehen und Wegstecken, Griff in der Hand.
9. Angriffs-Zeilen in `DT_AshAnimations_Player`: A1–A3, `_Run`, `_ExecVorn`, `_ExecHinten`, `_Schleich`. Bei Bedarf eine eigene Kopie `…_Seq_<Waffe>_MH`. Die Originale im Vendor-Ordner nie bearbeiten.
10. Marken übertragen (`marken`: TraceDamage, ContinueAttack, Zustände). Kombo-Muster siehe Gedächtnis `kombo-system`.
11. **Nur Werkzeuge**: eigene Ernte-Animation (Holz, Stein/Erz …), Klick = Hieb beim Loslassen, Halten = Schleife, Ziel tief/hoch je nach Blick.
11a. **Sockel anpassen, nachdem die Animationen stehen** (S7even 18.10.): zuerst der **Halte-Sockel** an der Hand (ein Sockel je Waffenart, der Versatz steckt im Sockel, das Gegenstands-BP-Bauteil `AshMesh` steht auf 0 – dann zeigt *Add Preview Asset* am Sockel genau das Spiel; Muster `Tools/bogen_griff.py`), danach der **Rücken- bzw. Hüft-Halter**. S7even richtet aus. Das Fenster immer mit der passenden Animation öffnen, Vorschau-Modell `SKM_MH_Ash_M_BodyMesh`. Zum Prüfen im Spiel eine Haltung festhalten (Muster `Tools/bogen_vorschau.py`).
11b. **Danach die Animationen noch einmal verfeinern**: Übergänge, Haltung mit den neuen Sockeln, Arme und Hände (Prüfteile `uebergaenge_*` aus `check_bogen.py` als Muster).

## D. Kampf-Schritte (Vorlage: waffenloser Kampf, Plan `2026-10-14-unbewaffneter-kampf.md`)
12. Leichte Kombo: Zeilen, Puffer, Abbruch-Punkt, Tempo.
13. Schwerer Schlag (Rechtsklick, Schadens-Faktor).
14. Block, Parade, Konter.
15. Kampfhaltung, Bewegung, Drehen auf der Stelle.
16. Schritt nach vorn (Wurzelweg), Oberkörper-Schläge in der Bewegung, Lauf-Angriff.
17. Wumms: Rückstoß-Weiten, Taumeln, Kamera-Stoß (Faktor).
18. Treffer-Effekte (Blut/Funken) und Treffer-Töne je Material (`DT_Items` Sounds `Impact_*`).

## E. Prüfen und abschließen
19. Prüfungen: `halter_belegung`, `ziehen`, `kombo` mit der neuen Waffe, dazu eigene Prüfteile. Vorher immer prüfen, ob Play läuft. Höchstens 3 Zwei-Spieler-Läufe pro Sitzung, nur bei eingeschaltetem Bildschirm.
20. Handtest-Liste `docs/tests/<waffe>-handtest.md` und Handtest-Gegenstand auf `L_AshTests` (Testraum „Töne · Schritte · Blut“).
21. Abschluss nach Skill `unterlagen-ablage`: Bericht, Eintrag in `docs/STAND.md`, Anleitung §41/§42 ergänzen, wenn neue Stellknöpfe dazugekommen sind.
22. Später: Koop-Nachweis im Freundes-Test.

Nach dem Slice ändern sich die Schritte 5 und 6: drei Platz-Sockel am Körper plus ein Sockel „Halter“ am Modell (Gedächtnis `halterungen`).
