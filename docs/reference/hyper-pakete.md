> Stand 01.10.2026 - lesende Analyse der Kopien unter `F:/UnrealAssets/Templates/Hyper` (nicht lizenziert, nichts davon ins Projekt) - Workflows wf_7b315a51 (22 Agenten, gegengeprueft) und wf_55b333ff (stueckweises Abbauen, siehe Abschnitt am Ende).

# Hyper-Pakete für Ash: Abschlussbericht

**Kurz erklärt:**
- **Replikation:** Der Server schickt den Spielzustand an alle Mitspieler.
- **RPC:** Ein Funktionsaufruf über das Netzwerk.
- **Hyper-Kern:** Der gemeinsame Unterbau, der in jedem Hyper-Paket steckt (Inventar, Bewegung, UI, Texturen).
- **ESRPG:** Easy Survival RPG, die Basis von Ash.

---

## 1. Kurzfazit

- **Keins der 11 Hyper-Pakete lohnt sich für Ash als Kauf.** Empfohlene Käufe: **0 €**.
- ESRPG kann den Kern jedes geprüften Pakets schon. Die Umsetzung in ESRPG ist meist koop-fester: sie speichert, nutzt RepNotify (eine Meldung bei geänderten Werten) und prüft auf dem Server.
- Jedes Hyper-Paket bringt einen zweiten Unterbau mit: eigenes Inventar, eigene Attribute, eigene Bewegung und eigene Eingaben. Dazu kollidieren die Trace-Kanäle: Ash belegt die Kanäle 1–9, Hyper braucht 1, 2 und 6–18. Beides zusammen passt nicht in ein Projekt.
- Ein Kauf liefert heute **v4**, nicht die geprüfte v2. v4 ist eine andere Architektur, und Hyper sagt selbst, dass man V3 und V4 nicht mischen soll.
- Wirklich nützlich sind etwa 25 Ideen. Sie lassen sich in ESRPG in Stunden bis 2 Tagen selbst bauen.
- Der einzige vertretbare **Notkauf**: Outliner v4 für 10 USD direkt bzw. 15,74 € auf Fab. Nur falls der eigene Umriss-Shader für die Mana-Sicht nicht klappt.
- Alle 11 Pakete einzeln auf Fab (Personal-Lizenz) würden 488,25 € kosten.

**Wichtig:** Die Kopien auf F: sind nicht lizenziert. Vor einem Kauf darf nichts davon ins Projekt, auch keine Texturen, Animationen oder Sounds. Nach einem Kauf nur den Fab-Download (v4.05 für 5.8) verwenden, nicht die alten Kopien von der Platte.

---

## 2. Übersicht aller 11 Pakete

Preise: Fab, Personal-Lizenz, Euro inkl. 19 % MwSt.

