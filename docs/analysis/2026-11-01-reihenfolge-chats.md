# Reihenfolge der Chats (01.11., Auftrag S7even)

S7even: Alles wird nacheinander abgearbeitet. Kommt einer nicht weiter, übernimmt der nächste Freie. Ein Prüfer schaut, dass immer jemand arbeitet. Einteilung und Prüfer: Chat „Bugs“. Diese Liste führt nur „Bugs“.

## Regeln
- Es arbeitet immer nur der Chat, der gerade dran ist. Der Editor gehört nur ihm.
- Fertig, Hänger oder Frage an S7even: sofort an „Bugs“ melden. „Bugs“ gibt den nächsten Slot frei.
- Committet wird lokal, nur eigene Dateien, kein Push. Dateien mit fremden Änderungen bleiben liegen und werden an „Bugs“ gemeldet.
- Nichts löschen und nichts entscheiden, was auf S7even wartet.
- Play-Prüfungen nur einzeln, keine Ketten (Bluescreen-Gefahr bei aus­geschaltetem Bildschirm).
- Kein neues Bau-Kapitel: Es wird nur Offenes abgearbeitet.

## Slots
| Slot | Chat | Aufgabe | Editor | Stand |
|---|---|---|---|---|
| 1 | Video-Analyse | Eigenes committen, Abschluss-Routine, danach offene Punkte ohne Besitzer aus STAND sammeln | nein | fertig (fdf4f334e) |
| 2 | Bugs | Eigene Dateien der Fehlerliste committen; `AC_AshKampf` und `WBP_AshHUD` bleiben liegen (fremde Änderungen) | nein | fertig |
| 3 | Tier-Packs | Eigene Dateien von Holzstall und Zucht committen | nein | fertig (bd50be139) |
| 4 | Online-Test | STAND nachziehen, eigene Dateien committen, Zunahme auf 6.673 Warnungen im Packlauf aus dem Protokoll klären | nein | fertig (a9e65f12e) |
| 5 | Bauen (Abzweig) | `check_hausteile.py setzen` und `decke` auf freien Ort umstellen, einzeln wiederholen, eigene Dateien committen | ja | fertig (2d14a0f5b) |
| 5b | Bauen (Abzweig) | Zwei Rückschritte aus `fc225870e` beheben: Säulenfeld oben auf 272, `Roof` von den Dachenden nehmen, je ein Fall in `einrasten`; Dach-Traufe durch obere Wand bleibt als Sichtfehler | ja | fertig (89392f441) |
| 6 | Video-Analyse | STAND von 13 erledigten Altlasten räumen; Rezeptliste `crafting-stationen-rezepte.md` neu erzeugen; Filter in `ressourcen_sichtung_packs.json`; veraltete Prüfskripte nachziehen | nein | fertig (e4add18eb) |
| 7 | Online-Test | Rote Flugspur in `BP_AshPfeil` abschalten; Geh-Taste im Koop (`check_bogen.py koop_gehen`); klären, ob das Paket SM6 baut und `M_AshFaceBaked`/`M_AshSkinBaked` (SM5-Fehler) den Freund betreffen | ja | fertig (ea4ba4bcc) |
| 8 | Tier-Packs | Englische Texte der Stationen aus Kapitel 16; Text „SKY MATERIAL“ am Bogen-Modell prüfen | ja | fertig (dd472905a), Schriftzug nicht gefunden |
| 9 | Bauen (Abzweig) | Rote Prüfungen auf Deutsch einzeln wiederholen; rote Altprüfungen `check_combat`, `check_bandits`, `check_item_bps` klären; `check_fp_holdpose` und `check_building_meshes` erstmals laufen lassen, dabei frisch gebauten Trog ansehen (zeigte `_Full`, obwohl leer) | ja | fertig (a5fbf5109) |
| 9b | Tier-Packs | 30 Kleidungstexte aus `offen.csv` ins Englische | ja | fertig (0179f2fba) |
| 9c | Online-Test | Bogenschütze: Pfeil fliegt nicht; Bandit flieht bei 20–25 % Leben nicht (`AC_AshBandit` `FleeTick`, `WehrlosPruefen`) | ja | fertig (592b1f30d), `AC_AshBandit` uncommittet |
| 9d | Bauen (Abzweig) | Inventar-Überlappung in 16:9 messen und nur bei echtem Fehler beheben; Warnungen beim Play-Start; veraltete Prüfskripte `check_item_bps`, `check_combat`, `check_menus`, `check_windows`, `check_fp_holdpose`, `check_building_meshes` nachziehen | ja | fertig (e4eb4e789), `check_combat` und `check_windows` rot mit echtem Grund; versehentlich gespeichert 09:49 (Unfallstand gesichert in `Ash/Saved/VendorBackup/2026-11-01-unfall/`) |
| 9e | Tier-Packs | Übrige 378 Texte in `offen.csv`: sichten, ins Englische, was wirklich im Spiel erscheint | nein | fertig ohne Änderung: 375 sind schon englisch und nur ohne Deutsch, 3 sind Stil-Probe |
| 9f | Online-Test (Vertretung, Tier-Packs offline) | Nur prüfen, nicht ändern: Erscheinen ESRPG-Ladebildschirm mit Werbung und Demo-Quests noch im Spiel? | ja | fertig: laut Code nicht, im Bild nicht gesehen |
| 9g | Online-Test | `AC_AshBogen.BgSehneHand`: liest nach dem Wegstecken `UsableItemActor` eines entfernten Gegenstands, rund 80 Fehler in 1,7 s, alt seit mindestens 29.10. | ja | fertig (e2b81fb4d), `AC_AshBogen` uncommittet |
| 10 | Bugs | `docs/STAND.md` und diese Liste committen, Bericht an S7even | nein | fertig |

