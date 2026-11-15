# Charakter und Welt getrennt speichern (Entwurf)

Stand: 10.11.2026. Status: Vorschlag, noch nicht entschieden, nichts gebaut. Ziel: unabhängige Gegenprüfung.

## Ziel
- Das Spiel kann allein oder gemeinsam gespielt werden.
- Niemand verliert Fortschritt.
- Wer mit einem Host gespielt hat, kann später allein mit seinem Charakter weitermachen.
- Später soll die Welt auch auf einem gemieteten Server laufen können, damit Spieler zu verschiedenen Zeiten spielen können. Das Datenmodell soll dafür nicht umgebaut werden müssen.

## Vorgaben von S7even
- Gemeinsam oder allein spielbar (Gespräch 10.11.).
- Keiner darf Fortschritt verlieren.
- Wer mit dem Host spielt und später ohne ihn weitermachen will, muss das können.
- Später: Server mieten, Welt darauf laufen lassen, Spieler zu unterschiedlichen Zeiten.
- Neuer Charakter: alles wieder auf Anfang. Ob nur der Charakter oder auch die Welt zurückgesetzt wird, ist noch offen.

## Lösung (Vorschlag)

**Zwei getrennte Speicherorte:**

| Teil | Wo | Inhalt |
|---|---|---|
| Charakter | lokal auf dem PC des Spielers, eine Datei je Charakter | Aussehen (AshFigurCode), Fertigkeiten, Inventar, Werte, Quest-Stand |
| Welt | Host-PC, später Server | gebaute Teile, Kisten, Tiere, Regionszustand (Siegel, Verderbnis), Weltereignisse |

- Der Charakter wird über eine **Charakter-ID** zugeordnet, nicht über die Steam-ID. Damit sind mehrere Charaktere je Spieler möglich.
- Vorbild: Valheim (Charakter-Datei lokal, Welt getrennt) und Enshrouded (Charakter lokal, Welt auf Host oder Server). Quelle: Hosting-Seiten und Fan-Guides, siehe Quellen unten.

**Ablauf:**
- **Beitritt:** Charakter wird aus der lokalen Datei geladen und an Host oder Server gemeldet.
- **Verlassen:** Charakter wird lokal gespeichert.
- **Allein weiter:** Charakter lädt in eine eigene Welt (neu oder als Kopie, noch offen).
- **Neuer Charakter:** neue Datei, Welt bleibt.
- **Alles auf Anfang:** neue Welt.

**Anschluss an UMPS:**
- Aussehen: wie im Entwurf u6.4 in `SAV_Customization` (siehe [u5-figur-Plan](../plans/2026-11-05-u5-figur.md)).
- Inventar, Fertigkeiten und Werte liegen heute im Welt-Stand (`S_PlayerSave` in `SAV_ServerData`). Sie müssten herausgelöst werden.