| Paket | Preis | UE-Version | passt zu Roadmap-Paket | was ESRPG schon kann | Empfehlung |
|---|---|---|---|---|---|
| Combat Framework | 84,02 € (direkt 199,99 USD) | Platte: 5.0-Format, zuletzt in 5.2.1 geöffnet. Fab: 5.0–5.8 (v4.05) | 7 | Kombos, Blocken mit Block-Bruch, Schadensarten, Resistenz, Krit, Ausdauer (heißt dort „Energy“), Bogen, Armbrust, Wurfwaffen, reichere KI | **nur Ideen** |
| Equipment Manager | 47,25 € | Platte: 5.0-Format. Fab: 5.0–5.8 | 7 | 6 Slots, Mesh-Tausch per Leader Pose mit Replikation, Rüstung, Haltbarkeit, Vorschau | **überspringen** |
| Building System | 105,04 € | Platte: 5.0-Format (Projekt 5.1). Fab: 5.0–5.8 | 8 | Snapping im 300-cm-Raster, Upgrade, Reparatur, Chaos-Zerstörung, Codeschloss, Totem-Claim, Sperrzonen, Radialmenü, Speichern | **nur Ideen** |
| Choppable Trees | 31,49 € | Platte: 5.0-Format. Fab: 5.0–5.8 | 5 / 13 | Haltbarkeit, Loot, Respawn, Speichern, Rücksetzen nach 60 s, Woodcutting-Skill, Werkzeugtyp Beil | **nur Ideen** |
| Mineable Rocks | 31,49 € | Platte: 5.0-Format (Projekt 5.2). Fab: 5.0–5.8 | 5 / 13 | Stufen-Abbau mit RepNotify, Loot pro Stufe, Respawn, Speichern, Miner-Skill | **nur Ideen** |
| Interactive Foliage | 31,49 € | Platte: 5.0-Format, teils UE4. Fab: 5.0–5.8 | 5 / 10 | Collectables mit Speichern, Tausch Instanz zu Actor, Wind, Grasbiegung | **nur Ideen** |
| Swimming System | 31,49 € | Platte: 5.0-Format (Projekt 5.1). Fab: 5.0–5.8 | (6) | Schwimmen, Tauchen, schnelles Schwimmen, Sauerstoff, Tod im Wasser; Animationen schon auf MetaHuman umgezielt | **überspringen** |
| Scalable Interaction | 20,99 € | Platte: 5.0-Format, entpackt unvollständig. Fab: 5.0–5.8 | 12 / 13 | Kamera-Trace, Client-Server-Weg, Interface an über 40 Objekten, HUD-Text mit Taste, Weltmarker | **nur Ideen** |
| Outliner & Symbol | 15,74 € (direkt 10 USD) | Platte: 5.0-Format, entpackt unvollständig. Fab: 5.0–5.8 | 10 / 13 | Weltmarker (BP_Mark), aber **kein Umriss/Outline** | **nur Ideen** (10-USD-Notkauf vertretbar) |
| Skill Level Manager | 42,00 € | Zip, 5.0-Format. Fab: 5.0–5.8 | 9 | Charakter-XP, Skillpunkte, Woodcutting- und Miner-Skill, XP-Popup, Toast-Meldungen | **überspringen** |
| Attribute Manager | 47,25 € | **nicht geprüft** (nur Fab-Daten): 5.0–5.8, v4 braucht GameplayStateTree | 6 | Hunger, Durst, Ausdauer, Sauerstoff, Statuseffekte. Ash hat Temperatur und Müdigkeit schon gebaut | **nicht geprüft**, Tendenz überspringen |

---

## 3. Die Pakete im Einzelnen

### 3.1 Combat Framework (Roadmap-Paket 7)

**Nützliche Mechaniken:**
- **Lock-on (Zielerfassung), Wert mittel.** Sphere-Trace leicht nach vorn versetzt, Ziele mit dem Tag „CanBeLocked“, Abbruch ab einer Distanz, Strafe-Bewegung, Markierung am Ziel. ESRPG hat das nicht, die Ash-Spec auch nicht. Nachbau in ESRPG: 1–2 Tage.
- **Trefferreaktion nach Richtung, Wert mittel.** Der Trefferwinkel wird auf vorn, hinten, links oder rechts abgebildet. Je nach leichtem, schwerem oder Betäubungs-Treffer läuft eine eigene Montage, danach folgt eine kurze Angriffssperre. ESRPG gibt die Trefferrichtung zwar mit, wertet sie aber nicht aus. Nachbau: 0,5–1 Tag.
- **Block nur von vorn, Wert gering** (die Gegenprüfung hat „mittel“ korrigiert). ESRPG prüft beim Blocken keine Richtung. Ein Dot-Produkt reicht, 2–4 Stunden. Dazu passt: Ein geblockter Treffer bricht den Angriff des Gegners ab. Das ist eine gute Basis für das geplante Parier-Taumeln.
- **Weitere kleine Ideen:**
  - Getrennte Listen für leichte und schwere Angriffe. ESRPG hat keine schweren Angriffe.
  - Statuseffekt bei Treffer, z. B. Blutung durch Banditenklingen.
  - Erst die Todesmontage, dann Ragdoll.
  - „Im Kampf“-Timer, etwa für Kampfmusik oder als Sperre für Schlafen und Speichern.

**Was HCF fehlt, also genau die Kernstücke von Paket 7:** Parieren, Ausdauerkosten, Ausweichen in 4 Richtungen mit Unverwundbarkeits-Frames. Es gibt nur eine einzige Vorwärtsrolle.

