# Interface-Skripte (Paket 13): Reihenfolge und Regeln

`WBP_AshHUD` und die Fenster entstehen nur aus **dieser Folge** von Skripten; jedes spätere hängt Funktionen an das
Ergebnis des vorigen an. Ein früheres Skript voll laufen zu lassen, schreibt Funktionen der späteren stillschweigend zurück
(z. B. `AshBuild` wird von drei Skripten geschrieben). Gesamtreview 08.10., Befund 5.

| Schritt | Editor-Python (`python Tools/ue_remote.py G:/Game/Tools/<x>.py --project Ash`) | Blueprint-DSL (`MSYS_NO_PATHCONV=1 node Tools/<x>.mjs`) | Prüfung |
|---|---|---|---|
| 1 Stil | `setup_ui_style.py` (Schriften, Pinsel, Tabellen, `BFL_AshUI`) | `add_ui_style.mjs` | `check_ui_style.py` |
| 2 HUD-Gerüst | `setup_hud_shell.py` (`BP_AshHUD`, `WBP_AshHUD`, Tasten) | `add_hud_shell.mjs` | `run_check.sh Tools/check_hud_shell.py ASH-HUDSHELL` |
| 3 HUD | `setup_hud.py` (16 HUD-Widgets, Dichte, Schnellleiste 10) | `add_hud.mjs` | `run_check.sh Tools/check_hud.py ASH-HUD` |
| 4 Fenster 1 | `setup_windows.py` (Rahmen, Inventar, Tagebuch, Karte, Herstellen) | `add_windows.mjs designer widgets bfl hud` | `run_check.sh Tools/check_windows.py ASH-WINDOWS` |
| 5 Fenster 2 | `setup_windows2.py` (Fertigkeiten, Vote, Vision, Tod, Setz-Hinweis, Hammer, Beute, Handel, Zauberbuch) | `add_windows2.mjs` (hängt nur an) | `run_check.sh Tools/check_windows2.py ASH-WINDOWS2` |
| 5b Inventar Fassung 2 (nach 5) | `setup_windows.py` (Ring-Rahmen, `WBP_AshInvFilter`, `AC_AshInventory` an der Figur, Symbole) | `add_windows.mjs enum` (einmal, Editor-Oberfläche), dann `add_windows.mjs ring` (nutzt Task-5-Teile); `node Tools/ash_rpc.mjs /Game/Ash/Items/AC_AshInventory <ServerPickReset/ServerPickInc/ServerDestroyPick>` (je einmal) | `run_check.sh Tools/check_windows.py ASH-WINDOWS` |
| 5c Herstellen Fassung 2 (nach 5b) | `setup_windows.py` (`WBP_AshRecipePanel`, Stationskasten-Funktionen, HUD-Variablen, `BFL_AshUI.ClearWidth/ClearHeight`) | `add_windows.mjs craft2` (nur die Herstellen-Widgets und die Herstellen-Funktionen von `WBP_AshHUD`; mit `ONLYFN` weiter eingrenzbar) | `run_check.sh Tools/check_windows.py ASH-WINDOWS` |
| 6 Menüs | `setup_menus.py` (Hauptmenü, Figurwahl, Ladebildschirm, Pause, Einstellungen, Koop, Slice-Ende) | `add_menus.mjs` | `run_check.sh "Tools/check_menus.py --widgets" ASH-MENUS`, am Ende `--karte` |
| 7 Tod/Grab (Paket 7e) | `setup_tod_grab.py` | `add_tod_grab.mjs anzeige` (liest die Texte aus add_windows2/add_hud/add_windows und schreibt nur WBP_AshDowned.Watch, WBP_AshDeathScreen.AshWakeTexts/Begin/Step, BFL_AshUI.GetMyGrave/GetCompassMarkers, WBP_AshMapView.Refresh) | `run_check.sh "Tools/check_tod_grab.py anzeige" ASH-TODGRAB` |

## Regeln
- Nach einem vollen Lauf der Folge 2–6 immer `add_tod_grab.mjs anzeige` wiederholen (Paket 7e).
- Nach jedem Lauf von `add_hud.mjs` `node Tools/fix_hotbar_namen.mjs`, danach `WBP_AshHUD` und `WBP_AshHotbarLabels` speichern (das Skript speichert nicht), dann `run_check.sh "Tools/check_hausteile.py leiste" ASH-HAUSTEILE`. Sonst stehen unter der Schnellleiste wieder alle Namen, `check_hud.py` merkt das nicht.
- **Nacharbeit an `WBP_AshHUD` nie mit einem vollen Lauf** von `add_hud.mjs` oder `add_windows.mjs` (Schritt `hud`), sondern
  nur mit `ONLYFN=<Funktion>,<Funktion>` (`add_windows.mjs`, `add_menus.mjs`; `add_hud.mjs` kennt es nicht, dort einzelne Funktionen per `write_graph_dsl`) – sonst sind die Funktionen der späteren Schritte weg. `FROM=<Widget>` schreibt im
  Schritt `widgets` erst ab diesem Widget.
- Muss ein voller Lauf sein (z. B. nach Datenverlust): die ganze Folge 2 → 3 → 4 → 5 → 5b → 6 wiederholen, in dieser Reihenfolge
  (Schritt 4 schreibt die Inventar-Fassung 2 mit; `ring` gehört hinter 5, weil `add_windows2.mjs --fix1` die Task-5-Funktionen anlegt).
- Play nur über `Tools/run_check.sh` und `Tools/ui_shot.py` (Play-Schloss `Ash/Saved/ash_pie.lock`, ≤ 3 Starts zu 2 Spielern
  je Editor-Sitzung, Lumen während der Prüfung aus). Kompilierfehler eines Widgets öffnen beim Play-Start einen modalen
  Dialog, der den ganzen Editor anhält – `Tools/confirm_pie_dialog.ps1` bestätigt ihn.
- Editor-Sprache muss **Englisch** bleiben (die DSL nutzt englische Knotennamen); `setup_windows2.py` stellt „en“ zurück.
- Editor-Absturz: `bash Tools/editor_restart.sh` (kein „Restore Packages“).
- Seit 08.10. gibt es zwei Knoten „Layout|SizeBox|ClearWidthOverride/ClearHeightOverride“ (SizeBox und SizeBoxComponent); die DSL nimmt den falschen. In Graphen stattdessen `(Class|BFLAshUI|ClearWidth :Box …)` bzw. `ClearHeight` (angelegt von `add_windows.mjs` bfl/craft2).
- Texte: nur Zeilen an `Tools/ash_tables/ash_ui_strings.csv` anhängen; jeder Import nimmt die ganze Tabelle.
- Bilder für S7even: `Tools/ui_shot.py <name> [--open <Fenster>] [--py "<Python>"]` → `docs/tests/bilder/interface/`.
- Handtest-Seite: `python Tools/build_interface_testpage.py` aus `docs/tests/week-13-interface-checkliste.md`, dann als
  Artifact veröffentlichen (Adresse im Ledger `.superpowers/sdd/2026-10-07-ash-interface-paket13/progress.md`).
