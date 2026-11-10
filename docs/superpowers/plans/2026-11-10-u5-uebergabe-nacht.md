# Übergabe U5 Figur – Nacht 09./10.11.2026 (Chat „metahuman“)

Für den Folge-Chat. Stand 10.11. 04:10. Alles Weitere steht in [U5-Plan](2026-11-05-u5-figur.md) (Abschnitte „u3 …“, „u4 Ich-Sicht gebaut“, „u6 …“, „u5 Mechanik“), in [STAND](../../STAND.md) (U5-Zeile, Fragen 9–13) und in der [Anleitung](../../anleitungen/editor-einstellungen.md) (Lehren U5 u3, u4, u6).

## Stand
- **u3 Figur:** fertig bis auf Koop-Haare (fremde Figur beim Gast kahl, Frage 10). Wimpern (6c) per Pin-Chirurgie, fest auf K1 (Auflage: je Kopf aus `ash_figur_grooms.csv`, offen). Spiegel-Ecke Hof 14 mit drei Kameras; Köpfe in den Spiegelbildern oben angeschnitten (Kameras tiefer, offen), Schädel-Vergleich K1 gegen altes Ash offen, Wimpern-Nahbild offen.
- **u4 Ich-Sicht:** Kamera am Sockel `AshEyes`, Kopfteile Owner No See + Hidden Shadow (`AshHeadForOwner`), Werkzeuge sichtbar, Prüfpunkt `AshT_14_IchSicht_P`. Offen laut Überwacher: Blick nach unten soll Brust/Bauch/Beine zeigen – Begrenzung „Kamera höchstens 30 cm nach vorn“ wie altes Ash (`EyeMaxForward`, Vorlage G:\Game `Tools/setup_first_person.py`, `check_first_person.py`), Belegbilder −45°/−80°; Hand im Bild beim Werkzeug; FOV 85 = UMPS × 0,85 (Frage 12).
- **u6 Creator:** `AC_AshFigur` (Listen, Logik, `AshFigurCode` repliziert mit RepNotify → `FigurAnwenden`, Rekursionssperre `InOnRep`), Band `WBP_AshCharacterPick` (A3-Kasten, Reiter Body · Hair · Marks, 18 Zeilen, Random · Face/Full · Done · Back mit Rückfrage), Lager-Eintrag „Appearance“, Kamera am eigenen Pod, `AC_AshFigur` fest an `BP_LobbyPod`, Prüfpunkt `AshT_14_Aussehen_P`. Wirk-Beleg zwei Codes: `u6_02_code_a.png` (K1) / `u6_02_code_b.png` (K2, Layered, Vollbart, Schmutz). Offen: Transport der Wahl von der Lobby zur Spielfigur und Speichern (Frage 13: eigene Variable, UMPS-Struktur unberührt), u6.3 `AC_AshFigur` an `ThirdPersonCharacter` + Aufruf in Update Customization (Skript `u5_u6_03_anwenden.py` prüft noch das Strukturfeld – auf die Variable umstellen), K3-Materialien (33 Pfade `MI_WI_*_K3` fehlen), Sprache DE, Band bei 1280×720 und 2560×1440, Klänge an den Knöpfen prüfen, Drehen per Ziehen, Feinschliff Gesichtskamera.
- **u5 Kleidung (nur Mechanik):** `DT_ItemData` Leinenhemd mit Metahuman-Modell, `AC_AshKleidung` an `ThirdPersonCharacter`, `KleidungMasken` über dynamische Körper-Instanz, Aufruf hinter „Apply Armor Meshes“. Prüfung PASSED (`u5_hemd.png`). Offen: übrige 35 Stücke (erst nach Kleidungs-Sichtung), Kopfteile/HideMesh, Koop nur per Handtest (Punkt 21), Hof Kleidung (Frage 3).
- **Handtest-Seite** (21 Punkte, Belegbilder): https://claude.ai/artifact/86rytUD8fBTUBrAfeDVZxr, Quelle `docs/tests/2026-11-10-u3-figur-handtest.md`, Bauer `Tools/build_u3_figur_handtest.py`.

## Editor und Umgebung
- Editor läuft (Nachtwache-Neustart 01:55 nach Absturz beim Fensterbild). TRASH-Flut `ABP_SPFP_Manny_FirstPerson` nach `BPC_PlayerComponent`-Änderung → Neustart ausstehend; beim „Save Content“ `BFL_OnlineSystem` NICHT speichern (nur durch Lesen schmutzig). `PlayNumberOfClients=2` in `Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini` (bei geschlossenem Editor zurück auf 1).
- Bilder mit Oberfläche: `Tools/pie_fenster_bild.ps1` (PrintWindow, aus dem Skript per `Popen` ohne Warten). Host läuft im Editor-Viewport, nur Client 1 hat ein Fenster.
- Commit-Ende künftig: `Co-Authored-By: Claude <noreply@anthropic.com>` (ohne Modellname). Nichts löschen, nichts pushen; Löschliste am Schluss (BFL_Ash_Probe, Koepfe/Tmp, Probe-Graphen sind entfernt).

## Lehren (Kurzfassung, Langfassung in der Anleitung)
- Blueprint-DSL: `bind` einmalig, Zähler über Mitgliedsvariablen; `(- 0 1)`; `==`; eigene Aufrufe nur mit benannten Pins und eindeutigen Namen; Fehler nur als `LogScript: Warning … in:` im Log; `ToggleWidgetAsVariable` schaltet um; Play mit kaputtem Blueprint öffnet einen modalen Dialog (Esc/WM_CLOSE auf `UnrealWindow`).
- Netz: RepNotify-Variable in einer Funktion setzen, die OnRep ruft → Endlosrekursion, Verbindung weg → Merker. `call_method` auf Server-Ereignisse läuft beim Gast lokal (kein RPC). Lager-Band wählt per Maus-Hover; „Zurück“ beim Gast = disconnect.

## Nächste Schritte (Reihenfolge Überwacher)
1. u4 Blick nach unten mit 30-cm-Begrenzung (Vorlage altes Ash), Bilder −45°/−80°.
2. Schritt-8-Nachlieferung: Spiegelkameras tiefer, K1-Schädel gegen altes Ash, Wimpern-Nahbild.
3. u6.3/u6.4 auf die Variable umstellen (Transport Lobby → Figur, Speichern nur an vorhandener UMPS-Stelle), K3-Materialien, DE, Auflösungen.
4. u5 nach der Kleidungs-Sichtung, u7 Handtest mit zwei Spielern.
