# ESRPG-Abbau Runde 1 – Bestandsaufnahme (09.10.2026, Abend)

Gehört als **Stufe 0** zum Plan `2026-10-09-esrpg-widgets-abloesen.md` (S7even 09.10.); weitere Löschrunden folgen dort nach jeder Stufe.

Entscheidung 0009: ESRPG eingefroren, ersetzte Inhalte rundenweise löschen, Demo-Karten zuerst. Hier nur die **Liste** – gelöscht
ist nichts. Werkzeug: `Tools/list_esrpg_unused.py` (Asset-Registry, harte und weiche Verweise, rekursiv ab allen `/Game/Ash`-Paketen und
den Pfaden in den Projekt-Konfigurationen). Vollständige Liste: `docs/archiv/vor-umps/analysis/2026-10-09-esrpg-unbenutzt-liste.txt`.

| | Pakete | Größe |
|---|---|---|
| ESRPG gesamt | 4573 | – |
| von Ash (direkt oder über ESRPG-Logik) gebraucht | 4052 | – |
| **unbenutzt** | **521** | **215 MB** |

| Ordner | unbenutzt | Größe |
|---|---|---|
| Maps (7 Demo-Karten: Demo_Blank, Demo_Menu, Demo_Multiplayer, Demo_Singleplayer, Overview_Animations, Overview_Main, Overview_Meshes) | 14 | 142 MB |
| Textures | 66 | 39 MB |
| Audio | 168 | 12 MB |
| Characters | 66 | 9 MB |
| Meshes | 96 | 6 MB |
| Blueprints | 61 | 4 MB |
| Chaos | 1 | 3 MB |
| Materials | 49 | 0,6 MB |

**Lesart:** Fast alles von ESRPG hängt noch über die ESRPG-Logik (Figur, Bauteile, Tabellen, UI) am Spiel – der große Abbau kommt erst
mit den eigenen Figuren/Gegenständen/Widgets. Runde 1 (Demo-Karten + was nur sie brauchen) spart 215 MB ohne Risiko für das Spiel.

**Ablauf Runde 1 (braucht S7evens Ja und geschlossenen Editor bzw. Editor ohne geöffnete Demo-Karte):**
1. Git-Tag `vor-esrpg-runde1`.
2. Löschen über den Editor (Content Browser bzw. `EditorAssetLibrary.delete_asset` mit Verweis-Prüfung), Karten zuerst, dann die Liste
   neu erzeugen (was nur die Karten brauchten, wird dann erst „unbenutzt“).
3. `Tools/archiv-altes-ash/compile_all_ash.py` (0 Fehler) + Prüfungen check_windows, check_menus, check_crafting, check_water (Auswahl).
4. Commit, Eintrag in `docs/reference/esrpg-lehren.md`.