**Gelesener Stand (10.11., H:\ASH 146f4fe, im Editor nur gelesen, nichts gespeichert; Abschriften `H:/ASH/Saved/cw_dsl` und `u4b_dsl`):**
- **Zuordnung:** `SAV_ServerData.Players Save` ist eine Map Text → `S_PlayerSave`. Den Schlüssel liefert `BFL_OnlineSystem.GetPlayerUniqueID`: für den Host immer der feste Text `demo`, für Gäste die Steam-Kennung als Text, ersatzweise der Spielername. Folge: Wer eine Welt-Datei hostet, bekommt den Charakter des bisherigen Hosts; der bisherige Host fände als Gast seinen Charakter nicht wieder.
- **Felder von `S_PlayerSave`:** Inventar, Rüstung (Kopf, Maske, Brust, Weste, Beine, Füße, Rucksack), Halter, Stufe und Erfahrung, drei Fertigkeits-Zweige mit Punkten, freigeschaltete Fertigkeiten und Fähigkeiten, Werte (Leben, Durst, Hunger, Gift), Quest-Log, erledigte Quests, laufende Mission mit Fortschritt, Team-Mitglieder, Begleiter, `RespawnPoint`, `RespawnBuilding`, `Time`. Keine Position: geladen wird am Respawn-Punkt. Kein Aussehen.
- **Speichern:** kein Takt und kein Speichern beim Verlassen. Jede Änderung (Gegenstand dazu, weg, verschoben, benutzt, Haltbarkeit, Fertigkeit, Team, Bett) ruft `RequestSavePlayerSystems` am PlayerController. Der schreibt den ganzen Eintrag neu und stößt das Welt-Speichern mit 1 s Verzug an (`AsyncSaveGameToSlot`, eine Datei, keine Sicherungskopie). Beim Trennen wird nur die Figur entfernt.
- **Laden:** Die Welt-Datei lädt der Host einmal (`BPC_ServerSaveSystem.LoadSave`). Beim Erscheinen holt sich jede Komponente ihren Teil selbst über den Schlüssel: `BPC_PlayerComponent.SERVERLoadPlayer`, Inventar `SERVERLoadData`, Werte `InitializeStatComponent`, Erfahrung `SERVERInitialize`, Fertigkeiten `SERVERLoadSkillData`, Missionen `SERVERLoadMissionData`.
- **Wer zugreift (19 Stellen):** `BP_PlayerController` (einziger Sammel-Schreiber), `BPC_ServerSaveSystem`, `SurvivalGamemode` (reicht durch), `BPC_PlayerComponent`, `BPC_PlayerInventoryComponent`, `BPC_PlayerStatsComponent`, `BPC_Player_ExperienceComponent`, `BPC_SkillTreeComponent`, `BPC_MissionComponent`, `BPC_SocialSystem`, `BPC_CompanionComponent`, `BP_AIBase` (Begleiter), `BP_Bed` und `BPC_BuildingComponent` (Respawn-Punkt), `BPC_LobbyComponent` und `BP_LobbyPod` (Rüstung in der Lobby), `BPI_ServerSaveSystem`, `SAV_ServerData`, Karte `L_AshLobby`.
- **Aussehen:** `SAV_Customization` ist eine eigene Datei auf dem PC des Spielers mit `Customization Data` und `AshFigurCode` (`AC_AshFigur.FigurSpeichern` und `FigurLaden`, H:\ASH c795c9e). Sie ist schon vom Welt-Stand getrennt, aber eine je PC, nicht je Charakter.
- **Berichtigung 10.11. abends:** Die folgende Einschätzung war falsch. `BPC_SocialSystem` (18 Stellen), `BPC_BuildingComponent` und `BPC_LobbyComponent` lesen die Map `Players Save` direkt, nicht über die Schnittstelle. Der Schlüssel bleibt darum, wie er ist; Charaktere werden unter der Kennung ein- und ausgeparkt ([Plan](../plans/2026-11-10-speicher-umbau.md), „Aufgabe 3 neu“).
- **Aufwand (Einschätzung, überholt):** Alle Zugriffe laufen über zwei Schnittstellen-Funktionen (`GetPlayerSave`, `SetPlayerSave`) mit dem Schlüssel als Eingang. Das Herauslösen muss darum nicht 19 Stellen ändern, sondern drei: den Schlüssel (Charakter-ID statt `demo` oder Steam-Kennung), die Quelle beim Beitritt (Charakter-Datei des Spielers in die Map eintragen, bevor die Komponenten laden) und einen Rückweg beim Speichern (Eintrag zurück an den Spieler). Weltgebundene Felder (`RespawnPoint`, `RespawnBuilding`, Team, Welt-Quests) müssen beim Eintragen aus der Welt statt aus der Datei kommen. Ungeprüft: ob der Eintrag als ein Netz-Aufruf zum Gast passt (Größe bei vollem Inventar).

**Pause (entschieden, S7even 10.11.):** Das Spiel startet immer als Listen-Server, auch allein. Pause nur bei einem Spieler (GameMode erlaubt Pause nur bei Spielerzahl 1). Mit Gästen läuft das Spiel im Menü weiter. Tritt jemand bei, endet die Pause.