**Assets:** Etwa 115 Nahkampf-Animationen auf dem Manny-Skelett, vermutlich aus Paragon und Lyra. Waffen mit MOBA-Optik ohne Nanite. Überwiegend Lyra-Sounds. Du besitzt schon Close Combat Animset, Dodge It, Did it hit (Treffer über Waffen-Sockets, besser als die Box-Abfrage von HCF), Slay, GASP und Third Person Archery. Das HCF schließt auch die Lücke „Schwert-und-Schild-Animset“ nicht: es hat nur eine Idle und eine Block-Pose.

**Mehrspieler:** Für Listen-Server gebaut, aber nicht streng serverautoritativ. Beim Fernkampf meldet der Client den Treffer, und der Server übernimmt ihn. Sounds und Montagen laufen über viele Reliable-Multicasts, also zuverlässige Nachrichten an alle. Vor allem bringt das Paket einen zweiten replizierten Charakter-Stack neben ESRPG mit.

**Risiken:**
- Gekauft wird v4: 79,99 USD auf Fab, Common UI ist Pflicht. Das ist eine andere Fassung als die v2 auf der Platte.
- Versionssprung vom 5.0-Format nach 5.8. Betroffen sind MatineeCameraShake, PawnSensing und das Beta-Plugin NiagaraFluids.
- Die Logik lässt sich nicht herauslösen. Sie hängt an Equipment, Extended Movement, Outliner und Attribute Manager.

**Ideen ohne Kauf:** alle oben genannten. Lock-on und Trefferrichtung bringen dem Kampfgefühl am meisten.

### 3.2 Equipment Manager (Roadmap-Paket 7)

**Mechaniken:**
- **Latentes Ausrüsten:** Die Waffe hängt erst beim Anim-Notify an der Hand. ESRPG hat das Grundbaustück schon, nämlich `BP_NotifyState_SetWeaponSocket`. Es fehlen nur die Montage beim Hotbar-Wechsel und die Animationen. Equip- und Unequip-Montagen für den Bogen liegen in Third Person Archery. Das Close Combat Animset hat **keine** Draw- oder Sheath-Animationen.
- **Sichtbarer Köcher:** Third Person Archery hat schon ein Köcher-Mesh und Köcher-Logik.
- **LODSync für MetaHuman** (verhindert, dass Körperteile in verschiedenen Detailstufen erscheinen): ist in `BP_AshPlayerCharacter` schon gebaut.
- **Anim-Layer pro Waffe und Geschlecht:** Die Daten sind leer („NoAnimLayers“). In diesem Paket funktioniert das gar nicht.
- Rüstungswerte wirken nur zusammen mit dem separaten Attribute Manager.

**Assets:** Waffen und Werkzeuge stammen aus Paragon, Lyra oder CC0-Quellen und sind auch ohne Kauf erhältlich. Moderne Waffen und Sprengstoffe passen nicht ins Setting. Die zerlegten Mannequins taugen nicht für MetaHuman.

**Mehrspieler:** Es gibt RPCs und RepNotify. Der Autor schreibt im Code aber selbst von Delay-Workarounds („forced delay as a temp workaround“). Das ist ein Warnsignal für Spieler, die später beitreten, und für den Koop-Ladefix.

**Risiken:**
- Zweites Item- und Inventarsystem neben ESRPG.
- Zu viele Trace-Kanäle: zusammen 24, die Engine erlaubt 18.
- Die Waffenlogik ist logisch gleich mit Combat (es weichen nur Text-Schlüssel ab).

**Hinweis:** Die Kopie auf der Platte ist nicht kaputt. Beim Entpacken gingen 24 Dateien wegen zu langer Pfade verloren, das .rar daneben ist vollständig. Der Ordner `0_Import` ist deine eigene Kopie von 2024, kein Produktinhalt.

**Ideen ohne Kauf:**
- Draw/Holster über den vorhandenen ESRPG-NotifyState mit den Montagen aus Third Person Archery.
- Regel „Schild nur mit Einhandwaffe“ als Datenfeld pro Item.
- Mesh-Varianten pro Charakter-ID nutzen (ESRPG `STR_ItemData.SkeletalMeshes`) statt Items je Geschlecht zu sperren.

### 3.3 Building System (Roadmap-Paket 8)

