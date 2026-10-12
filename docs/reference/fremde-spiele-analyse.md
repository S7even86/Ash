# Fremde Spiele als Ideenquelle – Werkzeug, Regeln, Ergebnisse

Stand 13.10.2026 (Sitzung 12./13.10.). Zweck: Spielmechaniken anderer Spiele verstehen, um
in Ash eigene Lösungen zu bauen. **Nie Code, Blueprints oder Assets übernehmen.**

## 1. Werkzeug: REA + Ghidra

- **REA** („Reverse Engineer Anything“, github.com/morluto/rea, MIT, npm `rea-agents` 6.4.0):
  MCP-Server, mit dem Claude exe/dll, .NET, JavaScript/Electron, Webseiten u. a. untersuchen kann.
  Global installiert, in Claude Code eingetragen (Server `rea`), Skill `reverse-engineer-anything`.
- **Ghidra 12.1.4**: `C:\Users\s7eve\Tools\ghidra_12.1.4_PUBLIC` (Benutzervariable `GHIDRA_INSTALL_DIR`).
- **Java 21** (Temurin JDK): `C:\Program Files\Eclipse Adoptium\jdk-21.0.12.101-hotspot` (`JAVA_HOME`).
- Getestet 12.10.: `version.dll` geöffnet, Funktion zurückgelesen, geschlossen – läuft.
- Updates: `rea update`. Große exe brauchen beim ersten Mal Minuten bis Stunden und viel RAM.

## 2. Regeln (rechtlich und praktisch)

- Kauf = Nutzungsrecht, nicht der Code. Erlaubt: das Programm **beim Spielen beobachten,
  untersuchen, testen**, um Ideen zu verstehen (§ 69d Abs. 3 UrhG).
- Code zurückübersetzen nur für Schnittstellen (§ 69e) → für Ideen-Suche nicht.
- **Kopierschutz/Verschlüsselung umgehen ist verboten** (§ 95a), egal wem die Kopie gehört.
  Gilt auch für verschlüsselte Datenarchive.
- Online-Spiele mit Anti-Cheat (NetEase, BattlEye): **nie** Werkzeuge an das laufende Spiel
  hängen → Kontosperre möglich.
- Erlaubt und genutzt: offen lesbare Namen in Dateien, offen beiliegende Dateilisten,
  offizielle Modding-Werkzeuge, Video-Analyse.

## 3. Ergebnisse je Spiel

| Spiel | Engine | exe | Was ging |
|---|---|---|---|
| Crimson Desert | Pearl Abyss eigene | 408 MB, Kopierschutz (`.arch`, `.xcode`, 300 MB `.rodata`) | ~4 950 Klassennamen + 856 Aktionsnamen lesbar → Systemüberblick |
| Where Winds Meet | NetEase (Messiah) | 60 MB, komplett verschlüsselt (Entropie 8,0), 0 Namen; 379 `.mpk`-Archive, Index nur Prüfnummern | nichts; Anti-Cheat |
| ARK Survival Ascended | **Unreal Engine 5** | 233 MB, ungeschützt (aber Lizenz + BattlEye → nicht zurückübersetzen) | offene Dateiliste (494 000 Einträge) + **offizielles DevKit** |

### 3.1 Crimson Desert – alle Spielsysteme (aus Namen, nicht nachgeprüft)

- **Kampf:** Kombos (+ Schadensbonus), Blocken, Betäuben („Groggy“), Physik-Rückstoß, Sofort-Tod;
  Geschosse (Abprallen/Reflektieren/Ablenken/Wasser), Wirbelsturm-Wurf, Wetter-Geschosse;
  Elemente; zerstörbare Objekte (Trümmer = Wegfindungs-Hindernis); Boss-Rematch.
- **Greifen/Fangen** (80+ Klassen): Gegner/Gegenstände fangen, auch aus der Ferne, durch
  Beschwörung; „Versiegeln“ ins Inventar; Verwandlung beim Fern-Fangen.
- **Bewegung:** Klettern + Abrutschen, Leitern, Seile, Schwimmen, Ertrinken, Nässe, Fallschaden.
- **Reittiere/Fahrzeuge** (~60 + „Andocken“): Sitzplätze, Koppeln, Fahrzeug-Inventar und -Physik,
  Rufen über Schnellleiste, Tiere auf Fahrzeug verkaufen.
- **Wissen/Fertigkeiten:** Fertigkeitsbaum mit Punkten + Zurücksetzen; Wissenssystem (Lernen
  durch Zusehen/Folgen, Lernverzögerung, Meditation); Fertigkeiten von berührten Objekten.
