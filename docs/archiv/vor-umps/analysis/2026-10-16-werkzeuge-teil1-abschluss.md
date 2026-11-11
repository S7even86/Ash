# Abschluss Werkzeuge Teil 1 – Beile, Spitzhacken, Messer (16.10.2026)

Plan `docs/superpowers/plans/2026-10-15-werkzeuge-beil-hacke-messer.md`, Entscheidungen `docs/archiv/vor-umps/analysis/2026-10-15-kapitel-werkzeuge.md`,
Handtest-Seite https://claude.ai/artifact/9QQ1uR5Y7h6btXQtmgnrC1 (Checkliste `docs/tests/werkzeuge-teil1-checkliste.md`), Anleitung §45.
Alle Tasks 0–8 gebaut und geprüft; Gesamtprüfung (unabhängiger Prüfer): 1 Critical + 2 Important behoben, Rest unten.

## Fortschrittsbuch (Entscheidungen, Befunde, Prüfungen)


Setup: Ruling: kein Worktree, Arbeit direkt auf phase0-fundament in G:/Game — der laufende Unreal-Editor hängt an diesem Checkout, alle Kapitel liefen so — Kosten falls falsch: fremde Änderungen im Arbeitsbaum, daher nur eigene Dateien committen.
Start-Commit: 2f7ff046d
Pre-flight: T2 liefert Zeilen → T3/T4/T7 verbrauchen (Namen identisch); T3 liefert AC_AshWerkzeug.Art/Hieb → T4/T5/T6/T7; T7 Messer-Tags ändern Art 3 von T3 → in T3 Messer-Runde erst nach T7 erwarten. Ruling: Messer-Stich-Prüfung aus T3 in T7 verschoben — Art 3 greift erst mit neuen Tags — Kosten: keine.
Task 0: Ruling: keine temporäre Animations-Kopie, Messung über vorhandene Zeile Attack_Sword_A1 + direkt gespielte Tool_Hatchet — gleiche Aussage, nichts aufzuräumen — Kosten: keine.
Task 0: Befund: TraceDealDamage_Server zieht Bäumen/Minen selbst Holz-/Erzschaden ab und ruft danach CheckToolHitAnimation (spielt ToolHitAnims-Zeile Tool_*_Hit = Jess) — Ruling: in Task 2 die Tool_*_Hit-Zeilen leeren bzw. auf Ash-Fortsetzung stellen, sonst springt der Paket-Hieb nach dem Treffer in Jess — Kosten: ein Zeilentausch.
Task 0: Befund: Ausdauer pro Werkzeug-Hieb = ESRPG ChangeEnergy(ToolInteractionEnergyConsumption) in TryToolInteraction — AC_AshWerkzeug muss denselben Wert abziehen.
Task 0: Befund: erster Lauf direkt nach Editor-Neustart Schwert-Zeile −0 (zweiter Lauf −15,7) — einmalig, Task-3-Prüfungen messen mehrfach.
Task 0: complete (commits 2f7ff046d..1258e46de, tests: run_check werkzeug_mess_bew → PASSED, Werte −18,9/−15,7/−14,9)
Task 1: Ruling: kein eigener Teil werkzeug_halter_bew – halter_belegung_bew prüft jetzt genau das (Beil weggesteckt -> Plätze [schwert, None, None]) — Kosten: keine.
Task 1: Ruling: zweite Hüftwaffe in Bild-/IK-Prüfungen = Weapon_Sword_Gut, in halter_doppelt = Fackel — es gibt keine weitere Einhand-Waffe — Kosten: Bilder zeigen zwei gleiche Schwerter.
Task 1: Befund (alt, nicht von Task 1): halter_werkzeug_bew Bogen-Teil FAILED – Bogen zieht seit 13.10. mit Bow_*_TakeUp, Prüfung erwartet AS_Equip_BH-To-2H und zieh_montage filtert auf „quip“. Schwert-Teil grün. Für Gesamtprüfung vormerken.
Task 1: complete (commits 1258e46de..dd782f5b4, tests: halterung_pruefen OK; halter_belegung_bew, halter_doppelt_bew, halter_rechts_bew PASSED; halter_werkzeug_bew Schwert-Teil ok, Bogen-Teil alt-rot)
Task 2: Ruling: Kanal StateSlot (Vorlage Attack_Common_A1 wie Faust) statt DefaultSlot aus dem Plan — so laufen alle Paket-Hiebe heute — Kosten: Kanalwechsel per Regex.
Task 2: Ruling: Kopien werden vor dem Markieren komplett geleert — sie erbten Waffen-Kombo-Marken (2. TraceDamage, ContinueAttack) — Kosten: Schritt-Töne in den Hieb-Kopien fehlen.
Task 2: Ruling: Wood-Chopping_Start ohne Treffer (nur Zugreifen), Loop 1 Treffer je Zyklus (0,23 s), Mining_Loop 1 Treffer (1,2 s) — Handtest zeigt, ob Start schon hackt.
Task 2: offen für Task 3: Tool_*_Hit-Zeilen (ESRPG ToolHitAnims) springen nach Treffer in Jess – mit der Weiche umstellen.
Task 2: complete (commits a606bdb74..a4fc54657, tests: werkzeug_setup.py pruefen → OK 17 Zeilen)
Task 3: Ruling: Weiche vor TryToolInteraction (ESRPG-Weg für Werkzeuge) statt ItemMainInteraction — dort entscheidet ESRPG Werkzeug vs. Waffe; Halten (Continuable, alle 0,25 s) kommt so gratis — Kosten: keine.
Task 3: Ruling: CheckToolHitAnimation ist ein Ereignis (nicht vorschaltbar) -> ToolHitAnims der Figur ohne Hatchet/Pickaxe/Stone — Scharfer Stein verliert seine Jess-Treffer-Folge bis zu seiner Runde — Kosten: optisch beim Scharfen Stein.
Task 3: Ruling: Fremd-Abnutzung = zweiter TryToChangeItemDurability im Hieb-Haken, Ziel per eigenem Strahl (ESRPG LocalHit ist funktionslokal) — Faktor 2 statt 1,5 — Kosten: wirkt auch bei knappem Fehlschlag am falschen Rohstoff.
Task 3: Ruling: Sprint-Abbremsen und Wasser-Sperre nicht im Play geprüft (Prüf-Aufbau fehlt), Sperre über IsSwimming im Hieb gebaut — Handtest-Seite deckt beides ab.
Task 3: Befund: Test-Fehler gefunden und behoben – Rollen-Probe erkannte Werkzeug-Animation nicht (suchte "Werkzeug" im Namen) und klickte im selben Bild wie die Rolle.
Task 3: complete (commits a4fc54657..1d48e4bc5, tests: werkzeug_hieb_bew, werkzeug_hoehe_bew, werkzeug_fremd_bew, werkzeug_gegner_bew, faust_kombo_bew, kombo_bew → alle PASSED)
Task 4: Ruling: Halten über ESRPGs Continue (alle 0,25 s) + gemessene Haltedauer > 0,3 s statt eigenem 0,25-s-Zeitgeber — Klick-Hiebe bleiben sofort — Kosten: erster Hieb beim Halten ist immer ein Einzelhieb.
Task 4: Ruling: Hacken-Haltung als Oberkörper-Montage (Kanal UpperBody) statt ABP-Umbau — kein abp_bauen nötig — Kosten: Haltung erst nach Ende der Hieb-Montage.
Task 4: Befunde: Bewegungsart-Wechsel (Landen) setzt ESRPG-Halten zurück (Prüf-Aufbau: erst landen); Hieb-Wurzelschritt zählte als Loslaufen (jetzt nur ohne Hieb, waagerecht); Wechsel-Erkennung über Schnellleisten-Platz unzuverlässig -> Hand-Objekt.
Task 4: STAND 16.10. nachts (Monitor aus -> keine Play-Läufe, Regel Bluescreen 10.10.): hacke_halten_bew PASSED; hacke_haltung_bew nach/spät grün, Loslaufen-Prüfung umgestellt auf walk_on (offen); werkzeug_halten_bew/werkzeug_wechsel_bew: Beil-Schleife nach dem Zugreifen umgebaut (Loop erst bei freiem Kanal), offen. NICHT complete.
Task 5: Ruling: Holz-/Stein-Ton nicht neu – ESRPG spielt je Oberfläche (DT_Items Sounds Impact_*); Späne/Splitter = ESRPG-Rohstoff-Effekte (Handtest) — Kosten: falls ESRPG keine Späne hat, Effekt nachrüsten.
Task 5: Ruling: Gegner-Treffer (B10) über vorhandene Faust-Wege: Kamera-Stoß kommt schon über GetBaseDamage/AshSchadenMal; Blut/Richtungsreaktion/Rückstoß bei Werkzeug-Treffern im Play prüfen (evtl. nur Faust-Rollen) — offen.
Task 5: STAND 16.10. nachts: gebaut (rueckmeldung, WzFunken Multicast, WerkzeugStoss 0,6), werkzeug_fx_bew geschrieben, NICHT gelaufen. NICHT complete.
PAUSE 16.10. nachts: S7even neuer Auftrag (Sichtungskarten Holz + Stein/Erz im Lager). Weiter hier mit: Monitor an -> offene Play-Prüfungen (werkzeug_halten_bew, werkzeug_wechsel_bew, hacke_haltung_bew, werkzeug_fx_bew), dann Task 6, 7, 8.
Task 4: Ruling: Hand-Wechsel während der Schleife sperrt ESRPG (BlockUsedSlot in den Werkzeug-Marken) – Schleife läuft weiter, Schwert kommt nach dem Loslassen; Review-Focus 1 daran angepasst — Kosten: kein sofortiges Abbrechen per Schnellleiste.
Task 4: complete (commits 1d48e4bc5..e21e673c6, tests: werkzeug_halten_bew, hacke_halten_bew, werkzeug_wechsel_bew, hacke_haltung_bew, werkzeug_hieb_bew → PASSED)
Task 5: Befund: alte Effekt-Prüfung maß falsch (active_shakes/Emitter-Actor) – jetzt Kamera-Versatz + WorldSettings-Partikel wie k_stoss_probe.
Task 5: complete (tests: werkzeug_fx_bew → PASSED, Stoß 6 cm Eiche+Kupfer, Funken nur Kupfer; Gegner-Blut/Reaktion bleibt Handtest)
Task 6: Ruling: kein eigener Greif-Code in AC_AshWerkzeug – AC_AshHolster Art 3 (Fackel-Weg: Hüft-Zieh-Montage, nie am Körper) für Beil/Hacke; Mesh-Sichtbarkeit/Griff-Zeit übernimmt die Halterung — Kosten: keine.
Task 6: complete (commits e21e673c6..716ef4e1e, tests: werkzeug_ziehen_bew, halter_belegung_bew → PASSED, halterung_pruefen OK)
Task 7: Ruling: Kadaver-Öffnen-Knoten (Interface-Nachricht) lässt sich per DSL nicht neu anlegen -> alte HandleTryInteract bleibt (füllt+öffnet), AshHaeutenEingabe davor im Ereignis-Graphen, HasRequiredTool = „gehäutet“ — Kosten: Logik auf zwei Funktionen verteilt.
Task 7: Ruling: Messer-Tags NICHT geändert – ArtVon erkennt Messer über Ash.Tool.Knife, Stance.Stone läuft als einhändig — Kosten: keine (messer_stich_bew grün).
Task 7: Ruling: Messer in der Hand = festes Bauteil AshHaeutenMesser an der Figur (Laufzeit-Bauteile kann der DSL nicht); bessere Messer = mehr Beute NICHT gebaut -> Ressourcen-Kapitel (Beute-Balance) — Kosten: alle Messer gleiche Beute.
Task 7: Ruling: Schnitt-Ton provisorisch ESRPG SC_Impact_Flesh leise (kein echter Schneide-Ton vorhanden) — Handtest.
Task 7: Befund: Fertig erst 0,3 s vor Animationsende (im Ausblenden ist der Kanal frei -> galt als Abbruch).
Task 7: complete (commits 716ef4e1e..92dc197e9, tests: haeuten_bew, messer_stich_bew → PASSED)
Final: fixed Critical 1 unsaved BP_AshCarcass/BP_AshPlayerCharacter — saved + haeuten_bew PASSED, 05390f0c6
Final: fixed Important 2 (Hieb ohne Ausdauer) — werkzeug_hieb_bew Schritt ohne_ausdauer RED→GREEN, Werkzeug-Paket 16/16 PASSED (b3336f931)
Final: fixed Important 5 (Hacken-Haltung über Waffe) — hacke_wechsel_bew RED→GREEN, 16/16 PASSED (b3336f931)
Final: Ruling: Important 3 (Treffer bricht Häuten nicht ab) und 4B (Tod beim Häuten gibt Beute) im Play NICHT nachstellbar – andere Montage und Tod brechen ab, keine Beute (haeuten_bew erweitert, grün) — Kosten: falls ESRPG-Reaktionen anders laufen, zeigt es der Koop-/Freundes-Test.
Final: Ruling: Important 4A (Häuter trennt sich -> Kadaver bleibt gesperrt) mit einem Spieler nicht prüfbar, nicht gebaut — Kosten: Kadaver bis Verschwinden (30 min) gesperrt; im Freundes-Test prüfen.
Final: minor (deferred): Messer beim Häuten liegt über einer Waffe in der Hand (Hand-Gegenstand nicht ausgeblendet)
Final: minor (deferred): Häuten-Messer immer Grundmesser statt bestes Messer im Inventar
Final: minor (deferred): AshHatMesser zählt kaputte Messer / jeden Namen mit Knife
Final: minor (deferred): WirdGehaeutet/HaeutenFertigFlag nicht repliziert – Kadaver-Text beim Mitspieler evtl. falsch
Final: minor (deferred): HaeutenDauer ignoriert PlayRate der Zeile
Final: minor (deferred): Funken/Messer-Multicast nur mit einem Spieler geprüft (Koop offen)
Final: minor (deferred): Bogen-Teil von halter_werkzeug_bew alt-rot (nicht aus diesem Plan)
Task 8: complete (Gesamtprüfung opus, Critical 1 + Important 2/5 behoben, Handtest-Seite 9QQ1uR5Y7h6btXQtmgnrC1, Anleitung §45)

