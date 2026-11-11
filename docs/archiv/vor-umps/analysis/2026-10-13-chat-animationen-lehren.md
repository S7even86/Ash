# Abschluss Chat „Animationen“ 12.–13.10.2026: Halterungen, geduckt sprinten, Hinrichtungen

Bericht nach dem Ablage-Schema. Alle Commits liegen auf `phase0-fundament`; gepusht wurde in diesem Chat nichts.
Spätere Chats haben einiges weitergebaut (Werkzeuge ab 15.10. nicht mehr an der Halterung, eigener Bogen mit Köcher ab 17.10.).
Was dort steht, gilt vor diesem Bericht.

## Gebaut

- **Waffen-Halterungen** (`AC_AshHolster`, Bauteil `AshHolster` am Spieler):
  - Belegung auf dem Server, Zieh-/Wegsteck-Bewegung als Montage, Griff-Moment, Hand-Kopie, Hand-Ziel an der Hüfte, Einstellung `AshShowHolster`.
  - Plan `docs/superpowers/plans/2026-10-13-halterungen.md`, Commits `9b44863c4` bis `dcc362f6e`.
  - Mittags umgebaut auf feste Sockel am Körper (`aeaca94fc`) und dann auf **einen Sockel je Waffe und Seite**, 49 Stück `AshHalter_L_/R_/Ruecken_<Name>` (`8306eb7f7`). Das Modell hängt ohne Versatz daran, die Vorschau im Skelett-Editor entspricht dem Spiel.
  - Anleitung §41 (Feinjustierung, fester Ablauf für neue Waffen).
- **Geduckt sprinten:** Die Sprint-Taste beendet das Ducken nicht mehr (ESRPG-Eingriff, in `docs/reference/esrpg-lehren.md`). Geduckt mit Sprint-Taste = 326 cm/s, kostet Ausdauer (`9cb267352`).
- **Hinrichtungen:** Der Todesstoß liegt weit über dem Restleben, damit Rüstung ihn nicht abfängt. Das Opfer wird nur noch bei Hinrichtung und Schleichangriff gemerkt (`7d87ac196`).
- **Schlussprüfungen** der Handtests 2 und 3 und des Halterungs-Baus durch frische Prüfer, Review-Korrekturen (`dcc362f6e`). Nachtbericht `docs/archiv/vor-umps/analysis/2026-10-13-nachtbericht-animationen.md`.
- **Neue Prüfungen:** `halter_*_bew`, `kombo_frueh_bew` (Eingabe merken, grün, nichts zu bauen), `rolle_schlag_bew`, `hinrichtung_werkzeug_bew`, `duck_sprint_bew`, `schleich_schnell_bew`, `halter_bild_bew`.
- **Gesperrt:** `Tools/ash_tables/apply_combat_anims.py`. Es hätte Rolle und Treffer-Reaktionen auf alte Animationen zurückgesetzt (`366cda556`).
- **Unterlagen:**
  - Anleitung §40 (geduckt sprinten), §42 (Animationen, Notifies, Sockel, Austauschen).
  - Vorschlag Teilprojekt B `docs/archiv/vor-umps/analysis/2026-10-13-teilprojekt-b-vorschlag.md`.
  - Handtest-4-Seite https://claude.ai/artifact/PheLriAxEX5wEoUhm6dGdR.
- **Vorschau im Skelett-Editor:** Körper als Vorschau-Modell, dazu `PMC_AshSpieler_Vorschau` mit Kopf und Kleidung, von S7even angelegt (`04333e1e1`).

## Entscheidungen von S7even

- **Halterungen:** Für den Slice bekommt jede Waffe einen eigenen Sockel am Körper, S7even richtet sie selbst aus. Grund: Er will jede Waffe sichtbar einstellen. **Nach dem Slice** kommen drei Platz-Sockel am Körper und ein Sockel am Waffen-Modell, sobald es weitere Körper (Frau, Rüstung) gibt.
- **Nach dem Slice:** Die Halterungen sollen nach dem Ausloggen erhalten bleiben (Belegung speichern), wie bei n00dHolster.
- **n00dHolster** wird nicht eingebaut. Es hängt nur an, spielt keine Animationen und braucht viele ESRPG-Eingriffe.
- **Jede neue Waffe** läuft durch den festen Ablauf (Anleitung §41.3, heute Skill `neue-waffe-werkzeug`).
- **Reihenfolge:** erst die Sockel, dann der Zeitpunkt beim Ziehen und Wegstecken, dann die Handposition.
- **Geduckt sprinten:** schneller, mit Ausdauer wie Sprinten.
- **Wumms-Plan** aus dem Chat „Spielkonzept“ ersetzt das alte Treffer-Stocken.

## Gelernt

