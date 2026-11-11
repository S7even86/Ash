# Abgleich Teil 2: Tutorial-Wissen gegen alles bisher Gebaute (Pakete 1–6, Tal, Foliage)

Stand 03.10.2026, Session „Fragen“. Wunsch von S7even: „prüfe auch alles bisher erledigte nach Verbesserungen aus den Videos, Ziel Leistung, Stabilität, Qualität und Funktion, übergib es direkt“.

**Grundlagen:**
- Quelle ist [esrpg-community-wissen.md](../../../reference/esrpg-lehren.md).
- Teil 1 ([2026-10-03-abgleich-tutorials.md](2026-10-03-abgleich-tutorials.md)) deckt Paket 7a, die Banditen-Planung und Teile der Welt ab. Teil 2 wiederholt das nicht.

**Geprüft wurden:**
- die exportierten Tabellen (`Tools/ash_tables/*.json`)
- die Bau-Skripte in `Tools/`
- das Tal über die neue, nur lesende Prüfung `Tools/archiv-altes-ash/check_valley_basics.py`

**Bewertung:**
- **✓** passt
- **⚠** Lücke oder Risiko
- **→** gehört in ein späteres Paket
- **💡** Verbesserung

## 1. Tal L_AshValley (Paket 1, Karte)

Ergebnis von `check_valley_basics.py` (Asset-Registry, ohne die Karte zu laden): 6 678 ausgelagerte Actors.

| # | Tutorial sagt | Tal heute | Bew. | Aktion |
|---|---|---|---|---|
| T1 | Mindestens 2 Respawn-/Startpunkte (`bV8HjBMehf8`) | 2 | ✓ | – |
| T2 | Navigationsbereich für KI und Spawnpunkte | 3 NavMeshBoundsVolumes | ✓ | in 7b prüfen, ob sie das Banditenlager und die Wolfsgebiete abdecken |
| T3 | Karte und Minikarte erscheinen **nur innerhalb** von `BP_MapSelectionVolume` (`GUmaki7LewQ`) | **0**: Im Tal gibt es keine Karte, keine Minikarte und keine Kartenmarker | ⚠ | Ein Volume über das ganze Tal legen. Ohne das Volume ist auch der Grab-Marker auf der Karte aus 7e (`sRPJCkrTJlg`) unsichtbar. **Vor 7e.** |
| T4 | Quest-Start über `BP_LevelUpdater` (`jF4qPiM74zw`, `OAxrWaGaZaQ`) | **0** | ⚠ → | Den LevelUpdater aus Demo_Multiplayer übernehmen, sobald die erste Quest kommt (Prolog). Jetzt schon eintragen, er kostet nichts. |
| T5 | Wasser zum Schwimmen = PhysicsVolume (Water) + Unterwasser-Postprocess (`bV8HjBMehf8`). Trinken braucht Visibility = Block auf der Wasserfläche (`eGfvr66mA6Q`) | **0** Wasser-Volumes | ⚠ | Falls das Tal Bach, Teich oder Brunnenwasser hat: Wasser-Volume setzen und Trinken anbinden. Sonst ertrinkt niemand und niemand kann trinken. Mit S7even klären, wo Wasser ist. |
| T6 | Bau-Sperrzone im Dorf (`BP_BlockBuildingZone`) | 0 | → | steht schon in Paket 8 |

## 2. Spielfigur, Animationen, Ich-Sicht (Pakete 2–3)

| # | Tutorial sagt | Ash heute | Bew. | Aktion |
|---|---|---|---|---|
| F1 | Spieler und NPCs teilen sich **eine** `DT_Animations_Player`; vorher duplizieren (`1451585980040741047`) | Ash hat eine eigene `DT_AshAnimations_Player`, die NPC-Tabelle bleibt unberührt | ✓ | Für 7b beachten: Banditen lesen die **ESRPG-Tabelle** (Jess-Animationen). Deshalb Banditen-Animationen über eine eigene Tabelle oder Zeilen führen, nicht in der Spielertabelle. |
| F2 | Haare verschwinden auf Distanz → Bounds Scale 3 (`VlWrzmjmAjA`) | In den Skripten ist kein Bounds-Scale gesetzt. MetaHuman-Haare wurden über LOD/UnbakedScalpSkin gelöst | 💡 | Im Koop-Handtest den Mitspieler aus 30–50 m ansehen. Fehlen Haare oder Kleidung, die Bounds Scale am Haar-/Groom-Bauteil erhöhen. |
| F3 | Ansicht im Spielstand speichern (`1407010084198027284`) | gebaut | ✓ | – |
| F4 | Separate FP-Arme (Dead-End-Serie) | True First Person entschieden | ✓ | nicht übernehmen |

## 3. Überleben-Inhalt (Paket 5)