## Nachtrag 16.10. nachmittags – Griffe, Stiele, linke Hand, Handtest

### Gebaut
- Griffe selbst eingestellt: Sockel am Körper (Knochen `hand_r`), Werkzeug `Tools/archiv-altes-ash/griff_sockel.py` (`anlegen`, `liste`, `uebernehmen`, `zusammenlegen`, `links`, `links_stiel`, `haeuten_anlegen`). Commits fde7f92a0, a06c1ca82, 47c672962, b0554236b.
- Halten-Griff: eigene Sockel für die beidhändigen Schleifen, das Bauteil schaltet beim Halten um (GriffOptik). a06c1ca82.
- Gleich lange Stiele: alle Beile 83 cm, alle Spitzhacken 88 cm mit 1,25-fach dickerem Stiel, der Kopf bleibt (`Tools/archiv-altes-ash/werkzeug_stiele.py`). Kupfer-, Eisen- und Stahlmesser haben einen 0,6-fach dünneren Griff (`messer_griff`). c8c87e3c3, 51165f3d9, 65b6074cb.
- Namen englisch: `AshGrip_Hatchet` / `_Hold`, `AshGrip_Pickaxe` / `_Hold`, `AshGrip_Knife` (Kupfer, Eisen, Stahl), `AshGrip_StoneKnife`, `AshGrip_Skinning`, `AshLeftHand_*`, Modelle `SM_Ash<Werkzeug>_Handle`. 9516d567d.
- Linke Hand am Stiel: zweite Two-Bone-IK `hand_l` in `ABP_AshFigur`, gesteuert von `AC_AshWerkzeug.LinksOptik`. Sie greift nur in der Zweihand-Halte-Pose der Spitzhacke und in den Halten-Schleifen, nicht bei Hieben. 796f3ac87, ed695cdcd, b3e59a967.
- Halten-Schleife sperrt Laufen und Drehen (`SperreOptik`), auch während eines Werkzeug-Hiebs. Loslaufen bricht die End-Animation ab. 7c1bd5b6d, c178355a1.
- Häuten: Messer erscheint und verschwindet an den Marken `AN_AshKnifeShow` / `AN_AshKnifeHide`, von S7even platziert, dazu eigener Griff `AshGrip_Skinning`. 0214f2876, 1b492c03b.
- Bodenmodelle und Test-Tisch zeigen die neuen Stiel- und Griff-Modelle (`apply_meshes.py --nur-drop`).
- Handtest-Nachbesserung: Klick = Hieb beim Loslassen, Halten = gleich die Schleife; Blick nach unten oder auf dem Stumpf/Stein stehen = tiefer Hieb (`IstRohstoff`); Ausweichen bricht Werkzeug-Hiebe sofort ab (`add_dodge.mjs` WZHAND); Kamera-Stoß 0,8. ebbba2373, 22bc24329, a30950a19.
- Tiefer Hieb trifft niedrige Ziele: eigene Treffer-Marke `AN_AshToolTrace` in allen Werkzeug-Animationen; beim tiefen Hieb fliegt ESRPGs Schlag-Kasten ab 50 cm unter der Kapselmitte schräg nach unten. 3efc146bd, 92ddc68ca.
- Prüfseite um Gruppe „Neu am 16.10.“ erweitert, Handtest ausgewertet (alle Punkte passen nach der Nachbesserung). Alles bis 92ddc68ca gepusht.