## Runde 2 (Antworten von S7even, [Seite](https://claude.ai/artifact/NaaZKJf2DAk6KQDVtP8Dv2))
Diese Antworten gehen der Liste „Wartet auf S7even“ unten vor. Noch unbeantwortet: Tempo mit Bogen beim Gehen, Seitrolle 413 oder 300 cm. Testpaket: erst auf Zuruf. Erzeugnis bei vollem Behälter geht weiter verloren.

| Slot | Chat | Aufgabe | Editor | Stand |
|---|---|---|---|---|
| 11 | Bugs | Drei Dateien zurückspielen, Absicherung neu, Weiche `GetSelectedItem`; danach gemischte Binärdateien committen und pushen | ja | wartet auf Neustart des Editors |
| 12 | Tier-Packs | Inhalt von Stall und Truhe fällt beim Abriss als Beutel; neuer Trog startet leer; alte Stall-Teile löschen (vorher `git ls-files`); Tiere: Lebensbalken klein und nur bei Treffer oder Zielaufschaltung (siehe unten); Testkarte mitziehen | ja | wartet |
| 13 | Bauen (Abzweig) | Inventar schmaler als 16:10 beheben; Dach-Autosave mit dem jetzigen Stand vergleichen; Roboto auf Ash-Schrift | ja | wartet |
| 14 | Online-Test | Schriftzeichen am Legendenbogen entfernen; `BtnDiscord` auf den Discord-Link von S7even (Adresse fehlt noch) | ja | wartet |
| 15 | Video-Analyse | Abgeschlossene Kapitel ins Archiv; Auswahlseite Symbole; neue Seite zu den Punkten des Video-Berichts | nein | wartet |

**Lebensbalken der Tiere (Meldung S7even, Bild: Ziege 70 / 70, Ziegenbock 90 / 90 groß und auf Entfernung):**
- Größe: `setup_hud.py` setzt `WBP_AshWorldCharacterState` nur an `BP_AshEnemy_Bandit_Base`, die Tiere behalten vermutlich die große ESRPG-Leiste mit Zahl. Im Editor noch nicht nachgesehen, beim Wolf ebenfalls prüfen.
- Aufploppen: Vermutung, nicht gemessen. `AC_AshLockOn.UpdateBarsLocal` merkt sich das Leben beim ersten Sehen und wertet jedes Sinken als Treffer. Fällt das Leben beim Start vom Grundwert auf den Tabellenwert, wäre der Balken 5 s sichtbar, ohne dass jemand getroffen hat. Zuerst messen.

## Vertretung
Hängt ein Chat oder meldet er sich zwei Prüfer-Runden lang nicht, übernimmt der nächste Freie.
Ohne Editor: Video-Analyse, Bauen, Tier-Packs, Online-Test. Mit Editor: Bauen, Tier-Packs, Online-Test. Zuletzt Bugs.

