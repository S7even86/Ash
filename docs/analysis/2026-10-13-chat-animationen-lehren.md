# Chat „Animationen“ 12.–13.10.2026: Gelerntes, Fehler, Änderungen, geklärte Punkte

Gesammelt auf Wunsch von S7even, damit spätere Chats nicht dieselben Umwege gehen. Alles ist lokal committet, nichts gepusht.

## 1. Meine Fehler (und was daraus folgt)

| # | Fehler | Folge | Lehre / Regel |
|---|---|---|---|
| 1 | Halterungs-Lage **berechnet** (aus Handposen der Zieh-Animation) statt sichtbar einstellbar | Waffen hingen falsch und verdreht | Lagen am Körper immer so bauen, dass S7even sie **sichtbar im Editor** einstellt (Sockel + Vorschau). Nie nur rechnen. |
| 2 | Halterung nahm das **erste** Modell-Bauteil des Gegenstands | Am Rücken hing beim Bogen nur der Pfeil | Immer das benannte Bauteil `AshMesh` nehmen. |
| 3 | „Add Preview Asset“ empfohlen, obwohl das Modell im Spiel mit Versatz hing | Vorschau ≠ Spiel, S7even konnte nichts erkennen | Vorschau muss **genau** dem Spiel entsprechen. Heute: Modell hängt ohne Versatz am eigenen Sockel. |
| 4 | Vorschau-Bauteile **ein** Bauteil für links und rechts | Rechte Einstellung überschrieb die linke | Je Seite eigene Daten bzw. eigener Sockel. |
| 5 | **52 Sockel auf einmal** vom Körper aufs Skelett verschoben, ohne Probe an einem Sockel | Alle Sockel weg, Zustand schon gespeichert | Massen-Änderungen an von Hand eingestellten Assets **immer erst an einem Stück ausprobieren**. Wiederherstellen: Editor zu, `git checkout` der einzelnen Dateien, Editor auf. |
| 6 | Preview-Mesh-Sammlung per Python angelegt | Skelett ließ sich nicht setzen (nur beim Anlegen im Editor) | Solche Assets anlegen lässt S7even im Editor (Content Browser → **Data** → Preview Mesh Collection). |
| 7 | Gesagt, die Sammlung liege unter „Animation“ | S7even suchte vergeblich | Menüpfade nur nennen, wenn geprüft. Sie liegt unter **Data**. |
| 8 | Prüfungen nachts vor dem Bau geschrieben, aber erst nach dem Bau laufen lassen | Für Task 3 kein „rot“ gesehen | Erst rot laufen lassen, dann bauen (Ausgleich nachts: Hand-Ziel-Prüfung mit Schalter 0 rot gezeigt). |
| 9 | Geduckt sprinten: Blend-Space-Proben mit schnellerer Rate | Rutschen schlimmer (82 % statt 40 %); Annahme „Animation läuft 190 cm/s“ war ein Messfehler | Rutsch-Messung „tiefster Fuß“ taugt bei der normalen Paket-Ducken-Animation nicht (Untergrenze ~130 cm/s). Schritte beim schnellen Schleichen entscheidet S7evens Auge. Versuch zurückgenommen. |
| 10 | `Utilities|IsValid` in einer `if`-Bedingung im Blueprint-Text | Rest der Funktion verschluckt, Kompilieren trotzdem grün | Stattdessen `GetObjectName(x) != "None"` (steht im Werkzeug-Gedächtnis). |
| 11 | `python3` in Git Bash aufgerufen | hing (Store-Platzhalter) | Immer die Engine-Python nehmen. Lange Patches mit dem Write-Werkzeug statt Heredoc. |

Nicht mein Fehler, aber gelernt: Nach einer langen Play-Nacht ist die Grafikkarte im Editor hängen geblieben (`DXGI_ERROR_DEVICE_HUNG`). **Nach langen Prüfrunden den Editor einmal neu starten.**

## 2. Gelernt (technisch)