| # | Tutorial sagt | Ash heute (Tabellen-Export) | Bew. | Aktion |
|---|---|---|---|---|
| U1 | Drop-Meshes mit einfacher Kollision, sonst Physikfehler (`kZLQGw4nydA`, `l8XHQhhu_Hk`) | Alle 21 `Ash_*`-Items benutzen ESRPG-eigene Drop-Meshes (`/Game/EasySurvivalRPG/Meshes/Props/...`). Das Complex-as-Simple aus `fix_vendor_collision.py` betrifft nur feste MGE-Umgebung | ✓ | Wenn später eigene Drop-Meshes kommen (Lager-Packs): einfache Box-Kollision, **nie** Complex as Simple auf Meshes, die fallen sollen. |
| U2 | Wirkungszeitpunkt über `ItemUsed` in der Animation, Haltung über Stance-Tag (`VuRNn_Ma7sc`, `elPo7i5c-M8`) | `Ash_Bandage` hat den Tag `Stance.Drink`, das Mesh `SM_Bottle_001` und die Ability `HerbalDrink`: **Der Verband wird getrunken** und sieht aus wie eine Flasche | 💡 Qualität | Eigene Haltung oder eine passende vorhandene (z. B. `Stance.Food` als Notlösung). Später eine Verbands-Animation (Quaternius UAL prüfen) und ein Stoff-Mesh. |
| U3 | Neuer Brennstoff braucht den Fuel-Tag (`1411294439766360155`) | `Ash_Wood_Oak` trägt `EasyRPG.Items.Fuel.Wood` | ✓ | – |
| U4 | Respawn nur an Actors mit `BPI_RespawnPoint` **und Besitz** (esrpg-intern §7) | `BP_AshBedroll` überschreibt `TryInteract_BPI` leer: **kein Besitz, also nie Wiedereinstiegspunkt** (bewusst, Paket 5). Der Plan für 7e sagt aber: „Respawn am zuletzt benutzten eigenen Bett/Schlafrolle“ | ⚠ Widerspruch | Im 7e-Plan entscheiden: Die Schlafrolle bekommt beim Schlafen Besitz und Respawn-Recht (Plan) oder bleibt ohne (Paket-5-Stand). **Vor 7e mit S7even klären.** |
| U5 | Drag&Drop-Duplizierung im Inventar (`1354313697304248362`, Fix blueprintue `4ye6vihm`) | ungeprüft | ⚠ Stabilität | Handtest als Client: Stapel teilen (Shift), zwischen Inventar und Kiste ziehen, Mengen zählen. Bei Duplikaten den Fix übernehmen (Eintrag in `reference/esrpg-lehren.md`). |
| U6 | Kisten des Hosts zeigen beim Client entnommene Items als Geister (`1295776499579752499`) | Kleidungskiste und Banditenkisten sind Kisten des Hosts | ⚠ | Handtest: Der Client nimmt aus der Kleidungskiste, danach sehen beide Fenster in die Kiste. |
| U7 | Leere Flasche nach Verbrauch: im Koop bekommt sie sonst der Host (`1067957655924117525`) | kein Ash-Item gibt beim Verbrauch etwas zurück | ✓ | Regel merken, falls ein Trinkgefäß kommt |
| U8 | Platzhalter-Optik | Fell, Leinen, Wolle und Leder teilen sich `SM_Cloth_001`, Knochen nutzt `SM_StoneItem_001` | 💡 | bekannt (Platzhalter), beim nächsten Lager-Durchgang ersetzen |

## 4. Wetter, Temperatur, Schlafen, Lagerfeuer (Paket 6, Wetter 1)

