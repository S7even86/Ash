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
1a. **Modelle**: früh fragen, ob S7even eigene Fab-Modelle mitbringt (Zip in Downloads oder im Lager). Vorher selbst in `Vendor/` nach schon gekauften, besseren Modellen suchen, bevor ein Plan ein Modell vorgibt. Einbau-Ordner: Modell, Texturen, Material und BP zusammen unter `/Game/Ash/Items/<Name>`.
2. **Quellen prüfen**: Für neue Animationspakete den Wurzelweg messen (Root Lock, siehe Gedächtnis `root-lock-pruefen`), Rig und Finger prüfen, die Herkunft in `docs/reference/lager-lizenzen.md` eintragen.
2a. **Clips sichten, bevor gewählt wird**: Filmstreifen aller Kampf-Clips im Editor (Muster `Tools/schwert_sichtung.py`), S7even wählt. Im Zweifel die ruhigsten Clips (Stil Crimson Desert, nicht akrobatisch). Hängt die Waffe im Paket an einem eigenen Knochen (9CG: `weapon_r1`), erst diesen Knochen messen, bevor ein Clip als „passt nicht“ verworfen wird.
2b. **Tastenbelegung** gegen die Waffe prüfen (mit Bogen ist die rechte Maustaste Zielen).
3. **Entwurf** `docs/superpowers/specs/JJJJ-MM-TT-<waffe>-design.md` und **Plan** `docs/superpowers/plans/JJJJ-MM-TT-<waffe>.md` schreiben. S7even gibt beide frei. Vor dem Bau einen Git-Tag `vor-<waffe>` setzen.

## B. Gegenstand (§41.3)
4. **Gegenstands-BP** mit dem Bauteil `AshMesh`: Modell und Griff in der Hand (§34). Werkzeuge: `Tools/item_bps_plan.py` + `setup_item_bps.py`. `apply_meshes` immer mit `--nur Zeile,…`, sonst fasst es fremde Abweichungen an.
5. **Halterung**: Art in die Liste `ART` (`bewegung_setup.py`) eintragen, dann `halterung_daten`, `halter_lage`, `halter_item_sockel` laufen lassen. Das ergibt `AshHalter_L_/R_<Name>` oder `AshHalter_Ruecken_<Name>`. `halter_lage` baut `AC_AshHolster.LageMesh` neu auf und `LageName` hängt am Index: neue Waffen hinten anhängen (Muster `Tools/schwert_griff.py halter`).
5a. **Sockel-Fallen**: Sockel ans Modell setzen (`add_socket(s, False)`), Skelett-Sockel lassen sich per Python nicht benennen. Teilen sich Gegner und Spieler die Waffen-Zeile (Banditen halten `BP_AshSword` über `Ash_U_Weapon_Sword`), muss jeder neue Hand-Sockel auch am Gegner-Modell liegen (`SK_Jess_Accessory_001`). Sockel-Werte vor jedem Skript-Eingriff ins Log schreiben, S7evens Lagen nie per Skript „auf eine Linie“ drehen oder schieben.
6. **S7even richtet die Sockel aus** (§41.1). Ihm die Sockel-Namen und das Modell für *Add Preview Asset* nennen. Danach prüfen, ob wirklich gespeichert ist (`EditorLoadingAndSavingUtils.get_dirty_content_packages()`, `git status`), erst dann weiter.
7. **Werte, Symbol, Rezept** (`ash_weapons.csv` und Ähnliche), Stufen und Haltbarkeit. Erzeuger-Skripte (`build_*.py`, `gen_*.py`) nie „zum Ansehen“ starten, auch nicht mit `--help`: erst den Kopf lesen. Neue Werkzeuge mit der Art „Other“ müssen von Hand in `ReistMitIntern` (`BFL_AshReise`, Liste der vier Ash-Hämmer) eingetragen werden, sonst reisen sie nicht mit dem Charakter (Stufe 1).

