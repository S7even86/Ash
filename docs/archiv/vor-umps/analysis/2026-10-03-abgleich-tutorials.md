# Abgleich: Tutorial-Wissen gegen das, was in Ash schon gebaut ist (03.10.2026)

Quelle: [esrpg-community-wissen.md](../../../archiv/esrpg/esrpg-community-wissen.md) (Discord-Tutorials und Videos, ausgewertet von der
Session „Fragen“) gegen den Stand nach Paket 7a. Wunsch S7even: „Vergleiche sie auch mit dem vorhandenen nach Verbesserungen
und Logik“.

Bewertung: **✓ passt** (wir machen es schon so oder besser) · **⚠ Lücke** (Tutorial zeigt einen Fehler oder eine Sperre, die
uns fehlt) · **→ später** (betrifft ein späteres Paket, dort einplanen).

## Kampf (gebaut in 7a)

| # | Tutorial sagt | Ash heute | Bewertung | Aktion |
|---|---|---|---|---|
| 1 | Rolle gesperrt beim Schwimmen, Fallen, Blocken, Zielen, Übergewicht (`pmJIRqKzI_U`) | `AC_AshDodge` sperrt nur: tot, zu wenig Ausdauer, Abklingzeit, Angriff. **Rolle geht in der Luft und im Wasser** (war schon als Kleinigkeit notiert) | ⚠ Lücke | **Behoben 03.10.:** Sperre in der Luft, im Wasser und bei Übergewicht. Blocken bleibt erlaubt (Rolle aus dem Block heraus = fordernd-fair, Ruling); Zielen kommt mit dem Bogen (7c). |
| 2 | Treffer-Reaktion bei jedem Treffer → Stunlock; Abklingzeit nötig (`1371518929498935448`, `mjbfJkEDqvQ`) | Jeder nicht geblockte Treffer spielt eine Reaktion von ca. 1,7 s. Drei Banditen könnten den Spieler dauerhaft festhalten. | ⚠ Lücke | **Behoben 03.10.:** `HitReactCooldown` 2,5 s am Spieler – innerhalb der Zeit kostet ein Treffer Leben, startet aber keine neue Reaktion. Für Banditen in 7b genauso. |
| 3 | I-Frames über `Can Be Damaged` (`1209543505056239658`) | Genau so (`DodgeIFrames` 0,3 s, danach `bCanBeDamaged = IsAlive`) | ✓ | – |
| 4 | Koop-Muster Eingabe → Run on Server → Multicast (`D3v2G76RroI`) | Rolle: Taste → Server-Befehl → `TryPlayMontageOrAnimation` (Multicast) | ✓ | – |
| 5 | Eigene Notifies, die Werte ändern, nur mit Autorität (`1278516253023277220`) | 7a hat keine eigenen Notifies; Ausdauer/Schaden laufen in Server-Funktionen | ✓ | Regel für 7b–7e (Angriffs-Montages der Banditen) |
| 6 | Treffer läuft auf dem Server, `LocalActors` = jeder nur einmal je Schlag | Unser Block/Parieren hängt im Server-Schadensweg (`CheckBlocking`) | ✓ | – |
| 7 | Treffer-Partikel über repliziertes Ereignis | nicht gebaut | → später | 7c (Waffen) |
| 8 | Ansicht (Ich-/Schulter-Sicht) im Spielstand speichern (`1407010084198027284`) | `SetFirstPerson(bNew, bSave)` speichert in `BP_GameSave_Settings` | ✓ | – |
| 9 | Audio-Listener auf die Figur statt auf die Kamera (`1436222137953157170`) | Listener an der Kamera (Standard) | Idee | nach Spieltest; in Ich-Sicht ohne Unterschied |
| 10 | ESRPG hat kein Lock-on, Eigenbau | `AC_AshLockOn` (03.10. Ruckeln behoben) | ✓ | – |
| 11 | Aim Offset: Oberkörper folgt dem Blick (`CKWwUwU1r54`) | fehlt | Idee | nach 7f (Aufgabe 10 der Auswertung) |
| 12 | Additive Animationen nach Retarget prüfen (`aRb1utOenqI`) | Rolle/Treffer sind nicht additiv | ✓ | bei jeder weiteren ESRPG-Animation prüfen |

## Banditen (7b, noch nicht gebaut) – fließt in den 7b-Plan

| # | Tutorial sagt | Folge für den Plan |
|---|---|---|
| 13 | Construction Script der Basis im Kind ohne Parent-Aufruf überschreiben | Banditen-Kinder: eigener UCS ohne Randomisierung, eigenes Mesh/ABP |
| 14 | Seit 5.6 läuft ein Override von `Character Init` im Kind nicht → BeginPlay | Init-Logik der Banditen in BeginPlay (über eigenes Bauteil, kein Parent-Graph) |
| 15 | KI zielt auf die Füße / schlägt ins Leere, wenn von hinten ausgelöst (`1257607300047310848`) | im 7b-Handtest gezielt prüfen, Fix aus dem Discord bereithalten |
| 16 | Bogenschützen-KI: keine Community-Lösung | Lesung 03.10. (esrpg-intern §8): ESRPG-Bogen-Baum hält Abstand über Werte – Eigenbau nur für 10–20 m und Sichtweite |
| 17 | Spawnpunkt überschreibt Fraktion; `SettingsHandle` überschreibt alle Instanzwerte | Spawnpunkte ohne `SettingsHandle` oder mit eigener Tabellenzeile |
| 18 | Startausrüstung über `StartingEquipmentHandle` | Banditen-Waffen über Tabelle, nicht über Zufall |

## Welt, Koop, Speichern

| # | Tutorial sagt | Ash heute | Bewertung | Aktion |
|---|---|---|---|---|
| 19 | Gefällte Foliage-Bäume verschwinden auf Clients nicht (`1412158618211586219`) | Foliage-Manager für World Partition neu geschrieben, „Baum beim Mitspieler doppelt“ behoben (`check_foliage_resources.py`) | ✓ (Koop-Handtest offen) | Handtest Fällen im zweiten Fenster |
| 20 | Lagerfeuer-Timer laufen nach dem Laden doppelt (`BP_FuelGeneratorComponent`) | Banditenlager-Feuer ist ein Dauerfeuer; Speichern/Laden nicht getestet | ⚠ Risiko | in Paket 8 (Speichern) prüfen |
| 21 | ESRPG-Speichern ist nicht World-Partition-fest | bekannt | → Paket 8 | früh testen |
| 22 | Mindestens 2 Respawn-Punkte, `BP_MapSelectionVolume` für Karte/Minikarte | nicht geprüft | → Paket 8 | in die Checkliste „Spielschleife“ |
| 23 | Navigationsnetz Voraussetzung für KI und Spawnpunkte | Tal hat eins; **Testkarte hatte keins** (KI stand still, 03.10. gefunden) | ⚠ Lücke | Testkarte bekommt einen Navigations-Bereich (7b) |
