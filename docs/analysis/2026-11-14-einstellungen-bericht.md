# Einstellungen: Knopf Apply und Zeilen anschließen (ed62, 14.11.)

Plan: `docs/superpowers/plans/2026-11-14-einstellungen-uebernehmen.md`. Belege: `H:/ASH/Saved/qa/einstellungen/` (Bilder 01-41, Zählungen `zaehl_*.json`, Sicherung).

## Gebaut
- Knopf **Apply** (DE Übernehmen) in `WBP_AshSettings`: gesperrt, solange `Offen` leer. Änderung in einer Zeile färbt den Wert gold und trägt Schlüssel -> Index in `Offen` ein; Reiterwechsel behält offene Werte; Apply (`AllesUebernehmen`) wendet alle an und sperrt den Knopf; Schließen verwirft.
- `SonderLesen`: Fenstermodus, Auflösung, VSync, Bildrate lesen beim Öffnen den echten Wert aus GameUserSettings.
- `BPC_AshEinstellungen`: neue Funktion `HudE` (Kompass, Zahlen an den Balken), im Sekundentakt über `WackelnE`; `TonAlleE` pusht `SCM_Master`.
- `SonderSchreiben`/`TonAlle` (Zeile): `PushSoundMixModifier SCM_Master` vor jedem Lautstärke-Zweig.
- Texte: 28 neue Zeilen in `ST_AshUI` (EN Quelle, DE Übersetzung), „Wirkt sofort“ -> „Wirkt nach Apply“. Lokalisierung neu gesammelt und kompiliert.

## Tabelle Ist-Zustand (Aufgabe 1)
| Schlüssel | Leser | Wann | wirkt vorher | wirkt jetzt |
|---|---|---|---|---|
| `cf:NewEnumerator11/12` Sichtfeld | ThirdPersonCharacter „Get Camera FOV“ (Control Settings) | beim Kameraaufbau, nicht nach Änderung | nein bis Neustart | ja nach Apply (FOV 85 -> 100 gemessen) |
| `cs:NewEnumerator0/1` Mausempfindlichkeit | ThirdPersonCharacter, Look-Eingabe multipliziert mit Control Settings | jeder Look-Aufruf | ja (liest live) | ja |
| `u:NewEnumerator11` Untertitel | `AddSubtitle` liest UI Settings | je Untertitel | ja | ja (nur statisch belegt) |
| `u:NewEnumerator0/1` Minikarte, Chat | W_HUD „Update UI“ | beim HUD-Aufbau | nein bis Neustart | ja (Aus -> Collapsed gemessen) |
| `u:NewEnumerator9` Bildrate anzeigen | W_HUD „Update UI“ | beim HUD-Aufbau | nein | ja (Bild „0ms 119FPS“) |
| `c%:NewEnumerator9,13-17` Lautstärken | `SetSoundMixClassOverride` | beim Setzen | nein (ohne Push von SCM_Master) | Push eingebaut, Hörprobe fehlt |
| `g:*` Grafik (8) | GameUserSettings | Apply | siehe Offen | Wert erreicht GameUserSettings, im Editor-Binary keine Wirkung (SetByConsole) |
| `l:lumen` | Konsolenbefehle | Apply | ja | ja (nicht erneut gemessen) |
| `fenster`, `aufloesung`, `vsync`, `bildrate` | GameUserSettings | Apply | schreiben ja, lesen nur Index | lesen jetzt echten Wert (Bild 38) |
| `s:sprache` | Culture | Apply | ja | ja (UI wurde englisch) |
| `k:wackeln` | Kamera-Modifier | Apply | ja | ja (nicht erneut gemessen) |
| `kompass` | niemand | - | nein | ja (HudE, CompassImage Collapsed gemessen) |
| `zahlen` | niemand | - | nein | ja (HudE, AshLifeNum Opacity 0, Bild 41) |
| `hud`, `lebensanzeige`, `schaden`, `textgroesse`, `hinweise`, `autosave`, `untertitelgroesse` | niemand | - | nein | **aus der Liste genommen** |

## Entscheidungen
- Zeilen ohne Leser und ohne Gegenstück im HUD entfernt (siehe Tabelle), kein Nachbau der Paket-Logik.
- Auflösung, die nicht in der Liste steht (z. B. 3840x2160 im Fenster), zeigt den gespeicherten Index.
- Keine Handtest-Seite (Auftrag des Aufrufers): Handtest-Punkte im Bericht des Aufrufers.
- STAND.md nicht angefasst.

## Gelernt
- `UGameUserSettings::SaveSettings` speichert die aktiven Scalability-Stufen (Cvar), nicht den Wert im Objekt. Wirkt der Cvar nicht, steht in der ini der alte Wert.
- Im Editor-Binary (-game) sind `sg.*` mit SetByConsole belegt; `apply_settings` wird mit „ignored as lower priority“ verworfen (Ash_2.log). Im gepackten Spiel zu prüfen.
- Standalone-Prüfen: `Tools/ed62_sa_start.sh`, `ed60_sa_stop.sh`, `ed62_rex_alle.py` (Skript auf allen Knoten).
- `GetAllWidgetsOfClass` liefert mehrere W_PlayerStats (Editor-Vorschau); immer die Instanz aus dem HUD nehmen.
- Bei `bt_dsl.write_fn` gehen Schreibfehler verloren: `ed62_schreiben` in `u4b_menue.py` prüft Kompilierfehler.

## Fehler (behoben)
- Apply-Knopf nahm Klicks nicht an (is_focusable) -> Umrandungsstil, nicht fokussierbar.
- Leere Funktionen VermerkenZ/SonderLesen durch verschluckte Schreibfehler, kurz gespeichert, neu geschrieben.
- Probe-Graphen `ProbeX_0/_1` blieben zurück (Kompilierfehler), entfernt.
- `zahlen` traf die falsche W_PlayerStats-Instanz, jetzt HUD-Variable.

## Offen
- Grafik-Zeilen im gepackten Spiel prüfen (Cvar-Wirkung).
- Lautstärken: Hörprobe, `stat soundmixes` war nicht aussagekräftig.
- Untertitel, Mausempfindlichkeit, Lumen, Wackeln, Fenstermodus/Auflösung/VSync/Bildrate nur statisch oder nur Anzeige belegt.
- HUD-Auffrischung bis 1 s verzögert (Takt von WackelnE).
- Rückfrage für STAND „Fragen für morgens“: entfernte Zeilen `hud`, `lebensanzeige`, `schaden`, `textgroesse`, `hinweise`, `autosave`, `untertitelgroesse` fehlen bis zum HUD-Umbau.
- `WBP_AshSettings.ZeilenBauen`: 181 -> 27 Knoten (Zeilen aus CDO-Arrays), Funktion geprüft (alle Reiter bauen Zeilen).
- Lokalisierungsdateien wurden neu gesammelt (viele Texte seit 09.11 dazu), eigener Commit.