**Frühere Stände (entschieden, S7even 10.11.):** Je Welt und Charakter 10 Sicherungen im Wechsel plus Index (wie Enshrouded). Jeder Stand enthält Welt und Charakter-Kopie vom selben Zeitpunkt. Zurückholen in der Weltwahl: immer Welt und Charakter zusammen („Nur Welt“ entfällt, S7even 11.11., damit nichts verdoppelt wird). Dazu „Sicherung anlegen“ im Pausenmenü (benannt, wird nie überschrieben). Menü-Folgen: Charakterwahl vor Weltwahl, Spielstände-Seite wird Weltwahl.

**Reise-Grenze (entschieden, S7even 10.11.):** Mit dem Charakter reisen Ausrüstung (Waffen, Rüstung, Kleidung, Werkzeuge, getragen oder im Rucksack) und Können (Stufe, Fertigkeiten). In der Welt bleiben Vorräte und Rohstoffe (Essen, Tränke, Pfeile, Bauteile), Quest-Gegenstände, Bett und Grab. Das begrenzt Duplikate und Schummeln (Punkt 1 und 6), verhindert sie aber nicht. Der Host wählt je Welt eine von drei Stufen (entschieden, S7even 10.11.): „alles reist“, „Ausrüstung und Können“ (Voreinstellung), „nur Charaktere dieser Welt“ (Charakter bleibt wie heute im Welt-Stand). Prüfung beim Beitritt (entschieden, S7even 10.11.): nur der einfache Teil. Unbekannte Gegenstände und unmögliche Mengen werden aussortiert (auch nötig für alte Charakter-Dateien nach einem Update). Keine Prüfung, ob die Ausrüstung zur Stufe passt; später nachrüstbar, falls öffentliche Server kommen.

**Bau-Sicherheit:** Neues Speichern neben dem alten UMPS-Speichern bauen, altes erst nach bestandenem Zwei-Client-Test abschalten. Vorher Git-Tag als Rücksprung.

## Was nicht dazugehört
- Gast-Ablage für Gegenstände, die in der Welt des Hosts liegen (offen, siehe unten).
- Bau einer Dedicated-Server-Fassung (später, eigene Entscheidung).
- Quests und Fertigkeiten selbst (noch nicht gebaut).
- Änderungen an UMPS-Strukturen, bevor entschieden ist.

## Offene Fragen und Lücken

**Widersprüche zu bestehenden Regeln**
1. **Server-Autorität:** Die Ash-Regel lautet „alles server-autoritativ“ ([ash-slice-v2-design.md:84](2026-09-28-ash-slice-v2-design.md)). Ein lokaler Charakter heißt: Der Server vertraut den Daten des Clients für Inventar und Fertigkeiten. Das ist ein Cheat-Risiko im Koop und auf einem Server. Lösung offen.
2. **UMPS-Struktur:** Das Inventar gehört in UMPS zum Welt-Stand. Das Herauslösen bricht die UMPS-Speicherung. Die Trennung ist kein kleiner Schritt.

**Verlustrisiken**
3. **Lokale Datei:** PC-Wechsel, Neuinstallation oder Festplattenfehler lassen den Charakter verschwinden. Sicherung (Steam Cloud oder Export) ist nicht gelöst.
4. **Gast-Beitrag in fremder Welt:** Was der Gast in Kisten oder Bauten des Hosts gelegt hat, bleibt dort. Der Gast verliert den Zugriff, wenn der Host aufhört.
5. **Allein weiter:** Ein Charakter ohne seine alte Welt verliert Bezüge. Respawn-Bett, Grab-Beutel und Besitz von Bauten liegen in der Welt. Nach dem Wechsel zeigen sie ins Leere.
6. **Gegenstands-Duplikate:** Ein Gegenstand kann beim Wechsel gleichzeitig im Charakter und in der Welt sein (Ablage, Beutel, Schlafrolle). Das ist ein Dupe-Risiko.