- **Paket-Zieh-Animationen** greifen nicht an die Hüfte: einhändig über die Schulter an den oberen Rücken (~0,5 s), zweihändig hinter den unteren Rücken (~0,26 s). Hüft-Plätze brauchen deshalb das Hand-Ziel (Zwei-Knochen-IK).
- **ESRPG** lässt nach dem Wegstecken den zerstörten Hand-Akteur im Verweis stehen; Wechsel deshalb über die Gegenstands-Zeile erkennen.
- **ESRPG Sprint-Taste** ruft nach „Sprinten an“ sofort „Aufstehen“ auf; das Ducktempo ist in ESRPG fest.
- **Mesh-Sockel per Python:** `new_object(SkeletalMeshSocket)`, `set_socket_parent(mesh, knochen)`, `set_socket_local_transform`, `add_socket(s, False)`, `rename_socket`. Skelett-Sockel per Python gehen **nicht** zuverlässig.
- **Skelett-Vorschau** speicherbar: Vorschau-Modell und Zusatz-Modelle (`set_skeleton_preview_mesh`, `set_skeleton_additional_preview_meshes`). Die Vorschau-**Animation** lässt sich nicht speichern.
- **Additional Meshes** gibt es nur im Skelett-Editor (Modus Skeleton), nicht im Modell-Editor. Mesh-Sockel sieht man dort nur, wenn das Körper-Modell das Vorschau-Modell ist.
- **n00dHolster** (gekauft, Blueprint-Plugin): Plätze = eigene Actors an Sockeln, je Waffe ein Datensatz mit Versatz und „Delay“, Speichern je Spieler-Name, **keine Animationen**. Rät von Sockeln je Waffe nur ab, weil bei ihm jeder Platz ein Actor ist (bei uns nicht).
- **Crimson Desert** (Messung aus dem Chat „Spielkonzept“): kein Treffer-Stocken; Wucht über Rückstoß, Taumeln, Kamera-Schub, Ton.

## 3. Meine Änderungen (Commits auf `phase0-fundament`)

- **Waffen-Halterungen** gebaut: `AC_AshHolster` (Belegung auf dem Server, Zieh-/Wegsteck-Montagen, Griff-Moment, Hand-Kopie, Hand-Ziel, Einstellung `AshShowHolster`), danach umgebaut auf **49 Sockel je Waffe und Seite** + 3 Platz-Sockel am Körper (`SKM_MH_Ash_M_BodyMesh`). Plan `docs/superpowers/plans/2026-10-13-halterungen.md`.
- **Geduckt sprinten:** Sprint-Taste beendet das Ducken nicht mehr (ESRPG `BP_Character_Player` Inputs, in `docs/esrpg-changes.md`), geduckt + Sprint = 326 cm/s, kostet Ausdauer.
- **Hinrichtungen:** Todesstoß weit über dem Restleben (Rüstung), Opfer nur bei Hinrichtung/Schleichangriff.
- **Gesperrt:** `Tools/ash_tables/apply_combat_anims.py` (hätte Rolle und Treffer-Reaktionen zurückgesetzt).
- **Neue Prüfungen:** `halter_*_bew` (8), `kombo_frueh_bew`, `rolle_schlag_bew`, `hinrichtung_werkzeug_bew`, `duck_sprint_bew`, `schleich_schnell_bew`, `halter_bild_bew` (Kontrollbilder).
- **Anleitungen:** `docs/anleitungen/editor-einstellungen.md` §41 (Halterungen, Feinjustierung, Ablauf neue Waffe), §42 (Animationen, Notifies, Sockel, Austauschen), §40 (geduckt sprinten).
- **Berichte:** Nachtbericht `docs/analysis/2026-10-13-nachtbericht-animationen.md`, Teilprojekt-B-Vorschlag `docs/analysis/2026-10-13-teilprojekt-b-vorschlag.md`, Handtest-4-Seite (claude.ai/artifact/PheLriAxEX5wEoUhm6dGdR).
- **Vorschau:** Skelett zeigt Körper + `PMC_AshSpieler_Vorschau` (Kopf + Kleidung, von S7even angelegt).

## 4. Geklärte Punkte / Entscheidungen von S7even

- Halterungen: **für den Slice ein Sockel je Waffe am Körper**, S7even richtet sie selbst aus; **nach dem Slice** drei Platz-Sockel + ein Sockel am Waffen-Modell.
- **Nach dem Slice:** Halterungen bleiben nach dem Ausloggen erhalten (Belegung speichern).
- **n00dHolster wird nicht eingebaut** (nur Anhängen, keine Animationen, viele ESRPG-Eingriffe).
- **Jede neue Waffe** geht durch den festen Ablauf (Anleitung §41.3).
- **Reihenfolge jetzt:** S7even stellt alle Waffen-Sockel ein → dann Zieh-/Wegsteck-Animation inkl. Zeitpunkt des Verschwindens → dann Handposition.
- **Eingabe merken** (früher Klick) funktioniert schon, nichts zu bauen.
- **Wumms-Plan** (Chat „Spielkonzept“) ersetzt das alte Treffer-Stocken; Bau erst nach S7evens Ja.
- Offen: Menüzeile „Waffen am Körper zeigen“ (Menü-Chat), Koop-Test mit zwei Fenstern, Handtest 4.
