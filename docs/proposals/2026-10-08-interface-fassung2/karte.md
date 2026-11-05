# Nacharbeit Karte (Fassung 2) – Festlegungen S7even 08.10. (Vormittag), abgenommen „passt“

**Fassung 3 für U4b auf UMPS (S7even 05.11.2026):** Karte groß, rechts Legende mit Häkchen und darunter der gewählte Eintrag; die Liste links entfällt; Tasten an den Knöpfen, Marker setzen mit der Leertaste. Einzelheiten in den U4b-Schritten, Schritt 9.

Vorschau (verbindlich): `docs/tests/seiten/ash-karte-vorschau.html` (Artifact Lp3cgxXwgBLWqiHRLaPCUe; #ort, #mate), Bild
`docs/tests/bilder/interface/vorgabe/karte-v2-vorschau.png`. Rahmen/Ring aus „Inventar Fassung 2“; Kartenlogik aus Task 4 (`WBP_AshMapView`,
`WBP_AshMapPlace`, `MI_AshMapParchment`, Tags AshFlag/AshGrave/AshQuestTarget, `DT_AshPlaces`, Maßstab aus OrthoWidth).

- **Kopfzeile:** nur der Ring (Karte aktiv).
- **Links (28 em):** Filterzeile (Symbole mit Tooltip: Alle, Orte, Lager, Mitspieler, Grab, Questziel, Eigene Marker – die Filter sind zugleich
  die Legende, Klick blendet die Markerart ein/aus) + Suchfeld; darunter Liste in Gruppen **Orte** (aus `DT_AshPlaces`; unbekannte als „?“
  gedimmt „noch nicht entdeckt“), **Lager** (Flagge, Tag `AshFlag`), **Mitspieler** (PlayerArray, grün), **Weiteres** (Grab · letzter Tod mit
  Zeit; Questziel mit Questname); je Zeile Symbolkasten, Name, Untertitel, rechts Entfernung „n Schritt“ (aus Position, 70 cm je Schritt wie
  Task 4). Klick wählt den Eintrag und zentriert/markiert ihn auf der Karte.
- **Mitte (dunkler Kasten):** die Pergamentkarte (ESRPG `MapImage` umgehängt wie Task 4) mit Wappen-Markern, Mitspielern mit Namen,
  Grab, Questziel-Kreis, eigener Pfeil; oben rechts Zoom-Knöpfe + / − (ESRPG `ChangeMapRenderWidth_Client`, zusätzlich Mausrad), unten
  rechts Maßstab „n Schritt · Zoom x“ (Text aus der Leistenbreite rechnen). Keine Legende mehr auf der Karte, kein Infokasten auf der Karte.
- **Rechts (26 em, dunkler Kasten):** gewählter Eintrag: Wappen, Name (Oswald), Zeile „<Art> · n Schritt <Himmelsrichtung>“, Kurztext
  (aus `DT_AshPlaces`-Spalte Beschreibung – neue Spalte, per CSV), drei Kurzinfos (Orte: Mitspieler hier / Questziel in der Nähe / zuletzt
  besucht; Mitspieler: Leben, Ort, Schläft), Knöpfe **Ziel setzen (F)** (= Questziel/Reiseziel auf dem Kompass markieren) und **Marker setzen
  (E)** (eigener Marker an der Mausposition; bei Mitspielern „Anpingen“ = kurzer Kompass-Hinweis für alle).
- **Fußzeile:** F Ziel setzen · E Marker · Rad Zoom · Q/E Reiter · Esc Zurück.
- Eigene Marker gab es in ESRPG nicht (Task 4 §20): als Ash-Liste im Spielstand (Position, Name), max. 10; wird im Rahmen dieser
  Nacharbeit gebaut, Speicherung mit `BP_AshSaveActor`.
- Prüfung: `check_windows.py` Karten-Schritte anpassen; Bilder `karte`, `karte-mitspieler`.
