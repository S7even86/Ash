# ESRPG-Widgets ablösen – Überlegung und Vorschlag (09.10.2026, Abend)

Auftrag S7even (09.10.): „überlege weiter, wie man die ESRPG-Widgets weg bekommt“. Grundlage: Entscheidung 0008 (Weg A),
Entscheidung 0009 (ESRPG eingefroren, rundenweise abbauen), ESRPG-Doku V4 §2.3 (BP_HUD_Game/UI_HUD), Erfahrungen vom 09.10.
Dies ist ein Vorschlag zum Besprechen, nichts davon ist gebaut.

## 1. Wo wir stehen

Alle 20 ESRPG-Fenster laufen über **Weg A**: Ash-Kind-Klassen (`WBP_AshHUD` von `UI_HUD`, `WBP_AshMainMenu` von `UI_MainMenu` …),
die die ESRPG-Bauteile zur Laufzeit verschieben, umfärben, umbenennen und in Ash-Rahmen hängen. Die ESRPG-Logik (Fächer, Ziehen,
Herstellen, Spielstände, Sitzungen) bleibt unangetastet.

Das hat funktioniert, aber die Rechnung kommt jetzt:

| Problem | Beispiele vom 09.10. |
|---|---|
| **Takte und Wächter** | `WatchWindows` 0,1 s, HUD-Takt 0,1 s, Fenster-`Sweep` 0,25 s (färbt neu erzeugte ESRPG-Teile um), `RefreshCrafting` 0,25 s (Statuszeilen, Gruppenköpfe), `HotbarTint` 0,5 s, `FitBg` 0,25 s. Jeder Takt läuft über ganze Widget-Bäume. |
| **Bruchstellen beim Neuaufbau** | Ein Lauf von `add_windows.mjs hud` setzte `CurrentWindow`/`OpenWindowByKey` zurück → Berufe, Fertigkeiten, Zauberbuch fehlten im Ring, bis `add_windows2 --phaseB --hud --fix1` und `add_windows ring` nachliefen. |
| **Umwege, weil Blueprint nicht in ESRPG-Bäume sieht** | `EntryOf` (Tabelle von 80 Klassen) + `FindRoot`; `UI_DeathMenu` fehlte in der Tabelle → der Todesbildschirm hing lose im Viewport und kam beim zweiten Tod nicht wieder. |
| **ESRPG überschreibt Ash** | ESRPG setzt Canvas-Größen beim Öffnen, legt Titel („EASY SURVIVAL RPG“), englische Knöpfe („Load Game“, „Ignite“, „Take all“) und Listen-Einträge neu an → nachträglich umbenennen/umfärben. |
| **Platz und Maße** | ESRPG-Fächer sind 100 px fest; Ash skaliert sie über ScaleBoxen (0,86/0,92); Filterzeile ragte in die Mitte. |

Fazit: Weg A war richtig, um schnell eine einheitliche Oberfläche zu bekommen. Für Dauerpflege, Leistung und eigene Ideen
(zuklappbare Gruppen, Warteschlange von Hand, Mischen) ist er teuer.

## 2. Die Naht, an der man ansetzen kann

ESRPG-Bauteile sprechen die Oberfläche fast nur über das Interface **`BPI_HUD_Game` am HUD-Actor** an (V4 §2.3: „die meisten
Funktionen reichen direkt an das HUD-Widget durch“). Wir haben mit `BP_AshHUD` schon eine eigene HUD-Klasse (Kind von `BP_HUD_Game`).

→ Statt ESRPG-Widgets umzubauen, kann `BP_AshHUD` einzelne `BPI_HUD_Game`-Aufrufe **an eigene Ash-Widgets weiterleiten**
(OpenInventory, UpdateContainerSlot, OpenCrafting, OpenContainer, OpenPauseMenu …). Die ESRPG-Logik-Bauteile merken davon nichts.
Daten holen sich die Ash-Widgets direkt aus den ESRPG-Bauteilen (`BP_ContainerComponent.GetItemList`, `BP_CraftingComponent`,
`BPI_Player`-Getter, `BPI_GameInstance`-Spielstände) – das tun `WBP_AshHUD.RefreshCrafting` und das Rezept rechts heute schon.

Was ESRPG weiter macht: Inventar-/Behälter-Logik und Netz, Herstellen, Bauen, Speichern/Laden, Sitzungen, KI, Kampf.
Was Ash übernimmt: nur die Darstellung und die Klicks, die ESRPG-Befehle (`BPI_Player`: QuickActionContainerSlot, TryMove…,
TryDropItemFromSlot, StartCrafting, CancelCrafting, Respawn …) auslösen.

## 3. Vorschlag: Fenster für Fenster, nach Nutzen und Risiko