**Nützliche Mechaniken (alle als Idee):**
- **Baustelle mit Ressourcen-Anlieferung, Wert mittel.** Man setzt zuerst einen Geist. Alle Spieler liefern Material an, bis der Bau fertig ist. Das ist ein echter Koop-Wert, steht aber nicht in der Spec. Paket 8 ist auf 1 Woche geplant, deshalb eher ein Kandidat für P1. Nachbau 1–2 Tage.
- **Fundament-Stelzen am Hang, Wert gering.** Vier Eck-Traces nach unten, dann Stützen stapeln. Dafür eine niedrige Höhengrenze setzen, bei Hyper stehen 100 m. Etwa 1 Tag. Dazu passen die ESRPG-Tutorials „Stackable Foundations“.
- Teilrückerstattung beim Abriss per Zufallsquote.
- Stroh-Stufe vor Holz (eigene Materialien auf ESRPG-Meshes).
- Spline-Palisade erst in P1/P2. Laut Autor ist sie im Netzwerk fragil.

**Was ESRPG schon hat** (nach der Gegenprüfung mehr als gedacht): Radial-Baumenü mit Seiten, Hammer-Menü, Haltbarkeitsbalken im HUD, Totem-Claim und Sperrzonen.

**Was Hyper fehlt:** Land-Claim, Sperrzone, Gebäudeverfall. Also genau das, was Paket 8 neu braucht.

**Übersehenes Extra:** Ein komplettes, repliziertes Farming-System mit Jahreszeit, UV, Krankheit und Ernte-Qualität (ohne Pflanzendaten). Das ist eine Ideenquelle nach dem Slice, etwa für „Mana unter 40 wirkt auf Pflanzen“.

**Mehrspieler:**
- Mehrere angebliche RepNotifys sind verwaist. Haltbarkeitsbalken und Restbedarf aktualisieren sich bei Clients deshalb wohl nicht.
- Ab etwa 53 m verschwinden Bauten auf Clients (Net-Cull-Distanz).
- Speichern ist laut Autor „not officially supported“.

**Risiken:**
- 15 Kanäle nötig, nur 9 frei.
- Die Metall-Stufe hat keine Meshes.
- Die platzierbaren Objekte (Lagerfeuer, Bett, Werkbank) haben keine Logik.

### 3.4 Choppable Trees (Roadmap-Paket 5 / 13)

**Nützliche Ideen:**
- **Baum fällt um.** Eine vorab getrennte Krone mit Physik-Impuls in Schlagrichtung. Die Richtung vom Spieler zum Baum nehmen, nicht die Blickrichtung des Angreifers wie bei Hyper.
- **Sichtbare Kerbe.** Ein Material-Wert, gesteuert über die replizierte Durability von ESRPG.

Beides fehlt ESRPG wirklich. Beides kostet kaum Netzwerk und keinen CPU-Zugriff auf Meshes.

**ESRPG kann schon:** Rücksetzen angefangener Bäume (60 s), Werkzeugtyp Beil, den Woodcutting-Skill mit 3 Stufen und physischen Loot in der Welt.

**Mehrspieler bei Hyper (mangelhaft):**
- Der Platzhalter-Actor wird nicht repliziert. Clients sehen Geister-Bäume.
- Der Chaos-Baum wird 480 s nach dem ersten Treffer endgültig gelöscht statt zurückgesetzt.
- Der Bruch wird nicht repliziert, die Stämme haben keine Bewegungsreplikation.
- Kein Speichern.

**Assets:** Alte Kite-Demo-SpeedTree-Bäume, bei Epic kostenlos. Sie passen nicht zu deinen Fichten und Eichen.

**Wichtiger Fund, unabhängig von Hyper:** Der Fichtenwald in L_AshValley ist normale Foliage ohne die ESRPG-Instanzkomponente. Fällbar sind nur die 5 platzierten `BP_AshTree`-Actors.

**Vor jedem Kauf:** Erst das schon gekaufte „Gathering Resources – Advanced System“ ansehen.

### 3.5 Mineable Rocks (Roadmap-Paket 5 / 13)

**Ideen ohne Kauf:**
- **Inaktivitäts-Reset:** Ein angefangener Fels setzt sich nach einigen Minuten zurück.
- **Adermaske im Erz-Material:** Farbe und Metallic pro Erz statt reiner Einfärbung. Etwa 1–2 Stunden.
- **Geschrumpfte Schalen:** dasselbe Mesh in den Größen 1,0 / 0,7 / 0,5 als billige Stufen.
- **„Kein Respawn“ für Quest-Felsen:** ESRPG kann das schon über `CanRespawn = false` und den Baustein `BP_QuestTaskComponent_DestructMine`.

