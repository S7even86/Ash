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
| 3 | Tier-Packs | Eigene Dateien von Holzstall und Zucht committen | nein | läuft |
| 4 | Online-Test | STAND nachziehen, eigene Dateien committen, Zunahme auf 6.673 Warnungen im Packlauf aus dem Protokoll klären | nein | wartet |
| 5 | Bauen (Abzweig) | `check_hausteile.py setzen` und `decke` auf freien Ort umstellen, einzeln wiederholen, eigene Dateien committen | ja | wartet |
| 6 | Video-Analyse | STAND von 13 erledigten Altlasten räumen; Rezeptliste `crafting-stationen-rezepte.md` neu erzeugen; Filter in `ressourcen_sichtung_packs.json`; veraltete Prüfskripte nachziehen | nein | wartet |
| 7 | Online-Test | Rote Flugspur in `BP_AshPfeil` abschalten; Geh-Taste im Koop (`check_bogen.py koop_gehen`) | ja | wartet |
| 8 | Tier-Packs | Englische Texte der Stationen aus Kapitel 16; Text „SKY MATERIAL“ am Bogen-Modell prüfen | ja | wartet |
| 9 | Bauen (Abzweig) | Rote Prüfungen auf Deutsch einzeln wiederholen; rote Altprüfungen `check_combat`, `check_bandits`, `check_item_bps` klären | ja | wartet |
| 10 | Bugs | `docs/STAND.md` und diese Liste committen, Bericht an S7even | nein | wartet |

## Vertretung
Hängt ein Chat oder meldet er sich zwei Prüfer-Runden lang nicht, übernimmt der nächste Freie.
Ohne Editor: Video-Analyse, Bauen, Tier-Packs, Online-Test. Mit Editor: Bauen, Tier-Packs, Online-Test. Zuletzt Bugs.

## Wartet auf S7even (kein Chat fängt das an)
- Handtests: Einrasten und Vorschau, Bauteile, Tiere (Punkte 16 und 18, Dachfarbe), Stationen.
- Nachtest Paket `H:/AshBuild/TestV2/Windows/Ash.exe` (Kisten, Stationen, Holz), danach Test mit dem Freund. Erst danach: Kistenfehler weiter, Startkarten zurück auf `L_AshValley`.
- Tier-Packs: Beutel beim Abriss? Erzeugnis bei vollem Stall-Behälter warten lassen? Löschen von altem Stall-Modell, Materialien und Zaunresten?
- `BP_Building_Roof`: ungespeicherter Stand, Autosaves in `Ash/Saved/Vor_Verschmelzen_0111`.
- Bauvorschau: Schatten und Rückseite, erst nach dem Handtest.
- Binärdateien mit gemischten fremden Änderungen: `AC_AshKampf`, `WBP_AshHUD`, `AC_AshHolster`, `DT_AshAnimations_Player`, `BS_Ash_Sword_Combat`, `BP_AshPlayerCharacter` und `_F`, `MI_Body_Baked`, `MI_AshBody_Base`, `ST_Ash_UI`, `L_AshTests_V2`, die sieben Blueprints vom 31.10.: Darf alles zusammen committet werden?
- Schrift Roboto in Tooltips und Hauptmenü (Dateien fremd geändert), Archiv-Umzug (Umfang steht nirgends), Symbole für Beeren, Pilze, Harz, Kräuter (Modellwahl).
- Unklar, ob noch gewollt: Punkte unter C im Bericht des Video-Chats, unter anderem Free100Animations, Animal Pack Ultra, Zucken beim ersten Ausrüsten, nasse Kleidung.