- **Ausrüstung:** Haltbarkeit, Schärfe, „Batterie“, Reparatur, Sockel, Verzaubern (herauslösbar),
  Färben, Gegenstands-Abklingzeit, Schnellleiste mit Platzregeln.
- **Verbrechen** (60+): Diebstahl, Zeugen (ausschaltbar), Fahndung + Kopfgeld je Gebiet,
  Strafregister, Schleichen, Sichtbarkeit nach Helligkeit, Warnsensoren.
- **Söldner/Begleiter** (~150): anheuern, ausrüsten, Clan, Formation, wiederbeleben,
  Haustiere füttern, Rufsystem „Hyosi“.
- **Fraktionen/Welt** (90+): Knoten, Gebiete, Eroberung, Anführer, Religion, Forschung,
  Beziehungen, Spenden, Lieferungen, Patrouillen, Auto-Spawn, Nebel des Krieges.
- **Wirtschaft:** Läden mit Bestand + Preisverlauf, Handelsmarkt, Weltmarkt, Bank, Lager,
  Tausch, Zufallsboxen, Ereignis-Preise.
- **Leben:** Hausbau (setzen/einsammeln/verkaufen), Pflanzen + Dünger + Wachstum, Feldplätze,
  Angeln (Fischgrenze je Teich).
- **Herstellen/Minispiele:** Werkzeuge + Gruppen, Musik nach Noten, Spielautomaten, Rätsel mit
  Speicher, Rekorde/Siegesserien/Eintritt/Sperren.
- **Simulation:** NPC-Tagesablauf, Tag/Nacht, Wetter mit Spielwirkung, Zuneigung mit Tagesgrenze,
  Quests, Missionen, Herausforderungen, Tagebuch, Hinweise, Figurwechsel, Schwierigkeit, Zeitsprung.
- **Technik:** Havok-Physik; Aktionen als Client→Server-Anfragen auch im Einzelspieler
  (MMO-Engine), Gruppe/Gilde/Chat.

### 3.2 Crimson Desert – Kampf im Detail

- **Kombo:** Trefferzähler im HUD mit ablaufender Zeitleiste; Pause zu lang → Kombo weg.
  Schadensbonus aus der Kombo als Stärkungseffekt. Kombo-Schadenszahlen über dem Gegner.
- **Blocken:** fester Prozent-Schadensabzug; Block kostet einen Wert (vermutlich Ausdauer);
  leer → Block bricht (Ereignis „GuardBroken“).
- **Perfektes Blocken / perfektes Ausweichen** je Leicht/Normal/Schwer → Zeitfenster vermutlich
  am Schwierigkeitsgrad.
- **Nicht blockbare Angriffe**, Markierung „parierbar“ an Angriffen und Geschossen.
- **Super-Block** (bricht nicht), **Super-Rüstung** (keine Unterbrechung).
- **Konter** mit Konter-Leiste. **Groggy** mit Symbol (Ash: „Wehrlos“ + Hinrichtung).
- Niederschlagen mit Bedingung, Aufstehen abbrechbar, Rolle/Schritt in Optionen,
  Ausdauerleiste in Abschnitten mit roter Zone, „Perfect Kill“, Boss-Werte-Auswahl.
- **Bauweise:** datengetrieben – Treffer/Blockfenster/Geschosse an Zeitpunkten in der Animation,
  400+ Bedingungs- und 150+ Effekt-Bausteine in Tabellen kombiniert. Entspricht Ashs Weg
  (Tabellenzeilen + Animations-Marken) → Grundaufbau in Ash ist richtig.

### 3.3 Crimson Desert – weitere Systeme vs. Ash