**ESRPG kann schon:** Den Tausch von Instanz zu Actor mit Speichern (bisher für Bäume). Minen per Foliage zu malen geht damit über eine Kind-Klasse besser als mit Hypers Actor-Foliage. Minen geben schon XP.

**Mehrspieler bei Hyper:** Nur die Haltbarkeit wird repliziert. Die Stufen-Zustände nicht, gespeichert wird auch nichts. Der Chaos-Bruch sieht bei Clients womöglich anders aus als beim Host.

**Assets:** Nur 3 echte Felsformen. Kein Nanite, 8K-Texturen im UE-4.25-Format. Uran passt nicht ins Mittelalter.

**Lizenzhinweis:** Laut Log wurden 2024 Hyper-Felsen in dein altes Projekt AS Studios (Laufwerk U:) migriert. Siehe Abschnitt 6.

„Überspringen“ wäre hier ebenso vertretbar. Ich bleibe bei „nur Ideen“, weil der Inaktivitäts-Reset und die Adermaske echte kleine Gewinne sind.

### 3.6 Interactive Foliage (Roadmap-Paket 5 / 10)

**Was es kann:** Weniger, als der Name sagt. Kein Gras-Biegen, kein Schneiden, kein Tausch von Instanz zu Actor. Es gibt nur aufhebbare Pflanzen-Actors und Beerenbüsche. Laut Herstellerseite hat auch v4 keine Gras-Interaktion.

**Ideen ohne Kauf:**
- **Beeren einzeln abernten.** Bei Hyper sind es eigentlich 4 von 8 Punkten. Ein Strauch, der sich sichtbar leert und an dem mehrere Spieler sammeln können.
- **Respawn an zufälliger Stelle im Umkreis,** gekoppelt an den Mana-Wert (Paket 10). ESRPG nutzt `GetRandomReachablePointInRadius` schon in `BP_SpawnPoint`.
- **Grasbiegung auch um andere Koop-Spieler.** ESRPG biegt Gras nur um den lokalen Spieler.

Die Idee „Symbole im Umkreis“ ist durch ESRPG `BP_Mark` abgedeckt. Die Gegenprüfung hat den Wert auf „gering“ gesenkt.

**Mehrspieler bei Hyper:** Der Busch ist nicht repliziert. Sein Server-Event läuft deshalb auf jedem Client lokal und erzeugt Geister-Beeren. Kein Speichern.

**Hinweis für Ash:** Die 6 Beeren in L_AshValley sind auch Einzel-Actors. Der Vorteil von ESRPG wirkt erst, wenn du auf `BP_InstancedComponent_Collectable` plus PCG umstellst.

### 3.7 Swimming System (Roadmap-Paket 6, nur am Rand)

ESRPG deckt Schwimmen, Tauchen, Sprint, Sauerstoff und Tod im Wasser ab. Die Schwimm-Animationen sind schon auf MetaHuman umgezielt.

**Echter Mehrwert von Hyper sind nur Kleinigkeiten:**
- Würge-Animation
- Würg-, Keuch- und Atemgeräusche
- Ton-Dämpfung unter Wasser
- Blasen

**Ideen ohne Kauf:**
- **Unterwasser-Ton:** nur lokal einen SoundMix aktivieren und das bisher unbenutzte ESRPG `SC_Underwater_Loop` abspielen. 1–2 Stunden.
- **Ertrinken in zwei Phasen:** erst Würgen mit Schaden pro Sekunde als Rettungsfenster für Mitspieler, dann Tod über das vorhandene `A_Jess_Swim_Death_Idle_MH`.
- **Nässe-Status für Paket 6:** Nass senkt die Temperatur, Feuer trocknet. Hyper hat einen „Wet“-Status fest verdrahtet. Ash kann ihn nach dem Muster von `BP_AshStatusEffect_Cold` selbst bauen.
- Das Water-Plugin bringt selbst ein Unterwasser-Post-Process pro WaterBody mit.