- **Paket-Zieh-Animationen** greifen nicht an die Hüfte: einhändig über die Schulter an den oberen Rücken (~0,5 s), zweihändig hinter den unteren Rücken (~0,26 s). Hüft-Plätze brauchen deshalb das Hand-Ziel.
- **ESRPG:**
  - Nach dem Wegstecken bleibt der zerstörte Hand-Akteur im Verweis stehen. Den Wechsel deshalb über die Gegenstands-Zeile erkennen.
  - Die Sprint-Taste ruft nach „Sprinten an“ sofort „Aufstehen“ auf. Das Ducktempo ist fest.
- **Mesh-Sockel per Python:** `new_object(SkeletalMeshSocket)`, `set_socket_parent(mesh, knochen)`, `set_socket_local_transform`, `add_socket(s, False)`, `rename_socket`. Skelett-Sockel per Python gehen nicht zuverlässig.
- **Skelett-Vorschau:** Vorschau-Modell und Zusatz-Modelle lassen sich speichern, die Vorschau-Animation nicht. „Additional Meshes“ gibt es nur im Skelett-Editor. Mesh-Sockel sind dort nur zu sehen, wenn das Körper-Modell Vorschau-Modell ist.
- **n00dHolster:**
  - Jeder Platz ist ein Actor am Sockel, je Waffe gibt es einen Datensatz mit Versatz und Verzögerung.
  - Gespeichert wird je Spieler-Name, Animationen gibt es keine.
  - Es rät von Sockeln je Waffe nur ab, weil bei ihm jeder Platz ein Actor ist.
- **Crimson Desert:** Bei Treffern stockt das Bild nicht. Die Wucht kommt aus Rückstoß, Taumeln, Kamera-Schub und Ton.
- **Grafikkarten-Absturz** nach einer langen Play-Nacht (`DXGI_ERROR_DEVICE_HUNG`): nach langen Prüfrunden den Editor neu starten.

## Fehler

| Fehler | Folge | Regel |
|---|---|---|
| Halterungs-Lage aus den Handposen berechnet statt sichtbar einstellbar | Waffen hingen falsch und verdreht | Lagen am Körper so bauen, dass S7even sie sichtbar im Editor einstellt. |
| Das erste Modell-Bauteil genommen | Beim Bogen hing nur der Pfeil am Rücken | Immer das benannte Bauteil `AshMesh` nehmen. |
| „Add Preview Asset“ empfohlen, obwohl das Spiel einen Versatz nutzte | Vorschau ≠ Spiel | Die Vorschau muss genau dem Spiel entsprechen. |
| Ein Vorschau-Bauteil für links und rechts | Rechts überschrieb links | Je Seite eigene Daten bzw. eigener Sockel. |
| 52 Sockel auf einmal aufs Skelett verschoben, ohne Probe | Alle Sockel weg, schon gespeichert | Massen-Änderungen erst an einem Stück probieren. Rückweg: Editor zu, `git checkout` der Einzeldateien. |
| Preview-Mesh-Sammlung per Python angelegt | Das Skelett ließ sich nicht setzen | Solche Assets legt S7even im Editor an (Content Browser → Data). |
| Menüpfad „Animation“ genannt | S7even suchte vergeblich | Menüpfade nur geprüft nennen. Richtig ist **Data**. |
| Prüfungen nachts erst nach dem Bau laufen lassen | Für eine Aufgabe kein „rot“ gesehen | Erst rot, dann bauen. |
| Schnelles Schleichen über schnellere Blend-Space-Proben | Rutschen schlimmer; „190 cm/s“ war ein Messfehler | Die Rutsch-Messung taugt bei der normalen Ducken-Animation nicht; S7evens Auge entscheidet. |
| `Utilities|IsValid` in einer `if`-Bedingung | Rest der Funktion verschluckt | `GetObjectName(x) != "None"` (später Prüfwerkzeug `Tools/archiv-altes-ash/dsl_isvalid_pruefen.py`). |
| `python3` in Git Bash | Hing | Engine-Python nehmen, lange Patches mit dem Write-Werkzeug. |

## Offen

- Handtest 4 ist noch nicht begonnen (Seite oben, 45 Punkte, darunter die Schritte beim schnellen Schleichen und die Fragen f1–f5 zu Teilprojekt B).
- Halter-Sockel aller Waffen von S7even ausrichten (Anleitung §41.1). Werkzeuge hängen seit 15.10. nicht mehr an der Halterung.
- Danach Zeitpunkt beim Ziehen/Wegstecken und Handposition.
- Menüzeile „Waffen am Körper zeigen“ und Koop-Test mit zwei Fenstern.
- Nach dem Slice: Platz-Sockel plus Waffen-Sockel; Halterungen nach dem Ausloggen erhalten.
