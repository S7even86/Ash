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
