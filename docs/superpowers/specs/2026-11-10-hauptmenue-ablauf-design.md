# Hauptmenü: Ablauf und Struktur (Entwurf)

Stand: 10.11.2026. Status: Struktur entschieden, Einzelfragen offen, nichts gebaut. Gehört zu [Charakter und Welt getrennt speichern](2026-11-10-charakter-welt-trennung-design.md), Schritt 4 der Reihenfolge. Bilder: [Ash Hauptmenü Ablauf](https://claude.ai/artifact/EtP9YwMNVjNA4UZmRDVn6V).

## Ziel
Das Hauptmenü führt mit wenigen Klicks dorthin, wo der Spieler hinwill, auch mit mehreren Charakteren und mehreren Welten. Es bleibt im Aufbau und Stil der gebauten Menüs.

## Vorgaben von S7even
- Mehrere Charaktere je Spieler, jeder als eigene Datei (10.11.).
- Die Charakter-Erstellung zieht aus dem Lager ins Hauptmenü um (10.11.).
- Stil und Bauweise wie die vorhandenen Menüs: „nach dem alten Muster“, „schön clean“ (10.11.).
- Menüs werden nur geklickt, keine Tasten-Kästchen (08.11.).
- Texte zuerst Englisch, Deutsch als Übersetzung (09.11.).
- Struktur „nach Absicht“ gewählt (10.11., Vorschlag 3 von drei Bäumen).
- Urteile zur Bild-Seite (10.11. abends, alle acht Bilder „Ändern“):
  - Überschriften groß, alles Nebensächliche kleiner: Untertitel, Unterzeile mit Spielstand, Tag und Uhrzeit, „not ready yet“, Wertzeilen.
  - Characters: im Bild nur der eine Charakter, mit schönem Hintergrund.
  - Appearance: Editor ähnlich dem alten Ash, aber im neuen Stil. Die Figur steht allein, der Blick liegt auf ihr.
  - New World: etwas kleiner und übersichtlicher.
- Zweite Runde (10.11. abends, Fassung 6): Hauptmenü, Worlds, New World, Backups, Join Co-op und Characters „Passt“. Die Regel dazu: Groß und hell ist nur, was man anklicken kann, dazu die Überschriften. Klein und grau ist alles, was nur Zusatzinfo ist (S7even zum Hauptmenü: „Runa – Ashen Vale kleiner. Das meinte ich“).
  - Appearance „Ändern“: Im Editor steht der Charakter separat auf einer eigenen Karte, nicht im Lager.
  - Lager „Ändern“: „Diese kann man schön machen.“ Die Szene soll schön gestaltet werden; was genau, ist noch zu klären (Frage 11).
- Folge für den Bau: Die gebauten Menüs tragen die Pixelwerte der Vorgabe als Punkt ein und sind damit ein Drittel größer. Die neuen Seiten nehmen für Nebentexte die Pixelwerte (Unterzeile 12–13, Wertzeilen 13–14, Zeile unter dem Namen 15) und für Überschriften größere Werte (Fenstertitel 24, Name im Fenster 38). Ob die schon gebauten Menüs nachgezogen werden, ist offen (Frage 10).

## Lösung

### Struktur (entschieden)
```
Hauptmenü                  (unten rechts: der gewählte Charakter)
├─ Continue                → Spiel
├─ Worlds                  (ersetzt New Game und Load)
│  ├─ Welt wählen          → Enter → (Lager) → Spiel
│  ├─ New World
│  └─ Backups
├─ Join Co-op              (bleibt, wie gebaut)
│  └─ Friends · Open Worlds · Code → Join → (Lager) → Spiel
├─ Characters              (neu)
│  ├─ Choose
│  ├─ New Character        → Aussehen
│  └─ Appearance · Delete
├─ Configuration
└─ Quit
```
- Das Band behält sechs Einträge. Jeder liegt eine Ebene tief.
- Der gewählte Charakter ist gemerkt. Er steht unten rechts im Hauptmenü und in der Unterzeile von Continue. Mit ihm betritt man Welten und tritt bei; die Hauptknöpfe nennen ihn („Enter as Runa“, „Join as Runa“).
- Erster Start ohne Charakter: Jeder Einstieg öffnet zuerst das Aussehen-Fenster und führt danach dorthin weiter, wo man hinwollte.
- Esc geht überall genau eine Ebene zurück.

### Seiten und ihr Muster
| Seite | Gebaut nach | Neu daran |
|---|---|---|
| Worlds | Spielstände-Seite (`WBP_AshSaveWindow`, `WBP_AshSaveRow`) | Reiter entfallen; rechts Reise-Regel, „left here“, letzte Sicherung; Knöpfe Backups, Settings, New World |
| New World | Einstellungen (`WBP_AshSettingRow`, Erklärung rechts) | Weltname, „Guests may bring“ (drei Stufen), „Who may join“ |
| Backups | Spielstände-Seite | zehn automatische, benannte golden; „World only“ und „World and character“ |
| Join Co-op | gebaute Koop-Seite (`WBP_AshCoop`, `WBP_AshWorldRow`) | Reise-Regel je Zeile; rechts, was mitkommt und was zurückbleibt |
| Characters | Spielstände-Seite | Liste der Charakter-Dateien; rechts Figur, Können, Ausrüstung |
| Appearance | gebautes Fenster `WBP_AshCharacterPick`, Fenster im Goldrahmen rechts | eigener Platz auf der Lager-Karte, Figur allein links der Mitte; Namensfeld statt Steam-Name (falls entschieden); Aufruf aus Characters statt aus dem Lager |
| Lager | gebautes Lager | Eintrag Appearance entfällt |

Bauweise: Abschnitte in `Tools/u4b_menue.py` bzw. Folgeskript nach dem Muster von `Tools/u5_u6_05_fenster.py`, Bausteine `WBP_AshWindowFrame`, `WBP_AshMenuItem`, Hilfsfunktionen `knopf`, `wert_zeile`, `rahmen_um`. Neue Seiten mit der mittigen 16:9-Fläche (`Mitte169`), ohne Tasten-Kästchen, Texte über `ST_AshUI`.

### Lager
Vorschlag, noch nicht bestätigt: Das Lager erscheint nur, wenn die Welt für andere offen ist. Solo-Welt und Beitritt in eine laufende Welt führen direkt ins Spiel.

## Was nicht dazugehört
- Die Speicher-Logik dahinter ([Plan Speicher-Umbau](../plans/2026-11-10-speicher-umbau.md)).
- Pausenmenü im Spiel, außer dem Knopf „Create backup“ (Speicher-Umbau, Aufgabe 8).
- Dedicated Server, Steam Cloud.

## Entscheidungen (S7even 11.11., Fragen-Seite https://claude.ai/artifact/4YqaDicuyzv3TvueF4yeo2)
Alle Punkte sind von S7even beantwortet.
- Editor-Karte: **entschieden von S7even 11.11.:** Feuerstelle, ein kleines Haus aus dem House-Forge-Paket, ein paar Bäume, „bisschen Kulisse halt“. Die Figur steht allein davor.
- Lager: **entschieden von S7even 11.11.:** Kulisse schön gestalten, die Figuren stehen im Halbkreis um das Feuer, Tageslicht, ein Haus aus dem House-Forge-Paket.
- **Eine Karte, zwei Plätze (entschieden von S7even 11.11.):** Lager und Editor liegen auf derselben Karte `L_AshLobby`. Der Editor-Platz ist eine eigene Ecke neben dem Feuer mit einem Standplatz für eine Figur und eigener Kamera; keine zweite Karten-Datei, kein Laden zwischen Characters, Appearance und Lager.
- **Licht über Ultra Dynamic Sky (Hinweis S7even 11.11.):** Der Himmel wird einmal auf der Karte gesetzt, mit fester Uhrzeit (vorerst früher Nachmittag), und gilt für beide Plätze. Die Lager-Karte nutzt den Himmel heute noch nicht (in der Kartendatei kein Verweis, dafür vier feste Lichter; nicht im Editor geprüft).
- Jeder Charakter hat einen frei wählbaren Namen, vorbelegt mit dem Steam-Namen.
- Delete gibt es, mit Rückfrage. Die Datei wird beiseitegelegt (`CHAR_<Id>_DELETED`), nicht gelöscht.
- Die Reise-Regel einer Welt ist später änderbar, ebenso „Who may join“ (S7even wählt „jederzeit änderbar“, abweichend vom Vorschlag). Beides in den Welt-Einstellungen. Bekannte Folge: Ein Host kann die Regel kurz lockern, um Sachen hereinzuholen.
- **Warnung vor dem Beitritt (S7even 11.11., „wichtig“):** Bleibt etwas zurück, kommt eine Rückfrage, die klar sagt, dass die Ressourcen nicht mitkommen, und rät, sie vorher abzulegen: „20 Wood and 6 Bread will not come with you. They stay in Ashen Vale. Store them in a chest first if you want them safe.“ Knöpfe „Join anyway“ und „Back“. Bleibt nichts zurück, kommt keine Rückfrage. Dieselbe Warnung steht als Zusatzinfo rechts im Fenster. Zur Technik: Die Vorräte werden nicht gelöscht, sie bleiben im Rucksack des Charakters in jener Welt; für den Spieler sind sie aber weg, solange er woanders spielt.
- Vorgewählt ist beim Anlegen einer Welt immer die mittlere Regel „Ausrüstung und Können“ (S7even 11.11.: „nimm 2“).
- Sicherungen holen immer Welt und Charakter zusammen zurück. „World only“ entfällt (S7even 11.11., ändert die Entscheidung vom 10.11.), damit nichts verdoppelt wird.
- Lager nur bei offener Welt.
- Band: Continue, Worlds, Join Co-op, Characters, Configuration, Quit.
- Continue bei nicht erreichbarer Freundes-Welt: grau mit Grund, darunter die letzte eigene Welt.
- Gebaute Menüs werden nach den neuen Seiten auf die kleineren Nebentexte nachgezogen.

## Offene Fragen
1. Reihenfolge der sechs Einträge: Characters weiter oben?
2. Delete in Characters anbieten oder weglassen?
3. Bekommt jeder Charakter einen frei wählbaren Namen (statt Steam-Name)?
4. Welt-Einstellungen später änderbar, oder Reise-Regel nach dem Anlegen fest?
5. Rückfrage vor dem Beitritt, wenn Vorräte zurückbleiben?
6. Mittlere Reise-Stufe vorgewählt, auch bei „Nobody“?
7. „World only“ beim Zurückholen sichtbar lassen (kann Gegenstände verdoppeln)?
8. Lager nur bei offener Welt?
11. Lager: Was heißt „schön machen“ (Kulisse, Licht, Aufstellung der Figuren, Feuer)?
12. Eigene Karte für den Editor: welche Kulisse (z. B. Siegelwand, Feuerstelle bei Nacht, neutraler Raum)?
10. Sollen die schon gebauten Menüs (Hauptmenü-Band, Spielstände, Koop, Lager) dieselben kleineren Nebentexte bekommen?
9. Continue, wenn die letzte Welt einem Freund gehört, der nicht online ist: grau mit Grund und Rückfall auf die letzte eigene Welt (Vorschlag).
13. Vorschlag 12.11. (aus Enshrouded-Bericht, nicht entschieden): Jeder Menüwechsel und jeder Startschritt schreibt eine Zeile mit Namen ins Log, z. B. `[AshMenu] Go to Worlds` und `[AshStart] Join → Lobby → Load → Ready`. Dann zeigt `Ash.log`, wo ein Beitritt hängt; hilft auch den Prüfskripten.
14. Vorschlag 12.11. (nicht entschieden, klein): Worlds nach „zuletzt gespielt“ sortieren und die Spielzeit in der Zeile zeigen. „Zuletzt gespielt“ ist ein eigenes Feld, gesetzt beim Verlassen oder Speichern im Spiel; Datei- oder Erstellungszeit taugt nicht, weil Sicherungen und Umwandeln die Datei auch ändern (Enshrouded-Doku §8.4: dort ist der Zeitstempel im Welt-Kopf die Erstellungszeit). Später vielleicht Schwierigkeits-Vorgaben je Welt (Default, Relaxed, Hard, Custom).

## Quellen
- Vorbilder und Spielerwünsche (10.11. gesucht): Valheim (Kette Charakter → Welt, Mod „SkipMenu“ überspringt sie: [Nexus Mods](https://www.nexusmods.com/valheim/mods/813)), Terraria (Einstieg nach Absicht: [Wiki](https://terraria.wiki.gg/wiki/Guide%3ASetting_up_Steam_Multiplayer)), Enshrouded (Play → Private / Host / Join: [GameServerKings](https://www.gameserverkings.com/knowledge-base/enshrouded/how-to-play-with-friends/)), Wunsch nach Continue mit letztem Charakter ([Icarus](https://icarus.featureupvote.com/suggestions/340055/suggestion-continue-button-on-main-screen)), Menü-Leitfaden ([Kotaku](https://kotaku.com/the-ten-commandments-of-video-game-menus-5955855)). Echte Forum-Diskussionen zur Frage „Charakter vor Welt“ wurden nicht gefunden.
- Bauweise der vorhandenen Menüs: `Tools/u4b_menue.py`, `Tools/u4a_a3.py`, `Tools/u5_u6_05_fenster.py`, [Interface-Vorgabe HUD](../../proposals/2026-10-06-interface-vorgabe-hud.md) §3a/§3b, [U4b-Bericht](../../analysis/2026-11-08-u4b-bericht.md).