## Wartet auf S7even (kein Chat fängt das an)
- Handtests: Einrasten und Vorschau, Bauteile, Tiere (Punkte 16 und 18, Dachfarbe), Stationen.
- Nachtest Paket `H:/AshBuild/TestV2/Windows/Ash.exe` (Kisten, Stationen, Holz), danach Test mit dem Freund. Erst danach: Kistenfehler weiter, Startkarten zurück auf `L_AshValley`.
- Tier-Packs: Beutel beim Abriss? Erzeugnis bei vollem Stall-Behälter warten lassen? Löschen von altem Stall-Modell, Materialien und Zaunresten?
- `BP_Building_Roof`: ungespeicherter Stand, Autosaves in `Ash/Saved/Vor_Verschmelzen_0111`.
- Bauvorschau: Schatten und Rückseite, erst nach dem Handtest.
- Legendenbogen: Textur trägt kleine chinesische Schriftzeichen (Sketchfab `bow_arrow`), behalten oder ändern? „SKY MATERIAL“ im Spiel ansehen, in den Dateien nicht gefunden.
- Trog: ESRPG füllt ihn beim Bau (Schwein 5 Rüben, Huhn 100 Mais). Soll er leer starten?
- Beim nächsten ohnehin nötigen Editor-Neustart: `BP_ContainerComponent`, `UI_HUD`, `BP_HotbarComponent` aus `Ash/Saved/VendorBackup/2026-11-01-platz/` zurück, danach Absicherung neu per Skript, dazu Weiche in `BP_HotbarComponent.GetSelectedItem` (Warnung `Items` −1, dann `check_windows` grün) und Warnung `ItemSlots` −1 aus `UI_HUD.BlockHotbarSlot`? Eilt nicht.
- Seitrolle mit Zielaufschaltung: Abstand 300 → 413 cm, offener Handtest vom 07.10., gehört zum Animations-Kapitel.
- Inventar schmaler als 16:10 (1205 × 822): Platzspalte liegt über den Werten, soll das sauber sein?
- Beim Schließen des Editors nicht speichern: Prüfungen markieren `L_AshTests_V2` als ungespeichert, liegen laut Zählung keine Reste.
- `BtnDiscord` in `UI_MainMenu` und `UI_PauseMenu`: in den Ash-Menüs sichtbar? Ungeprüft.
- Bogen in der Hand: `AshGehen` wird wahr, das Tempo bleibt aber bei 515. Gewollt?
- Im Editor als ungespeichert markiert: `BP_AshPlayerCharacter` (vom Lesen der Graphen), `AC_AshBogen` (vermutlich von der Prüfung), `L_AshTests_V2`, `BP_Ability_Launch` und `BP_Projectile_Base` (beide vom Lesen). Nicht speichern, beim Schließen entscheiden, ob fremde Arbeit darin steckt.
- Binärdateien mit gemischten fremden Änderungen: `AC_AshKampf`, `WBP_AshHUD`, `AC_AshHolster`, `DT_AshAnimations_Player`, `BS_Ash_Sword_Combat`, `BP_AshPlayerCharacter` und `_F`, `MI_Body_Baked`, `MI_AshBody_Base`, `ST_Ash_UI`, `L_AshTests_V2`, `AC_AshBandit` (fremde Änderungen vom 17.10., ohne die Datei fehlt die Flucht-Korrektur im Verlauf), `DT_BuildingObjects` (Bauzeile Holzstall zeigt im Repo noch nicht auf das neue Modell), die sieben Blueprints vom 31.10.: Darf alles zusammen committet werden?
- Schrift Roboto in Tooltips und Hauptmenü (Dateien fremd geändert), Archiv-Umzug (Umfang steht nirgends), Symbole für Beeren, Pilze, Harz, Kräuter (Modellwahl).
- Unklar, ob noch gewollt: Punkte unter C im Bericht des Video-Chats, unter anderem Free100Animations, Animal Pack Ultra, Zucken beim ersten Ausrüsten, nasse Kleidung.

## Runde 3 (Koordinator, 01.11. 17:00)
S7even hat einen Koordinator-Chat eingesetzt. Ab jetzt führt der Koordinator diese Liste; „Bugs“ ist Arbeiter für Platz 11. Fragen, Antworten und Archiv-Vorschlag: [Koordinator-Seite](docs/tests/seiten/koordinator-plan.html). Die Antworten liegen in der Speicher-Sammlung `koordinator` dieser Seite.