**Technik**
7. **Zuordnung:** Gelesen (10.11.): Host fester Text `demo`, Gast Steam-Kennung, ersatzweise Spielername (siehe „Gelesener Stand“). Entschieden (S7even 10.11.): Rechte an Bauten und Team hängen am Steam-Konto, nicht an der Charakter-ID. Offen: ob der Host-Schlüssel `demo` dort durch die Steam-Kennung ersetzt wird ([Plan](../plans/2026-11-10-speicher-umbau.md), Aufgabe 1).
8. **Quest-Logik:** Entschieden (S7even 10.11.): Jede Quest ist Welt-Quest (Siegel, Bosse, NPCs, Region; Stand in der Welt, Hauptquests nur hier) oder persönlich (Tagebuch, Rezepte, Fertigkeiten, Lore; Stand im Charakter). Bedingungen fragen Welt-Dinge in der Welt ab, persönliche im Charakter. Welt-Abschluss gibt allen anwesenden Charakteren einen Tagebuch-Eintrag. Belohnung einmal je Charakter (Markierung im Charakter). Ist der Charakter weiter als die Welt, hilft er dort mit, ohne zweite Belohnung, und behält sein Wissen.
9. **Dedicated Server:** offen sind der Server-Build ohne Grafik, das Steam-Konto des Servers und die Lobby ohne Listen-Server.
10. **Mehrere Charaktere:** Entschieden (S7even 10.11.): mehrere Charaktere je Spieler. Reihenfolge: erst Charakter wählen, dann Welt bzw. Spielstand.
13. **Kartenaufdeckung (Vorschlag 12.11., nicht entschieden):** Aufgedeckte Karte und Karten-Wissen gehören in die Charakter-Datei, nicht in die Welt. Sonst sieht ein neuer Charakter in einer alten Welt die ganze Karte. Vorbild: Enshrouded speichert den Karten-Nebel in der Charakter-Datei (eigene Spielstände 10.11. gelesen). Offen: ob sie zur Reise-Grenze zählt (reist immer mit) oder je Welt getrennt liegt.
14. **Charakter-Eintrag in Stücken senden (Vorschlag 12.11., nicht entschieden):** Passt der Eintrag bei vollem Inventar nicht in einen Netz-Aufruf, wird er in Stücken mit Bestätigung an Host oder Gast geschickt und erst nach dem letzten Stück eingetragen. Hängt an der offenen Größenfrage unter „Aufwand“.
15. **Erst fertig speichern, dann Menü (Vorschlag 12.11., nicht entschieden):** Das Welt-Speichern läuft mit 1 s Verzug (`AsyncSaveGameToSlot`). „Back to menu“ und „Quit“ warten, bis ein laufendes oder angestoßenes Speichern fertig ist. Vorbild: Enshrouded lässt das Menü erst zu, wenn alle Spielstände freigegeben sind.
16. **Kaputter Stand → Sicherung anbieten (Vorschlag 12.11., nicht entschieden):** Lädt der neueste Stand nicht (Datei fehlt, leer oder unlesbar), bietet das Spiel von selbst die letzte gute der zehn Sicherungen an, statt mit Fehler stehen zu bleiben.
17. **Verbindung reißt beim Laden (Vorschlag 12.11., nicht entschieden):** Ist der Host weg, während der Gast lädt, führen `NetworkError` und `TravelError` der GameInstance mit klarer Meldung zurück ins Hauptmenü. In Ash ungeprüft.
18. **Standard-Rolle für Gäste je Welt (Vorschlag 12.11., nicht entschieden, gehört zu Punkt 7 und Aufgabe 10 Bau-Rechte):** Feld in New World und Welt-Einstellungen, z. B. „Guests may: build and open chests / only open chests / only look“. Vorbild: Enshrouded legt die Rolle neuer Gäste je Welt fest.
19. **Spielstände nach Updates umwandeln (Vorschlag 12.11., nicht entschieden):** Versionsnummer in jeder Charakter- und Welt-Datei. Alte Stände werden vor dem Menü umgewandelt, das Original bleibt als Kopie liegen. Vorbild: Enshrouded wandelt vor dem Menü um und hebt die Originale in einem eigenen Ordner auf. Spätestens vor Early Access nötig. Ergänzung: Versionsnummer je Teil (Aussehen, Inventar, Fertigkeiten, Welt), nicht nur je Datei; dann wird nach einem Update nur der geänderte Teil umgewandelt. Vorbild: Enshrouded führt je Abschnitt eine eigene Schema-Nummer (Enshrouded-Doku §7.2).