| # | Tutorial sagt | Ash heute | Bew. | Aktion |
|---|---|---|---|---|
| W1 | Effekte per RepNotify statt Multicast, damit Spätbeitretende sie sehen (`dOjjYW87jEI`) | `WeatherState`, `BodyTemperature`, `Fatigue`, `bSleeping` sind RepNotify. Die Uhr läuft auf jedem Rechner mit, `TimeOfDay` und `DayCount` werden repliziert | ✓ | Handtest: Der Client tritt **bei Regen** bei und sieht den Regen sofort. |
| W2 | Lagerfeuer-Timer laufen nach dem Laden doppelt (`1354937918933700626`) | steht in Teil 1 (#20) | → | Paket 8 |
| W3 | Temperatur-Komponente vom Marktplatz (`jNAIdfcNhLE`) | eigenes `AC_AshTemperature` | ✓ | – |
| W4 | Fackel mit Partikel am Socket (`dOjjYW87jEI`) | Fackel aus ESRPG | ✓ | – |

## 5. Bäume, Ressourcen, Foliage

| # | Tutorial sagt | Ash heute | Bew. | Aktion |
|---|---|---|---|---|
| R1 | Fällbar nur über ESRPG-Foliage-Typen (`vDPr_y2VSDY`) | 4 625 Fichten + 658 Moos + Ressourcen als `FT_Ash*`/`BP_AshInstanced_*` | ✓ | – |
| R2 | Steine/Erze als Instanzen, der erste Treffer ersetzt die Instanz durch einen Actor (`PWPkgD9SDF0`) | Kupfer bleibt BP-only (wenige Fundorte) | ✓ | – |
| R3 | Client sieht gefällte Foliage-Bäume weiter (`1412158618211586219`) | Manager neu geschrieben, Koop-Handtest offen | → | Handtest steht in Teil 1 (#19) |
| R4 | Speichern/Laden mit gefällten Foliage-Bäumen | ungetestet (slice-progress) | → | Paket 8, zusammen mit der World-Partition-Frage (`1403790186202009741`) |

## 6. Engine- und ESRPG-Fehler ab 5.6, die uns treffen können (Stabilität)

| # | Fehler (Quelle) | Betrifft bei uns | Aktion |
|---|---|---|---|
| E1 | Werkzeug/Waffe löst im Koop doppelt aus (`1428347173069787137`) | Axt, Spitzhacke, Messer, Schwert: doppelte Ernte oder doppelter Schaden beim Client | **Handtest:** Client fällt einen Baum und zählt Schläge und Holz; Client schlägt die Testpuppe, Schadenszahlen dafür in den Spieleinstellungen einschalten. |
| E2 | Haupt-Aktion friert ein, wenn der Client die Maustaste hält (`1434861399112421537`) | Abbauen und Angreifen bei gehaltener Taste | Handtest als Client |
| E3 | Aufnahme-Icon bleibt nach mehreren Aufnahmen stehen (`1483093284330147932`, 5.7, ungelöst) | Beeren und Kräuter sammeln | im Handtest beobachten, nur kosmetisch |
| E4 | Tastenbelegung wird nicht gespeichert (`1511142517490454600`) | Unsere Tasten (`AshDodge` = Left Alt, `AshLockOn` = mittlere Maustaste) stehen fest in `DefaultInput.ini`; Umbelegen im Menü geht beim Neustart verloren | → Paket 8 / Menü: nur prüfen, Ursache noch offen |
| E5 | Override von `Character Init` im Kind wird nicht ausgeführt (`1437383141848256554`) | Die Skripte überschreiben `Character Init` nirgends (geprüft) | ✓; Regel für 7b steht in Teil 1 (#14) |
| E6 | Die Figur stirbt im Hauptmenü (`1510720042218553514`) | Hauptmenü-Level mit Figur | im nächsten Start-über-Menü-Test 2 Minuten im Menü warten |

## 7. Leistung im Tal (eigene Zählung, kein Tutorial)

Die Zählung aus `check_valley_basics.py` zeigt Reste der MGE-Demo, die im Spiel nichts tun, aber laden oder ticken:

| Klasse | Anzahl | Vorschlag |
|---|---|---|
| `CameraActor` + `CineCameraActor` | 15 + 14 | Demo-Kamerafahrten. Löschen oder auf Editor-only setzen. |
| `BP_Commentary_Box_C` | 6 | MGE-Kommentar-Boxen der Demo, löschen |
| `NiagaraActor` | 174 | prüfen, ob alle Culling/Distanz haben (Fliegen, Rauch, Nebel); unsichtbare zuerst |
| `BP_Crow_C` | 26 | tickende Krähen; Tick-Intervall oder Anzahl senken, falls fps knapp |
| `SpotLight` + `PointLight` + `BP_Lantern_C` | 39 + 13 + 50 | Mit Lumen an (~10–15 % Kosten) Schattenwurf nur bei Lichtern nahe der Wege; Rest „Cast Shadows“ aus |

Erst messen (`stat unit`, `stat gpu` im Dorf und am Waldrand), dann löschen. Vendor-Actors liegen in der Karte (im Repo), deshalb ist das rückgängig zu machen.

## 8. Übergabe: Reihenfolge für P6

1. **Vor 7e:** T3 MapSelectionVolume über das Tal; U4 (Schlafrolle als Respawn) mit S7even entscheiden.
2. **In den nächsten Koop-Handtest:** E1, E2, U5, U6, W1, F2 (zusammen ca. 15 Minuten, zwei Fenster).
3. **Bei Gelegenheit:** U2 Verband-Haltung; T4 LevelUpdater eintragen; T5 Wasser klären.
4. **Paket 8:** W2, R4, E4.
5. **Leistung (§7):** erst messen, dann Demo-Reste aufräumen.

Prüfung erneut ausführen: `ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_valley_basics.py" --project Ash`. Sie ist nur lesend; PASSED braucht Respawn-Punkte und einen Navigationsbereich, die übrigen Zeilen sind Hinweise.