Spur A (Editor, nacheinander):
| Platz | Chat | Aufgabe | Wartet auf |
|---|---|---|---|
| 11 | Bugs | wie Runde 2; dazu Sammel-Commit der gemischten Binärdateien, Animationen vom 25.10. je nach Antwort F3; kein Push bis LFS-Budget (F1) | Editor zu (F2) |
| 12 | Tier-Packs | wie Runde 2; Trog nach F8, Löschungen nach F9, Lebensbalken erst messen | F8, F9 |
| 13 | Bauen (Abzweig) | wie Runde 2; dazu Prüfskripte ohne Karten-Markierung | – |
| 14 | Online-Test (Abzweig) | wie Runde 2; dazu Nanite-Haken 7 Materialien, Startkarten zurück, neu packen, Kisten-Fehler | F6 (Build Tools vorhanden, Packen lief 01.11. 01:00; Vorarbeit fertig, Materialliste steht, dazu MI_Can_Build/MI_Cant_Build mit Nanite-Meldung) |
| 16 | Symbole | Nachbesserung nach F7 und Handtest; dunkle Symbole, HeadB, 52 ohne Bild | F7 |
| 17 | Stationen | Kessel, Mühlstein, Pressfass nach Entscheidung | F12, Handtest Truhen |

Spur B (ohne Editor, parallel, sofort): 15 Video-Analyse (fertig: Archiv-Umzug 227439dec, Symbol-Nachwahl und Video-Punkte als Seiten; STAND Zeile 15 noch alt, macht die STAND-Pflege), 18 Musik (Hörseite), 19 Symbole (Wartestelle render_icons.py, fertig d9aee3a54, im Editor ungetestet), 20 Koordinator-Nebensitzung „Projekt aktualisieren“, 21 Stationen (fertig: Tools/stationen_rezepte_vorbereitet.py, 8 Rezepte, nichts eingespielt).