**Korrektur:** Enhanced Input ist in Ash aktiv. Das Audit hatte das Gegenteil behauptet. Der Integrationsaufwand bleibt trotzdem hoch, weil das Modul fest am Hyper-Kern hängt.

**Wichtig für später, ohne Kauf:** In L_AshValley gibt es noch kein Wasser. Ein WaterBody allein löst Schwimmen vermutlich nicht aus. Du brauchst zusätzlich PhysicsVolumes mit „Water Volume“.

### 3.8 Scalable Interaction (Roadmap-Paket 12 / 13)

**Ideen, die ESRPG wirklich fehlen:**
- **Punkte an Objekten im Umkreis**, nur auf dem Client und nur für Quest- oder Loot-Objekte. Hilft beim Finden von Pergament und Spuren. 0,5–1 Tag.
- **Prompt direkt am Objekt** statt nur im HUD. 0,5 Tag.
- **Unsichtbare größere Kugel auf einem eigenen Kanal** (in Ash ab Kanal 10), damit kleine Objekte leichter zu treffen sind.
- **Halten statt Drücken** (Grab plündern, Flagge setzen, Siegel reparieren). Im Slice über die vorhandene Legacy-Taste E mit Drücken und Loslassen, nicht über Enhanced Input oder Gamepad-Symbole, denn die stehen laut Spec §8 nicht im Slice.

Die Verdrahtung „Hebel schaltet Tor“ hat keinen Platz in der Spec. Wert gering.

**Mehrspieler:** Der Grundpfad ist ordentlich, das Greifen nicht. `Release_Grab` wird nie aufgerufen, und das Ende des Greifens wird nicht repliziert. Mehrere Server-RPCs liegen auf Welt-Actors und kommen von Clients nicht an.

**Risiken:**
- Kollision bei Kanal 1 (in Ash StaticFoliage) und bei der Taste E.
- Die entpackte Kopie ist unvollständig (124 Dateien fehlen).

### 3.9 Outliner & Symbol (Roadmap-Paket 10 / 13)

**Einziger echter Wert:** Ein Post-Process-Material für Umrisse über Custom Depth und Stencil. Es hat 3 Farben und einen Schalter, ob der Umriss durch Wände sichtbar ist. Ash hat so etwas nicht, es gibt dort keine Custom-Depth-Nutzung.

Die Gegenprüfung hat die Netzwerk-Aussagen widerlegt:
- Das Umschalten läuft nicht über die beschriebene RPC.
- Die Symbol-Funktionen sind in v2 leer.
- Das Hyper-Beispiel setzt die Umrisse für Remote-Clients auf dem Host.

**Ideen ohne Kauf:**
- Eigenes Stencil-Material: 1 = Interaktion, 2 = Mana-Quelle oder Siegel (durch Wände), 3 = Gegner oder Quest-NPC.
- Dazu `r.CustomDepth=3` in der Config.
- Umriss nur lokal ein- und ausschalten, über ESRPG `OnTargetActorChanged`.
- Für das reine Fokus-Highlight reicht in UE 5.8 sogar `SetOverlayMaterial`, ganz ohne Stencil.
- Reihenfolge der Post-Process-Effekte beachten, damit die Entsättigung der Mana-Sicht die Umrissfarben nicht mit entsättigt.

**Notkauf:** 10 USD direkt bzw. 15,74 € auf Fab, nur wenn der Eigenbau hakt. Vorher prüfen:
- Läuft v4 in 5.8.3?
- Wie stark hängt v4 an Common UI?
- Die Individual-Lizenz gilt nur bis 2 Personen und 100.000 USD Umsatz.

### 3.10 Skill Level Manager (Roadmap-Paket 9)

Das Paket liefert nur XP und Stufe pro Skill, und das in ungünstiger Form:
- 27 Skills, fest als Einzelvariablen eingebaut.
- Kein Speichern.
- Kein Perk-System.
- Abhängig vom Hyper Attribute Manager.

**Architekturfehler:** Der Levelaufstieg hängt am Tick der Balken-Animation. Im Koop ist eine doppelte Stufe beim Client möglich.

**ESRPG kann schon:**
- XP-Haken an allen wichtigen Stellen (Bauen, Craften, Bäume, Minen, Töten).
- Schwebenden Text „+ X XP“.
- Toast-Meldungen im HUD.
- Woodcutting- und Miner-Skill.