| System | Crimson Desert | Ash heute | Empfehlung |
|---|---|---|---|
| Nässe/Ertrinken | Nässe-Zustand, Trocknungs-Tempo, Ertrinken | weiter: Stufen, Trocknen nach Wärme, Kälte, Kleidung, 45 s Luft | nichts zu holen; später mit Feuer verknüpfen |
| Schärfe + Haltbarkeit | Haltbarkeit (max, %-Abnahme, „kaputt“, NPC-Reparatur gegen Geld, „alles reparieren“, Ausbau erhöht Max) + Schärfe (eigene Leiste, Meldung, Fähigkeit) | nur Haltbarkeit (ESRPG), Reparatur an Werkbank | Schärfe als Schadensfaktor, sinkt pro Treffer, Wetzstein im Feld – **klein, gut fürs Kampfgefühl** |
| Lernen durch Zusehen | Wissensbaum, Quellen (Zusehen, Meditation, Erinnerungen, Truhen, Noten), Zeit + Wiederholung („x von y“), Kochrezepte durch Zusehen, Vorwissen nötig | Fertigkeiten durch Benutzen, Berufe-Muster | Dorf-NPC 3× zusehen → Rezept; im Koop vom Mitspieler lernen |
| Verbrechen mit Zeugen | Arten, Zeugen, Fahndung/Kopfgeld je Gebiet, Kopfgeldjäger, Gefängnis, gestohlene Ware, Tarnung | Gruppen-Ruf, 4 Dorf-NPCs | nach dem Slice; Mini: Diebstahl gesehen → Ruf der Gruppe sinkt |
| Elemente/Feuer | Material je Objekt mit Phasen (brennen/frieren/schmelzen), Brennstoff, Feuer-Ausbreitung, Zonen, Widerstände | Fackel, Lagerfeuer, Holz/Stein-Bauteile | groß → später; Mini: Fackel entzündet „brennbar“ ohne Ausbreitung, Regen/Nässe löscht |

Reihenfolge nach Nutzen: 1. Schärfe, 2. Lernen durch Zusehen, 3. Feuer, 4. Verbrechen.

### 3.4 ARK Survival Ascended

- **Offizielles DevKit** (kostenlos, nur Epic Games Store, ~500 GB, UE5-Editor mit komplettem
  Spielinhalt inkl. Blueprints): https://store.epicgames.com/p/ark-survival-ascended--devkit ,
  Wiki https://ark.wiki.gg/wiki/DevKit . Platz: Laufwerk **I:** (733 GB frei am 12.10.).
  Lizenz: Inhalte nur für ARK-Mods → für Ash nur anschauen, nichts kopieren.
- Aus der offenen Dateiliste `Manifest_UFSFiles_Win64.txt` (`PrimalEarth/CoreBlueprints`):
  Items 5 040, Kreatur-Einträge 2 615, Engrams (Baupläne) 740, Waffen 703, Schadensarten 498,
  Buffs 498, Inventare 492, Ressourcen 405, Abbau-Bausteine (HarvestComponents) 282,
  Spawner 208, Beutetabellen 208, Gen-Merkmale 166, Anim-Blueprints 142, Geschosse 118.
- `AnimNotfiy_TriggerNextAttack` (Tippfehler im Original): Kombo über Animations-Marke – wie Ash/ESRPG.
- Werte-Baustein je Kreatur (`DinoCharacterStatusComponent_BP_*`), auch mit Leicht/Mittel/Schwer.
- Nächster Schritt (falls DevKit installiert): Kombo-Marke und Treffer-Logik ansehen.

## 4. Kampfgefühl in Ash („nicht flüssig, Feeling fehlt“, S7even 12.10.)

Ash hat heute: Kombos über ESRPG-Weiter-Fenster (`BP_NotifyState_ContinueAttack`), Wehrlos +
Hinrichtung, Sprint-/Schleich-Angriff. **Kein** Treffer-Stocken, **kein** Kamerawackeln.

Vorschlag, je mit Schalter für Vorher/Nachher-Vergleich:
1. **Wumms bei Treffern:** Treffer-Stocken 0,05–0,1 s, leichtes Kamerawackeln, sichtbares Zucken.
2. **Eingabe merken:** Klick kurz vor dem Weiter-Fenster wird gespeichert.
3. **Abbrechen erlauben:** gegen Ende des Schlags in Ausweichen/Blocken abbrechen.
4. **Drehen am Schlaganfang:** in den ersten Momenten noch nach Eingabe ausrichten.

Aus Crimson Desert vorgemerkt: perfektes Blocken/Ausweichen mit Fenster je Schwierigkeit,
Block bricht bei leerer Ausdauer, nicht blockbare Angriffe, Kombo-Zeitleiste im HUD.

**Messmethode statt Code:** kurze Kampfszenen (≥ 60 fps, z. B. ShadowPlay) aus Crimson Desert /
Where Winds Meet und Ash aufnehmen; Claude zerlegt sie Bild für Bild: Treffer-Stocken,
Kamerawackeln, Abbruch-Zeitpunkt, Kombo-Abstand, Block-Fenster → Zahlenvergleich.

Offen: S7evens Entscheidung, ob mit Schritt 1 (Wumms) oder Schärfe begonnen wird,
DevKit-Installation, Szenenliste für die Video-Analyse.