### Entscheidungen (S7even)
- Nur zwei Griff-Sockel je Werkzeugart (normal + Halten), weil die Stiele jetzt gleich lang sind.
- Feineinstellung der linken Hand erst nach dem Slice.
- In der Abbau-Schleife bleibt die linke Hand fest am Stiel (kein Rutschen wie in der Original-Animation).
- Sockel- und Modellnamen der Werkzeuge englisch.

### Gelernt / Fehler
- Ein voller Lauf von `add_dodge.mjs` baut den Ereignis-Graphen neu und verliert dabei „Run on Server“. Nur mit `--only <Funktionen>` laufen lassen, sonst danach `ash_rpc.mjs` für alle Server-Ereignisse.
- ESRPGs `TraceDealDamage` ist ein Ereignis ohne Rückgabe und lässt sich nicht vorschalten; ein leeres Override-Ereignis hätte alle Treffer abgeschaltet (sofort entfernt). Lösung über eigene Marke.
- Werkzeug-Hiebe setzen bei ESRPG `UpperBody`, nicht `IsAttacking`.
- Ein Schreib-Skript auf eine CSV mit `csv.DictWriter` hatte `ash_meshes.csv` abgeschnitten (sofort aus HEAD zurückgeholt). Zeilenweise ändern.
- Persona-Vorschau-Modelle lassen sich per Python nicht anhängen, das macht S7even selbst.

### Offen
- Linke Hand fein einstellen (nach dem Slice): Sockel `AshLeftHand_*` schieben oder die Hand per Control Rig in der Animation setzen, danach `griff_sockel.py links --neu`.
- Koop mit zwei Spielern: Bewegungssperre, Häute-Marken und tiefer Treffer nicht im Zwei-Fenster-Test geprüft.
- Liegende Stämme mit dem tiefen Hieb: prüft der Ressourcen-Chat in „Bäume fällen“.