**Ideen ohne Kauf:**
- Ein einziger Server-Einstieg `AddSkillXP(Tag, Menge)` in `AC_AshSkills`.
- Zwei Dispatcher, `OnSkillXPAdded` und `OnSkillLevelUp`.
- Ein animierter Balken, bei dem überschüssige XP in die nächste Stufe wandern.
- XP pro Stufe in `DT_AshSkills` statt einer Formel.
- Die ESRPG-Haken auf Fertigkeits-XP umleiten.

### 3.11 Attribute Manager (nicht geprüft)

Laut Fab bietet er Statuseffekte (nass, wärmend, brennend), Temperaturzustände und Werte, die verfallen und sich erholen.

Das überschneidet sich stark mit ESRPG und mit dem, was Ash in Paket 6 schon gebaut hat (`AC_AshTemperature`, `AC_AshFatigue`). v4 braucht zusätzlich GameplayStateTree.

Ohne Prüfung keine Empfehlung. Die Tendenz ist überspringen.

---

## 4. Überschneidungen zwischen den Hyper-Paketen

- **Gemeinsamer Hyper-Kern in fast jedem Modul:** Attribute-Datenmodell, Inventar, Interaktion, Equipment, Locomotion (Manny und Quinn), UI und ResourcePack. Nur einen kleinen Teil jedes Pakets gibt es auch nur dort:
  - Foliage: 337 von 1.263 Dateien
  - Rocks: 133 von 1.182 Dateien
  - Outliner: 2,4 MB von 794 MB
  - Interaction: etwa 7,6 MB
- **Combat enthält:**
  - die Waffen- und Equipment-Logik aus dem Equipment Manager (logisch gleich)
  - 12 von 29 Swimming-Dateien sowie die Ertrinken- und Würge-Logik im AnimBP
  - 4 der 6 Level-Widgets
  - den Interaktions-Kern
- **Interaktions-Kern:** steckt in Building, Trees, Combat, Foliage, Rocks und Skills. Nur das Interaction-Paket hat Greifen, Radius-Punkte und Kurbel, Schalter und Kette. Die Auslöser-Master gibt es neuer auch im Outliner-Zip.
- **Outliner:** Teile davon liegen in Building, Combat, Trees, Foliage und Rocks. `AC_Outliner_Advanced` gibt es nur im Outliner-Zip.
- **Level Manager:** Die abstrakte Basisklasse liegt in 7 Modulen. Nur das Skills-Paket hat die eigentliche Logik.
- **Trees und Rocks:** Die Chaos-Fels-Logik ist eine Kopie des Baum-Masters.
- **Stände mischen sich:** Die Versionen sind unterschiedlich, und beim Migrieren überschreiben sich gemeinsame DataTables gegenseitig.
- **Bundles:** MST Pro (Fab, 945,47 €) enthält 10 der 11 Pakete, alle außer Skills. Für Ash wäre das ein komplettes zweites Spielgerüst neben ESRPG, also nicht sinnvoll.

---

## 5. Empfohlene Reihenfolge und Zeitpunkt

Kein Kauf jetzt. Stattdessen gibt es feste Prüfpunkte entlang der Roadmap.

1. **Paket 6 (jetzt):** Nässe-Status und Unterwasser-Ton selbst bauen. Kein Kauf, auch nicht Swimming oder Attribute Manager.
2. **Vor Paket 7:** Lock-on, Trefferrichtung, Block nur von vorn und Draw/Holster selbst in ESRPG bauen. Dazu deine Pakete Dodge It, Did it hit, Close Combat Animset und Third Person Archery nutzen. Combat Framework nur neu bewerten, falls der Eigenbau des Lock-on scheitert. Ein einzelnes Lock-on-Plugin wäre dann wahrscheinlich günstiger als HCF.
3. **Paket 8:** Building nicht kaufen. Die Stelzen-Idee eventuell im Slice umsetzen, Baustelle mit Anlieferung und Palisade in P1 merken.
4. **Paket 9:** Skills nicht kaufen. `AC_AshSkills` wie in Entscheidung 0002 bauen.
5. **Paket 10 bzw. 13:** Erst das eigene Stencil-Outline bauen. Nur wenn das hakt: Outliner v4 als Notkauf für 10 USD, nach der Prüfung von 5.8.3 und Common UI.
6. **Vor jedem Hyper-Kauf** erst die eigene Bibliothek prüfen: Customizable Interaction Plugin, Interaction System (Koalafied) und Gathering Resources – Advanced System.