## C. Animationen (§42)
8. Haltung (AshFindPuppet 1H/2H), Ziehen und Wegstecken, Griff in der Hand.
9. Angriffs-Zeilen in `DT_AshAnimations_Player`: A1–A3, `_Run`, `_ExecVorn`, `_ExecHinten`, `_Schleich`. Bei Bedarf eine eigene Kopie `…_Seq_<Waffe>_MH`. Die Originale im Vendor-Ordner nie bearbeiten.
10. Marken übertragen (`marken`: TraceDamage, ContinueAttack, Zustände). Kombo-Muster siehe Gedächtnis `kombo-system`. Hinrichtungen sind mit Opfer-Clips des Gegners gepaart: nie einzeln auf ein neues Paket umstellen.
11. **Nur Werkzeuge**: eigene Ernte-Animation (Holz, Stein/Erz …), Klick = Hieb beim Loslassen, Halten = Schleife, Ziel tief/hoch je nach Blick.
11a. **Sockel anpassen, nachdem die Animationen stehen** (S7even 18.10.): zuerst der **Halte-Sockel** an der Hand (ein Sockel je Waffenart, der Versatz steckt im Sockel, das Gegenstands-BP-Bauteil `AshMesh` steht auf 0 – dann zeigt *Add Preview Asset* am Sockel genau das Spiel; Muster `Tools/bogen_griff.py`), danach der **Rücken- bzw. Hüft-Halter**. S7even richtet aus. Das Fenster immer mit der passenden Animation öffnen, Vorschau-Modell `SKM_MH_Ash_M_BodyMesh`. Zum Prüfen im Spiel eine Haltung festhalten (Muster `Tools/bogen_vorschau.py`).
11b. **Danach die Animationen noch einmal verfeinern**: Übergänge, Haltung mit den neuen Sockeln, Arme und Hände (Prüfteile `uebergaenge_*` aus `check_bogen.py` als Muster).

## D. Kampf-Schritte (Vorlage: waffenloser Kampf, Plan `2026-10-14-unbewaffneter-kampf.md`)
12. Leichte Kombo: Zeilen, Puffer, Abbruch-Punkt, Tempo.
13. Schwerer Schlag (Rechtsklick, Schadens-Faktor).
14. Block, Parade, Konter.
15. Kampfhaltung, Bewegung, Drehen auf der Stelle. Kampfbewegung der Beine aus demselben Paket (Muster `BS_Ash_Sword_Combat` + Schalter in `ABP_AshFigur`). MetaHuman: vorn = +Y, rechts = −X, sonst ist die Richtungsmessung gespiegelt. Angriffs-Zeilen mit `StopAllMontages` beenden die Kampfhaltung: Haltung kurz vor Schlag-Ende neu starten (Muster ArmOptik).
16. Schritt nach vorn (Wurzelweg), Oberkörper-Schläge in der Bewegung, Lauf-Angriff.
17. Wumms: Rückstoß-Weiten, Taumeln, Kamera-Stoß (Faktor).
18. Treffer-Effekte (Blut/Funken) und Treffer-Töne je Material (`DT_Items` Sounds `Impact_*`).

## Bei jedem Bauschritt
- Blueprint-DSL: vor dem Lauf Klammern zählen, danach die Funktion gegenlesen (ein Klammerfehler hinterlässt eine leere Funktion). Danach speichern.
- Wiederholbare Bauschritte müssen einen halb abgebrochenen Lauf erkennen, sonst baut der zweite Lauf doppelt ein.
- Nach dem Ersetzen eines Abschnitts in Skripten `git diff` gegen HEAD auf entfernte fremde Zeilen lesen.
- Commit: `Ash/Content/Vendor` nicht in `git add` (liegt in `.gitignore`, der ganze add bricht ab). Binärdateien mit fremden, nicht committeten Änderungen nicht mitcommitten, im Bericht nennen.

## E. Prüfen und abschließen
19. Prüfungen: `halter_belegung`, `ziehen`, `kombo` mit der neuen Waffe, dazu eigene Prüfteile. Vorher immer prüfen, ob Play läuft. Höchstens 3 Zwei-Spieler-Läufe pro Sitzung, nur bei eingeschaltetem Bildschirm.
20. Handtest-Liste `docs/tests/<waffe>-handtest.md` und Handtest-Gegenstand auf `L_AshTests_V2` (Hof 11 Materialraum).
21. Abschluss nach Skill `unterlagen-ablage`: Bericht, Eintrag in `docs/STAND.md`, Anleitung §41/§42 ergänzen, wenn neue Stellknöpfe dazugekommen sind.
22. Später: Koop-Nachweis im Freundes-Test.

Nach dem Slice ändern sich die Schritte 5 und 6: drei Platz-Sockel am Körper plus ein Sockel „Halter“ am Modell (Gedächtnis `halterungen`).
