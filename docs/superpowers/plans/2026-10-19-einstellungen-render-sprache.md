# Plan: Render-Auflösung, Sprache Deutsch/Englisch, Texte vereinheitlichen

Stand 19.10.2026, vorbereitet ohne Editor (Chat „Archery“). Gebaut wird in einem eigenen Chat, sobald das Bogen-Kapitel den Editor
freigibt (CLAUDE.md: ein Bau-Kapitel im Editor, kein neues ohne Handtest des vorigen).

## Ziel

1. Neue Zeile **Render-Auflösung** im Einstellungsreiter Grafik (Entwurf https://claude.ai/artifact/Gf2BkRo1Q5JQoMdU9EkSvw, 09.10.).
2. Die Zeile **Sprache** (gibt es schon, nur „Deutsch“) bekommt **English** und schaltet wirklich alle Spieltexte um.
3. Alle Spieltexte sind heute gemischt deutsch/englisch – sie werden pro Sprache einheitlich.

## Vorgaben von S7even

- 19.10.: „Mach die Render-Einstellung“, „eine Einstellung mit der Sprache Englisch und Deutsch“, „vieles mal deutsch, mal englisch –
  anpassen“.
- Editor bleibt Englisch (`DefaultEngine.ini [Internationalization]`, wegen Blueprint-DSL) – betrifft nur den Editor, nicht das Spiel.
- Technische Namen (Assets, Zeilen, Sockel) bleiben wie sie sind (englisch, seit 16./18.10. so gewollt). Es geht nur um Text, den der
  Spieler liest.

## Befund (19.10., aus den CSV-Abzügen in `Tools/ash_tables`, Stand 16.10.)

| Tabelle | deutsch | englisch | unklar (kurze Namen) | Bemerkung |
|---|---|---|---|---|
| `DT_Items` | 271 | 336 | 409 | Ash-Gegenstände deutsch, ESRPG-Reste englisch („Fiber“, „Workbench“) |
| `DT_Blueprints` (Rezepte) | 132 | 385 | 317 | gleiche Mischung |
| `DT_Skills` | 0 | 44 | 19 | ganz englisch |
| `DT_Attributes` | 2 | 28 | 48 | |
| `DT_StatusEffects` | 7 | 7 | 12 | Kälte deutsch, Essens-Wirkungen englisch |
| `DT_Abilities`, `DT_Items_Abilities` | 0 | 19 | 27 | Zauber, Essen |
| `DT_BuildingObjects` | 2 | 21 | 55 | zwei Bilder-Namen sind Zufallsschlüssel (Fehler) |
| `DT_DialogueReplies*` | 0 | 8 | 11 | ESRPG-Händler/Fremder |
| `DT_JournalNotes`, `DT_AshPlaces`, Ash-Dialoge | – | – | – | schon über StringTables |
| Menüs/HUD `ST_Ash_UI` (`ash_ui_strings.csv`) | 385 Zeilen mit de **und** en | | | Muster für alle |

Dazu kommen fest eingetippte Texte in ESRPG-Widgets (`UI_*`) – Liste macht der Bau-Chat per Text-Sammlung (unten Aufgabe 3).

## Lösung

**Grundsprache Englisch, Deutsch als Übersetzung** (Vorschlag, siehe Offene Fragen). Unreal kennt pro Text nur eine Ausgangssprache;
gemischte Ausgangstexte lassen sich nicht sauber übersetzen. ESRPG, Unreal und Steam sind englisch, die meisten Texte auch. Darum:

- Jeder Spieltext bekommt eine englische Ausgangsfassung; deutsche Ash-Texte wandern als Übersetzung nach `de`.
- Werkzeug: Unreal-Lokalisierung (Localization Dashboard, Ziel `Game`, Sprachen `en` (Grundsprache) + `de`). Texte sammeln → `.po`-Datei
  je Sprache → übersetzen → kompilieren (`Content/Localization/Game/…`). Die `.po`-Dateien sind Text, also ohne Editor bearbeitbar.
- Zuordnung bleibt erhalten: Tabellen-Texte haben feste Schlüssel (NSLOCTEXT), die bei der Umstellung der Ausgangsfassung gleich bleiben.
- Sprache umschalten: `BFL_AshSettings` Setter für `AshLanguage` ruft `SetCurrentCulture("de"|"en")`, schreibt `BP_AshSettingsSave`;
  beim Start wendet `BP_AshGameState.ApplyLocalSettings` an. Standard beim ersten Start: Systemsprache (Deutsch, wenn Windows deutsch,
  sonst Englisch). Texte in StringTables und Tabellen wechseln sofort; bereits gebaute Fenster erst beim nächsten Öffnen.

**Render-Auflösung** (Vorschlag, Entwurf 09.10.): vier Stufen **100 · 85 · 70 · 50 %**, Zeile wie die anderen mit ‹ ›, Standard 100 %,
Qualitätsstufen bündeln kommt später. Umsetzung über die Unreal-Spieleinstellungen (`GameUserSettings` → Auflösungsskala), dadurch nach
Neustart erhalten, wirkt sofort (TSR rechnet hoch, HUD bleibt scharf). Erklärkasten zeigt die gemessenen/geschätzten Bilder pro Sekunde
(100 % ≈ 63, 85 % ≈ 70, 70 % ≈ 78, 50 % ≈ 88; Editor, 3440 × 1392).

## Stand 19.10. nachts

- Aufgabe 1 (Render-Auflösung) **fertig**, f480d959c: Reiter Grafik, Stufen 100/85/70/50 %, Standard 100 %, `check_menus --widgets`
  Render-Teil grün (70 % wirkt sofort, Standardwerte 100 %). Gesamt-Urteil FAILED nur wegen der alten ESRPG-Warnung „Schnellleiste
  Index −1“ aus `WBP_AshHUD` (steht seit 16.10. in den Logs, nicht von hier).
- Aufgabe 3 vorbereitet, ohne Editor: `Tools/sprache/` – `texte_sammeln.py` (2125 Tabellentexte, 1186 verschieden),
  `quellen.tsv`, Übersetzungsblöcke `uebersetzung_*.tsv`, `uebersetzung_bauen.py` → `woerterbuch.csv` (1184 von 1186 mit en + de;
  „(gut)/(meisterhaft)“, „Bauplan: …“ und „Qualität: …“ werden per Regel gebildet). Fehlt: der kaputte Name „Bauplan:“ (Bilder-Plan).
- **Weg geändert (sicherer):** Die Ausgangstexte in den Tabellen bleiben, wie sie sind. Beide Sprachen kommen als Übersetzung über die
  Unreal-Lokalisierung (`.po` für `en` **und** `de`; Unreal lädt auch für die Grundsprache die übersetzte Fassung, solange der
  Ausgangstext unverändert ist). Vorteil: keine Änderung an `DT_Items`/`DT_Blueprints`, an denen andere Chats arbeiten. Nachteil:
  Ändert jemand später einen Ausgangstext, fällt dieser eine Text auf die Quelle zurück, bis neu gesammelt wird (Regel in Aufgabe 4).

## Aufgaben

### Aufgabe 1: Render-Auflösung
- Schritte: `ash_ui_strings.csv` Zeilen `set_render`, `set_render_help` (de/en); `add_menus.mjs` Zeile im Reiter Grafik nach
  „Grafikqualität“, Werte 100/85/70/50; Setter `AshSetRenderScale` in `BFL_AshSettings` (Auflösungsskala setzen + `ApplySettings`
  + `SaveSettings`); `ApplyLocalSettings` liest beim Start nichts zusätzlich (Unreal lädt die Skala selbst).
- Prüfung: `check_menus.py` Teil `render` – Wert 70 setzen → `r.ScreenPercentage` = 70; Neustart der Prüfung → weiterhin 70;
  zurück auf 100. Kontrollbild 100 % und 50 %.
- Anleitung: neuer Absatz in `docs/anleitungen/editor-einstellungen.md` (wo die Stufen stehen, wie man sie ändert).
- Commit.

### Aufgabe 2: Sprache umschaltbar
- Schritte: Lokalisierungs-Ziel `Game` anlegen (Grundsprache `en`, Sprache `de`), in `DefaultGame.ini` eintragen; Option `opt_en`
  im Sprach-Wähler freischalten (`add_menus.mjs` `set_lang`); Setter `AshSetLanguage` → `SetCurrentCulture`; Standard aus
  `GetDefaultLanguage`; Hilfetext ehrlich („Fenster wechseln beim nächsten Öffnen“).
- Prüfung: `check_menus.py` Teil `sprache` – auf en: Menütitel „Inventory“, Gegenstand „Fiber“; auf de: „Inventar“, „Faser“;
  Wert überlebt Neustart; Koop: jeder Spieler hat seine eigene Sprache.
- Commit.

### Aufgabe 3: Texte sammeln und einheitlich machen
- Schritte: Texte sammeln (Gather) → `Game.po` für `en` und `de` in `Content/Localization/Game/`. Skript
  `Tools/sprache/po_abgleich.py` (neu): liest die `.po`, erkennt deutsche Ausgangstexte (Umlaute/Wortliste wie die Zählung vom 19.10.),
  schreibt eine Arbeitsliste `Tools/sprache/texte.csv` (Schlüssel, Quelle, en, de). Claude füllt fehlende Fassungen (Englisch für
  Ash-Texte, Deutsch für ESRPG-Texte; Begriffe aus einer kleinen Wortliste `Tools/sprache/begriffe.csv`, z. B. Workbench = Werkbank,
  Fiber = Faser, Hide = Fell). Danach: deutsche Ausgangstexte in den Tabellen auf die englische Fassung umstellen (über das
  `Tools/ash_tables/apply_*`-Muster), `.po` zurückschreiben, kompilieren.
- Fest eingetippte Widget-Texte, die das Sammeln nicht findet: Liste aus der Sammlung „nicht lokalisierbar“, in `ST_Ash_UI` umziehen
  oder als Text-Eigenschaft lokalisierbar machen.
- Zwei kaputte Namen (`Building_Decoration_Picture_001/002`, Zufallsschlüssel statt Name) dabei reparieren.
- Prüfung: `check_menus.py` Teil `sprache_voll` – in `de` kein Text der Tabellen oben ohne deutsche Fassung, in `en` keiner mit Umlaut;
  Stichproben-Bilder Inventar, Werkbank, Fertigkeiten, Tagebuch in beiden Sprachen (je ein Bild).
- Commit je Tabellengruppe (Gegenstände, Rezepte, Fertigkeiten/Attribute/Wirkungen, Dialoge, Widgets).

### Aufgabe 4: Regel für neue Texte
- In `docs/README.md` und Skill `neue-waffe-werkzeug` ergänzen: jeder neue Spieltext entsteht mit englischer Ausgangsfassung und
  deutscher Übersetzung (Tabelle `texte.csv` bzw. `ash_ui_strings.csv`), nie nur deutsch.
- Commit.

## Abschluss
- Handtest-Liste `docs/tests/2026-10-xx-einstellungen-sprache-handtest.md` (Render-Stufen ansehen, Sprache umschalten, fünf Fenster
  in beiden Sprachen lesen), STAND nachtragen, Bericht nach Schema.

## Offene Fragen an S7even
1. Grundsprache der Texte: **Englisch** (Vorschlag) oder Deutsch? Für dich ändert sich im Spiel nichts, du spielst auf Deutsch.
2. Render-Auflösung: die vier Stufen und Standard 100 % so? (Sonst Schieber oder „Automatisch“.)
3. Standard-Sprache beim ersten Start: Systemsprache (Vorschlag) oder immer Deutsch?