---

## 6. Offene Punkte und was nicht prüfbar war

- **Attribute Manager:** nicht geprüft (nur Fab-Daten).
- **Inhalt von v4 aller Pakete:** nicht geprüft. Geprüft wurde nur v2 von der Platte. Offen ist auch, ob v4.05 genau mit UE 5.8.3 läuft.
- **Unvollständige Entpackungen:** Interaction (124 Dateien fehlen, das Zip ist vollständig), Outliner (30 von 429 Dateien entpackt; `AC_Outliner_Advanced` war nicht einsehbar) und Equipment (Pfadlänge, das .rar ist vollständig). Es wurde nichts entpackt.
- **Lizenzrisiko im Altprojekt:** Laut Log wurden 2024 Hyper-Assets nach `U:/UE_Share/Alive_Survive/ASStudiosUE5.2/Content/0_Import` migriert. U: ist nicht eingehängt. Bevor Inhalte aus AS Studios übernommen werden, müssen diese Kopien herausgefiltert werden.
- **Funde in Ash, unabhängig von Hyper:**
  - Der Fichtenwald in L_AshValley ist nicht fällbar.
  - Die 5 `BP_AshTree` setzen sich nie zurück.
  - Für den künftigen Fluss fehlen PhysicsVolumes.
  - ESRPG-Skills (Woodcutting, Miner) müssen in Paket 9 umgedeutet oder ausgeblendet werden.
- **Veraltete Doku:** `docs/reference/asset-inventory.md` Z. 125 führt „Stab (Magie)“ und „Hoch – beste Vorlage“ für Combat. Beides ist widerlegt: der Stab ist reiner Nahkampf, die Bewertung ist höchstens „nur Ideen“.
- **Nicht im Editor getestet**, weil die Projekte nicht geöffnet werden durften: alle Aussagen zu Koop-Fehlern wie Geister-Bäumen, Geister-Beeren und doppelten Stufen. Sie stammen aus dem Bytecode und den Flags, nicht aus einem echten Spieltest.
---

## 7. Stückweises Abbauen von Bäumen und Felsen (Wunsch S7even, Analyse wf_55b333ff)

- **Hyper:** Bäume als Material-Kerbe (World Position Offset, nach 5–6 Hieben Laufzeit-Schnitt, Krone fällt mit Physik) oder als Chaos-Geometry-Collection (Brocken platzen am Treffer ab); Felsen als Geometry Collection mit 80–370 Teilen. Ohne Umbau sieht im Koop **nur der Host** den Fortschritt (Kerbe: RepNotify läuft vor BeginPlay; Chaos-Felder nur auf dem Server), kein Speichern, eigenes Equipment und eigene Kollisionskanäle.
- **ESRPG heute:** Felsen mit 4 Schalenstücken + Kern (Abbau bei 75/50/25/0 %, koop- und speicherfest, `BP_Mine_Base` → `HitMine`/`DestructMineStage`); Bäume nur voll → Stumpf (Krone verschwindet sofort; `HitTree`/`DestructTree` überschreibbar).
- **Empfehlung: selbst bauen auf ESRPG, kein Kauf.** Felsen 6–10 Stücke aus eigenen Megascans-Felsen (Fracture-Modus), Stück nächst dem Treffer bricht ab; Haltbarkeit und Stufen-Loot mitskalieren (sonst mehrere Stücke pro Schlag bzw. doppelter Loot). Bäume mit gerichteter Fallkerbe und für alle gleich umkippender Krone; Pivot Painter 2 der Fichte nicht zerstören. Aufwand grob 9–12 Arbeitstage; Kauf + Umbau wäre nicht schneller.
- Vor dem Bau klären (eine Frage nach der anderen): Ordner in Content, Stücke pro Fels, Kerbe als Ring oder Fallkerb. Passende ESRPG-Tutorials: „How to add a new tree“, „How to create mine instance“ (`docs/archiv/esrpg/esrpg-tutorials.md`).