| Stufe | Was | Aufwand | Gewinn |
|---|---|---|---|
| **0** | **Löschrunde 1:** ESRPG-Demo-Karten und alles, was nur sie brauchen (521 Pakete, 215 MB, davon Karten 142 MB). Spiel braucht nichts davon. Bestandsaufnahme und Ablauf: `2026-10-09-esrpg-runde1-vorbereitung.md`. | ½ Std. | 215 MB weniger, schnellere Editor-Suche; kein Risiko fürs Spiel |
| **1** | **Menüs ohne ESRPG-Optik:** eigene Spielstand-Liste (Laden in Hauptmenü und Pause) aus `GetSingleplayer/MultiplayerGameSaves_BPI` + Löschen/Laden per BPI; Einstellungen und Sitzungen ebenso. `WBP_AshMainMenu` bleibt Kind, zeigt aber keine ESRPG-Teile mehr. | ½–1 Tag | kein „Load Game/Back“, kein Restyle-Takt im Menü |
| **2** | **Herstellen ohne `UI_CraftingList`/`UI_CraftingQueue`:** eigene Rezeptliste (Gruppen zuklappbar, Status, Qualität) aus `GetAvailableBlueprints` + AC_AshProfessions, eigene Warteschlange aus `GetBlueprintsQueue`; Starten/Abbrechen über die vorhandenen BPI-Befehle. | 1–2 Tage | `RegroupRecipes`/`StyleRecipe`/Sweep für Herstellen entfallen; eigene Funktionen leicht ergänzbar |
| **3** | **Eigenes Fach-Widget `WBP_AshSlot`:** zeigt einen Platz eines `BP_ContainerComponent` (Symbol, Anzahl, Haltbarkeit, Qualität, Bauteil-Tönung, Tooltip), Ziehen/Ablegen/Rechtsklick lösen die ESRPG-Befehle aus. Danach Inventar, Schnellleiste, Ausrüstung, Werkbank/Lagerfeuer/Truhe/Grab, Handel damit. | 3–5 Tage | größter Gewinn: kein Umfärben, beliebige Fachgröße, kein `SetSlotColumns`/ScaleBox, Mitspieler-sicher wie heute |
| **4** | Tagebuch, Karte (Kartenbild bleibt ESRPG-Render-Target), Dialog, Handel als eigene Widgets auf ESRPG-Daten. | 2–3 Tage | Sweep fast überall weg |
| **5** | **`WBP_AshHUD` kein Kind von `UI_HUD` mehr:** `BP_AshHUD` erzeugt nur noch Ash-Widgets und beantwortet alle `BPI_HUD_Game`-Aufrufe selbst. Danach können `UI_HUD` und die ESRPG-UI-Ordner in eine Löschrunde (Entscheidung 0009). | 1–2 Tage | Weg A ist Geschichte; Neuaufbau-Reihenfolge der Skripte entfällt |

Reihenfolge-Logik: Stufe 1 und 2 sind klein, sofort sichtbar und senken die Takte; Stufe 3 ist das Herzstück und erst sinnvoll,
wenn das Gegenstands-BP-Vorhaben (Plan 2026-10-08, „Start auf Zuruf“) entschieden ist, weil beide die Gegenstandsdarstellung
anfassen. Jede Stufe endet mit grünen `check_windows`/`check_menus` und einem Handtest.

**Löschen gehört zum selben Plan (S7even 09.10.):** Nach jeder Stufe 1–5 läuft `Tools/list_esrpg_unused.py` neu; was die Stufe
freigemacht hat (z. B. nach Stufe 2 `UI_CraftingList`/`UI_CraftingQueue`, nach Stufe 5 die ESRPG-UI-Ordner), wird als nächste
Löschrunde mit demselben Ablauf wie Runde 1 entfernt (Git-Tag vorher, Editor-Löschen mit Verweis-Prüfung, Kompilieren, Prüfungen,
Eintrag in `docs/archiv/esrpg/esrpg-changes.md`). Gelöscht wird jeweils erst nach S7evens Ja.

**Zwischenschritt (10.10., gebaut):** Für Widgets, die ESRPG dynamisch erzeugt (Tooltips, Rückfrage, Spielstände, Ladebildschirm,
Pausemenü-Teile), sind die ESRPG-Vorlagen selbst fest auf Ash-Optik umgestellt (`Tools/restyle_esrpg_templates.mjs`). Das beseitigt
das Aufblitzen ohne neue Widgets. Folge für den Plan: In Stufe 1 (Menüs) ist die Optik schon erledigt; dort geht es nur noch um den
Aufbau (eigene Listen statt ESRPG-Bäume). Die Tooltip-/Rückfrage-Klassen könnten aus dem 0,25-s-Sweep von `WBP_AshHUD` raus
(kleine Entlastung, nach einem Probelauf).

## 4. Vorsichtsregeln

- **Netz:** Ash-Widgets lesen nur, was beim eigenen Spieler ankommt (ESRPG repliziert Behälter an den Besitzer), und schicken
  Befehle über die ESRPG-BPI-Wege (Server-RPCs am Controller). Keine eigenen RPCs für Fächer.
- **Kein Doppelbetrieb pro Fenster:** Ein Fenster ist entweder ganz Ash oder Weg A – nie beides gleichzeitig.
- **Prüfungen zuerst umstellen:** `check_windows.py` greift heute auf ESRPG-Variablen zu (`ItemSlotsBox`, `BlueprintsBox` …) –
  pro Stufe die Prüfung auf die Ash-Widgets umschreiben, bevor das ESRPG-Widget wegfällt.

## 5. Fragen an S7even

1. Passt die Richtung (Stufe 0 → 5), oder lieber Weg A behalten und nur härten?
   Stufe 0 (Löschrunde 1) kann unabhängig davon jederzeit laufen.
2. Stufe 1 und 2 jetzt (vor Paket 9/10) oder nach dem Slice?
3. Stufe 3 zusammen mit den eigenen Gegenstands-BPs planen?