**Quellen-Lage**
11. Die Aussagen zu Enshrouded und Valheim stammen aus Hosting-Seiten und Fan-Guides. Die Entwickler-FAQ habe ich nicht selbst gelesen. Die Format-Angaben zu Valheim nach Version 1.0 widersprechen sich.
12. Erledigt (10.11.): Die UMPS-Speicher-Graphen sind im Editor gelesen, Ergebnis unter „Gelesener Stand“. Nicht gelesen: Verhalten über echtes Steam mit zwei Rechnern.

**Prüffragen für den Gegenchecker**
- Gibt es eine Lösung für Duplikate und Cheats, die ohne Server auskommt?
- Ist der Verlust bei einem PC-Wechsel ohne Sicherung akzeptabel?
- Reicht „neue Welt“ für das Weiterspielen allein, oder muss eine Kopie der Welt entstehen?
- Passt „ein Charakter pro Stand“ zum Ziel „mehrere Charaktere“?

## Reihenfolge (entschieden, S7even 10.11.)
1. MetaHuman-Integration abschließen (U5 läuft, Handtest zuerst).
2. Charakter-Editor (baut auf der fertigen Figur auf).
3. Speicher-Umbau: Charakter-Datei, Charakter-ID als Schlüssel, Eintragen beim Beitritt, Rückweg beim Speichern, Sicherungen. Davor Git-Tag, danach Zwei-Client-Test; die Lobby (Rüstung aus dem Welt-Stand) zieht mit um.
4. Hauptmenü: erst Charakterwahl, dann Weltwahl mit Reise-Stufen und Sicherungen; Pause nur allein. Entwurf ohne Editor ist vorher möglich.

## Nächste Schritte (nicht gebaut)
1. Entscheidungen zu Punkt 1, 3, 5 und 10.
2. Erledigt 10.11.: Lesen der UMPS-Speicher-Graphen (`BPC_ServerSaveSystem`, `S_PlayerSave`) im Editor, ohne Änderung.
3. Prüfung mit zwei Clients, bevor etwas gebaut wird.

## Quellen
- Enshrouded: [Gamevault Save-Guide](https://gamevault.in/save-guide), [GameServerKings](https://www.gameserverkings.com/knowledge-base/enshrouded/how-to-play-with-friends/), [FreakHosting Quest-Fortschritt](https://help.freakhosting.com/games/enshrouded/quest-progression-shared-vs-personal). Alle drei sind Hosting- oder Fan-Seiten.
- Valheim: [Winternode](https://winternode.com/blog/valheim/how-to-transfer-valheim-world), [GameServerKings Speicherort](https://www.gameserverkings.com/knowledge-base/valheim/valheim-save-location/), [Physgun](https://physgun.com/blog/game-hosting/valheim/valheim-save-file-location/).
- Ash intern: [umps-fenster-anbindung.md](../../reference/umps-fenster-anbindung.md), [umps-doku.md](../../reference/umps-doku.md), [ash-slice-v2-design.md](2026-09-28-ash-slice-v2-design.md), [Entscheidung 0011](../../decisions/0011-umps-als-grundlage.md).

## Aus STAND übernommen (15.11.2026)

- **Enshrouded-Bericht zu Menü, Einzel- und Mehrspieler (12.11.):** Abgleich mit Ash: fast alles schon entschieden oder gebaut. Zwei Vorschläge im [Trennungs-Entwurf](superpowers/specs/2026-11-10-charakter-welt-trennung-design.md) als Punkt 13 (Kartenaufdeckung in die Charakter-Datei) und 14 (Charakter-Eintrag in Stücken senden), beide nicht entschieden. Nachtrag: Punkte 15–19 dort (erst fertig speichern, dann Menü; kaputter Stand → Sicherung; Abbruch beim Laden; Gast-Rolle je Welt; Umwandeln nach Updates), 13–14 im [Hauptmenü-Entwurf](superpowers/specs/2026-11-10-hauptmenue-ablauf-design.md) (Log-Zeilen, Sortierung). Alles Vorschläge. Zweiter Nachtrag aus `G:\ReaAnalyse\ENSHROUDED_PREGAME_DOKU.md`: „zuletzt gespielt“ als eigenes Feld (Punkt 14), Versionsnummer je Teil (Punkt 19).