Antworten S7even (01.11. 18:00, Seite Sammlung `koordinator`): F1 warten (kein Push), F2 Editor zu, F3 Animationen committen, F5 413 bleibt, F7 erledigt, F8 Trog leer, F9 alles löschen, F10 Notiz „alte Karte kann weg, wir nehmen die V2“, F11 Handtest-Reihenfolge ja, F12 später, F13 Läden mit E öffnen/schließen. Offen: F4 Bogen-Tempo, F6 Discord-Link, F14 Wahl-Seiten. Archiv: nur Einzel-Urteile; A24 PC-Leistung und A25 Fragen archiviert.
Neue Plätze Spur A: 22 Bauen (Abzweig): alte Testkarte L_AshTests entfernen (erst Abhängigkeitsliste an den Koordinator). 23 Bauen (Ursprung): Fensterläden mit E öffnen und schließen statt Automatik. Platz 11 fertig 18:25 (9bbc6e2f0 Platz −1, 1e4027e19 Animationen 25.10. 2.564 Dateien, ce70f1499 Sammel-Commit 114 Dateien, f47b70d3a STAND; check_windows grün; BP_Building_BaseObject mitgenommen, Herkunft unbelegt). Platz 12 fertig 18:50 (5227a463d: Beutel beim Abriss, kleine Tier-Leiste, Start-Abfall behoben, Trog war leer). Löschen von SM_AshStall_Holz, MI_AshStallHolz_*, Fass, 3 Zaunresten NICHT ausgeführt: Sicherheitsprüfung des Chats sperrt, Sicherung in Ash/Saved/VendorBackup/2026-11-01-loeschung/, keine Verweise; S7even löscht selbst oder gibt es im Chat frei. Platz 13 fertig 19:10 (14b838463 Inventar: UI-Regel Scale To Fit, UI wird schmaler als 16:9 kleiner; c85560a31/11764e967 Roboto raus; 7d5fb34f7 zehn Prüfskripte nehmen Objekte per Rückgängig zurück; check_combat grün auf 413; check_combat_anims.py gelöscht 079a84cf8). Platz 22 läuft (Vorarbeit cfd06edc1: Tor lädt V2, 5 Skripte umgestellt; F15 Skripte weg, F16 Karte sofort weg; dazu editor_restart.sh Zeile 25 Autosave-Leerung entfernen).
Platz 22 fertig 19:40 (8624cc3d2 L_AshTests gelöscht, 42f699443 20 Einmal-Skripte gelöscht, Rückweg Git und Ash/Saved/VendorBackup/2026-11-01-alte-karte/; 0 Verweise in 67.794 Dateien; Autosave-Zeile aus editor_restart.sh raus, nach Absturz fragt der Editor jetzt „Restore Packages“; 10 Seiten und Unterlagen auf V2). Platz 14 freigegeben 19:40. Fragen F18–F20 (Handtest-Punkte mit alter Karte) auf der Seite.
Reste ohne Besitzer (für Platz 24 oder Bugs): check_werkbereich.py alte Raum-Koordinaten; check_test_tisch grün mit 0 Gegenständen; testkarte_v2/teich.py KeyError b; Plan farming Zeilen 54/61 und Plan himmel-wetter Zeile 114 nennen die alte Karte.
F18 = Wald malen: Platz 25 Testkarten-Chat (Map Upgrade): Mischwald als fällbare Foliage auf V2 für Bäume-fällen 6.1/6.6, Editor nach Platz 14.
Antworten 20:00 (im Chat per Knopf): F19 Schmiede Punkt 5 streichen, F20 Essen G4 auf BP_AshTrog umschreiben (beides Bauen-Abzweig ohne Editor), F4 keine Präferenz (515 bleibt), F6 Discord-Link liefert der Chat „Discord Server mit professionellen Funktionen“ (local_e45d3237) an den Koordinator.
F6 erledigt 20:15: Discord-Link https://discord.gg/da2UfGsZff an Platz 14. Discord-Chat (local_e45d3237) fertig, nur Handgriffe für S7even offen (Server-Bild, Rollen, Carl-bot, 2FA), kann archiviert werden.
Platz 14 Zwischenstand 21:25: Discord-Link eingebaut (6e10c5c2e), Knopf in den Ash-Menüs unsichtbar (MenuBorder eingeklappt); Nanite an 4 Modellen aus; Legendenbogen ohne Schriftzeichen; check_bogen pfeile grün. Editor vom Koordinator per quit_editor ohne Speichern beendet (Auftrag S7even, 11 Pakete nur Lese-Markierungen), Packen läuft an; Startkarten erst nach dem Packen zurück.
Platz 14 Zwischenstand 22:35: Discord-Eintrag unter „Einstellungen“ in Haupt- und Pausenmenü fertig und geprüft (8b0c2c2d5). Editor zu, zweites Packen läuft, damit das Paket für den Freund den Eintrag hat; danach Kistentest im Paket, dann Editor-Neustart und Startkarten zurück. Platz 25 wartet auf die Freigabe von Platz 14.
Platz 14 fertig 23:05 (8b0c2c2d5, 530336721): Paket H:/AshBuild/TestV2/Windows neu mit Discord-Eintrag, 0 Fehler; Startkarten wieder L_AshValley (vor dem nächsten Packen zurück auf L_AshTests_V2); Kistenfehler im Paket nicht aufgetreten, Ursache offen, Nachtest S7even; neu: zwei Ensure-Meldungen beim Laden im Paket-Protokoll, ungeklärt. Editor 23:05 an Tier-Packs (Löschen F9 im Editor, S7even 22:45 freigegeben), danach Platz 25.
Video-Analyse (local_504f4ee6) 23:10: Platz 15 fertig (7fa12112b), Chat von S7even aus der Reihenfolge genommen, bekommt keine Plätze mehr. Reste aus Platz 15 in STAND.
Tier-Packs 23:15: Löschen F9 von der Sicherheitsprüfung des Chats erneut abgelehnt, nichts gelöscht, nichts zu committen; Prüfung davor: keine Verweise, keine Umleitungen. Löschen bleibt Handgriff für S7even (selbst im Editor oder Freigabe im Tier-Packs-Chat), kein anderer Chat bekommt es. Editor 23:15 an Platz 25.
23:25: S7even hat SM_AshStall_Holz und 4× MI_AshStallHolz_* selbst im Editor gelöscht, Tier-Packs committet (140bc208b). Offen: SM_AshWaterStorage_Fass (Inhaltsbrowser) und drei Zaunreste V2_Zaun_rohstoffe_81/_87/_88 (Outliner L_AshTests_V2), macht S7even von Hand; Karte speichert und committet Platz 25 mit.
23:40: S7even meldet Fass und Zaunreste gelöscht; Fass auf der Platte bestätigt weg (_001 und _Haut bleiben, in Gebrauch). Nachprüfung der Zaunreste durch Tier-Packs nach Freigabe des Editors durch Platz 25.
Platz 25 fertig 23:50 (21d9b1546 + Karten-Commit): Mischwald als Foliage in Hof 4 Rohstoffe, Schild „Gemalter Mischwald (Foliage)“, Prüfpunkt V2_rohstoffe_Wald_P, 30 Instanzen (20 Bäume), check_wald.py grün, 40–45 Bilder/s; Handtest 6.1/6.6 wartet auf S7even; umzug.json unverändert. Editor 23:50 an Tier-Packs (Nachprüfung), danach Platz 23 Bauen (Fensterläden mit E), weil 16 (F14) und 17 (F12) auf S7even warten.
Tier-Packs 00:00: Nachprüfung Löschen F9 grün (Zaunreste, Fass, Stall-Modell, 4 Materialien weg, keine Umleitungen), Karte sauber (Zaunreste schon im Speichern 23:09 von Platz 25 enthalten), STAND-Zeile geschlossen. F9 abgeschlossen. Editor 00:00 an Bauen (Platz 23), danach Bugs (Platz 24).
00:10: Bauen angehalten, S7even macht den Handtest-Sammellauf selbst im Editor. Urteile 00:40: Seite 1 fertig (Kapitel 6 zu), Seite 2 Kapitel Ressourcen neu (Stein nicht beschädigt, verschwindet nicht), Seite 3 OK (Platz 16 nur noch F14), Seite 4 Tiere später eigenes Kapitel.
Neuer Platz 26 Testkarten-Chat (Spur A, nach 16): Funde S7even 02.11. auf V2 – Landschaft zu klein, Meer unterschiedlich hoch, Ränder enden in der Luft, Landgang aus dem Wasser kaum möglich (Volume?), nur ein Stall mit größerem Gehege, dunkel in Häusern/Stall, Zäune kreuzen/ragen in den Stall, Hof 3 ohne Weg zum Marktplatz; Bild docs/tests/bilder/2026-11-02-testkarte-v2-zaeune-weg.webp. Tier-Animation/KI → Tier-Kapitel später.
00:55: S7even bis morgen früh weg, Handtest-Lauf unterbrochen nach Seite 4 (Seiten 5 bis 9 offen). Editor geprüft (kein Play, nichts ungespeichert) und an Bauen (Platz 23) gegeben; nachts nur kleine Play-Stücke. Danach Bugs 24, Symbole 16, Testkarte 26. Offen für morgen: Bauens Frage zu den drei Handtest-Punkten aus Seite 1, F12 Stationen-Seite, Archiv-Zeilen.
Symbole 01:05: Platz 16 zweigeteilt. 16a sofort baubar (rund 20 Minuten Editor): alle Kleidung von vorn neu, Planke, Kohle, Schafgarbe, Eisenhut, Harz; Rendern im Editor noch unerprobt. 16b wartet auf S7even: fertige 3D-Modelle für die abgelehnten Rohstoffe (seine Entscheidung). Editor-Reihe: Bauen 23, Bugs 24, Symbole 16a, Testkarte 26.
01:35 Antworten S7even vom Handy: Testkarte wächst rund 100 m nach Westen, Norden, Süden mit Meer ringsum, ein Stall mit allen fünf Arten (Landschaft von Hand, vor Platz 26); Wasser: Fluss; Hof 3: beide Wege; die drei Handtest-Punkte aus Seite 1 laufen mit Platz 23; Archiv: nichts archivieren, alle Chats bleiben.
02:10 Nachtmodus (S7even schläft; Auftrag: Handtest-Seiten abarbeiten, kein Stillstand, danach Roadmap). Alle Seiten ausgelesen (STAND „Auslesen aller Seiten“): Seiten 5–9 leer; Nachbesserungen an Stationen (Abnahme p3/p7), Charakter-Creator (Haarfarbe p4), Tier-Packs (Abnahme-Wahlen fürs Tier-Kapitel), Farming (Essen-Reste W1–W3, WaterJar) – alle ohne Editor. Bugs bereitet Platz 24 vor, dazu zwei Ensure-Meldungen aus dem Paket. Neu: AGLS v2 (Downloads, S7even: „die Bewegungen sind echt gut, auch das Movement“; „Plane diesen Teil erstmal ins Detail“) – Hilfsagent des Koordinators schreibt Entwurf docs/superpowers/specs/2026-11-02-agls-nutzung-design.md und Plan docs/superpowers/plans/2026-11-02-agls-bewegung.md, ohne Editor; gilt als das eine vorbereitende Kapitel (9 Klettern). Kapitel 3 Ressourcen (Stein nicht beschädigt) wird danach vorbereitet. Editor-Reihe: Bauen 23 → Bugs 24 → Symbole 16a → Testkarte 26 (Teile ohne S7evens Landschaft: Stall/Zäune, Licht, Flussufer).
02:30: Neuer Platz 27 Alchemiestation (Chat „Alchemiestation bauen“, local_1d8bfc29, von S7even 02.11. direkt geführt; Demo-Tisch Medieval Alchemist, STAND Zeile Alchemiestation). Abgrenzung: Alchemie-Rezepte (AlchemicalCauldron_*, Liste AlchemyTable) beim Alchemie-Chat, Platz 17 Stationen ohne Kessel. Bugs 02:50: Platz 24 ohne Editor fertig (1734870ad): 25 Schreibstellen auf notify_mode NEVER, Messung im Editor folgt; check_werkbereich aus umzug.json; check_test_tisch rot bei 0; Ensure-Meldungen = Distance Field „precision loss“/„NIL matrix“ im ersten Bild nach Laden von V2, seit 28.10., harmlos (0,4 s), Vermutung Modell mit riesiger Lage oder Maßstab 0, Lese-Skript bereit. 03:10: AGLS-Vorbereitung fertig (de096db28, Entwurf + Plan, Empfehlung Weg B). Kapitel 3 Ressourcen Stein/Erz wird jetzt vom Koordinator-Hilfsagenten ohne Editor vorbereitet (Entwurf, Plan, Ursache „Stein nicht beschädigt“); gilt als neuer Platz 28, Bau-Chat morgen nach S7evens Antworten. Editor für 27 nach S7evens Ja zur Kopie nach Ash. Stationen-Abnahme p3/p7 waren Wahlen, erledigt (Puppe 35fb6c9f9, Forschungstisch raus); Figur p4 Haarfarbe schon 27.10. behoben, nur Nachtest.
Platz 23 fertig (49a3b78fd und Folge-Commit): Läden und Stall-Türen mit E, im Spiel mit zwei Spielern grün; die drei Handtest-Punkte aus Seite 1 behoben (Dachende Variante 2 gestrichen, Haare vor der Bauvorschau, Namen der Schnellleiste). Handtest wartet: Bauteile Punkte 6, 19, 20 bis 22, Tiere Punkt 16. Editor frei für Bugs (Platz 24).
Neue Plätze: 24 Bugs: check_bogen, check_weapons, check_gasp_bewegung schreiben an 21 Stellen auf Klassen-Standardwerte und markieren AC_AshBogen, BP_AshPfeil, BP_AshPlayerCharacter als ungespeichert; auf Lesen umstellen. Platz 14 zusätzlich: check_bogen.py pfeile rot (gespannt Zustand 2 statt 4, kein Pfeil im Flug), alter Fehler.

Funde des Koordinators: 2.565 Animationsdateien seit 25.10. 02:00/09:00 uncommittet (Faustkampf-Umstellung, Lager-Importe), echte Inhaltsänderungen (LFS-Zeiger in HEAD, andere Prüfsumme auf der Platte). Git-LFS-Budget erschöpft, 28 Commits nicht gepusht.

## Fragen für den Morgen (02.11.)

Gesammelt im Nachtmodus, der Koordinator stellt sie mit Knöpfen, eine je Runde.

1. Glasflasche zum Wasserholen (8 Schlucke, Essen-Reste W1): einziger Wasserbehälter ohne eigenes Modell. Knöpfe: Wikinger-Flasche (Lager-Karte Essen 760–767), Flasche aus Medieval Alchemist wie bei den Tränken, später.
2. Zauber „Nahrung erschaffen“ (Essen-Reste G7): hat kein Kapitel, Paket 10 sieht nur Heilung vor. Knöpfe: streichen, Kapitel Zauber später, jetzt einplanen.
3. Alchemiestation: Ja zur Kopie der 148 Pakete (315 MB, nur neue Dateien) nach Ash/Content/Vendor/MedievalAlchemist (Platz 27, danach 1 bis 1,5 Std. Editor am Stück, Chat ist ohne Editor fertig, e02cde4bb).
4. AGLS (Entwurf docs/superpowers/specs/2026-11-02-agls-nutzung-design.md, Plan docs/superpowers/plans/2026-11-02-agls-bewegung.md, de096db28). Empfehlung Weg B: nur Animationen ins Lager (2,7 GB, 1.626 Motion-Matching plus 288 Klettern, 16 Schwimmen, 56 Leiter), auf MetaHuman umrechnen, Kletter-Logik selbst mit Koop; AGLS-Plugins sind Einzelspieler-C++ ohne Replikation. Fragen: (a) Weg B / Weg A Plugins / erst ein Abend im AGLS-Projekt; (b) Umfang Klettern: nur bis 2 m / plus Kante greifen und hangeln / Stufe 2 nach dem Slice; (c) Schwimmen: Easy Swim bleibt / beide vergleichen / nur Einzelstücke; (d) Grundbewegung: GASP bleibt / AGLS-Treppen, Rollen, Rutschen dazu / ganzer Satz als Probe; (e) Lizenz-Beleg Patreon Jakub W: Beleg ablegen / ohne Beleg nur sichten / vor Release.
4b. Ressourcen Stein/Erz (Entwurf docs/superpowers/specs/2026-11-02-ressourcen-stein-erz-design.md, Plan docs/superpowers/plans/2026-11-02-ressourcen-stein-erz.md, 8a9f40bf3). Ursache (70 %): ESRPG-Fels = Kern plus vier Schalenstücke, Ash hat die Schalen am 04.10. entfernt, der Kern bleibt immer; Haltbarkeit sinkt, nur unsichtbar. Fragen: (1) Abbau: vier Stufen sichtbar kleiner, am Ende weg / Brocken gleich, am Ende weg / ESRPG-Art Kern bleibt; (2) danach: Schutt-Rest, nach 3 Spieltagen nach / nichts / Kern bleibt; (3) Erzarten: Kupfer und Eisen / dazu Kohle / dazu Zinn oder Gold; (4) Erz-Aussehen: eigenes Adern-Material / Everflame Mineable Rocks kaufen / Tönung lassen; (5) Kadaver nach dem Häuten: bleibt und verrottet / verschwindet / zweites Zerlegen mit Beil. Dazu Ja zu den Ordnern /Game/Ash/Items/Resources/ und …/Resources/Stein/. Aufgabe 1 im Editor 1,5 bis 2,5 Std., gesamt 14 bis 18 Std. → neuer Platz 28, Bau-Chat.
4c. Schaden (Nachschlagewerk docs/reference/schaden-werte.md, Entwurf docs/superpowers/specs/2026-11-02-schaden-eine-stelle-design.md, f20d885e0; 664 Tabellenwerte plus rund 90 in Skripten/Blueprints). Fragen: (1) Rüstung je Stoff: Staffel Leinen 10 % bis Platte 55 % / gleich lassen, nur Haltbarkeit und Kälte / Platte und Kette stark, kosten Ausdauer; (2) ESRPG-Grundwerte des Spielers in die Tabelle: ja / nein; (3) Wolf: BP_AshWolf 80/20 bleibt / Tier-Wolf 120/25 ersetzt / beide als zwei Arten; (4) ESRPG-Beutewaffen 45–52 über der Ash-Leiter 31: streichen / auf 23–25 drücken / lassen. Bau 9 bis 13 Std. → Platz 29. Ohne Entscheidung behebbar (an Bugs): drei Kleidungsstücke mit Haltbarkeit 0,4/1,6/1,0 (Gewicht und Haltbarkeit in ash_items_slice.csv vertauscht, gemeint 150/220/150).
5. Landschaft der Testkarte von Hand vergrößern (erster Editor-Schritt für dich), danach Platz 26.
6. Wölfe (Tier-Abnahme wild_1): alle Wolf-Modelle einbauen oder nur Rudelwolf, T24, T34? Gehört ins Tier-Kapitel; Tier-Packs hat die Restliste (Rotauge T107 statt T99, Krokodil T47, Critters prüfen, Stier/Eber im Bild, Hund später, Animation/KI) in STAND.
7. Skript `Tools/testkarte_v2/teich.py` löschen? Verbrauchter Umzugsschritt (40-m-Viereck, der Teich ist jetzt ein Kreis), zerstört Teile und speichert die Karte; der KeyError stoppt es vor jeder Änderung. Knöpfe: löschen, behalten.
8. Stationen-Seite F12 (nur noch Punkte 2, 3, 4 offen; 1 Kessel und 5, 6 gingen an den Alchemie-Chat, 7 Bienenwachs beantwortet), Handtest-Seiten 5 bis 9 (leer), Truhen-Seite, Essen-Reste H1, H2, T1 bis T7.
9. Dachende Variante 2: zwei Klassen (`BP_AshBuild_RoofEnd_L2`, `_R2`) und sechs Symbole von der Platte löschen? Aus dem Spiel sind sie schon, nichts verweist mehr darauf. Knöpfe: löschen, liegen lassen.
