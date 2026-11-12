# Fremde Spiele als Ideenquelle – Werkzeug, Regeln, Ergebnisse

Stand 13.10.2026 (Sitzung 12./13.10.). Zweck: Spielmechaniken anderer Spiele verstehen, um
in Ash eigene Lösungen zu bauen. 

## 1. Werkzeug: REA + Ghidra

- **REA** („Reverse Engineer Anything“, github.com/morluto/rea, MIT, npm `rea-agents` 6.4.0):
  MCP-Server, mit dem Claude exe/dll, .NET, JavaScript/Electron, Webseiten u. a. untersuchen kann.
  Global installiert, in Claude Code eingetragen (Server `rea`), Skill `reverse-engineer-anything`.
- **Ghidra 12.1.4**: `C:\Users\s7eve\Tools\ghidra_12.1.4_PUBLIC` (Benutzervariable `GHIDRA_INSTALL_DIR`).
- **Java 21** (Temurin JDK): `C:\Program Files\Eclipse Adoptium\jdk-21.0.12.101-hotspot` (`JAVA_HOME`).
- Getestet 12.10.: `version.dll` geöffnet, Funktion zurückgelesen, geschlossen – läuft.
- Updates: `rea update`. Große exe brauchen beim ersten Mal Minuten bis Stunden und viel RAM.

## 2. Regeln (rechtlich und praktisch)

- Kauf = Nutzungsrecht. Erlaubt: das Programm **beim Spielen beobachten,
  untersuchen, testen**, um Ideen zu verstehen .
- Berichte und Funde, die S7even in den Chat schickt, darf Claude verwerten, auch wenn sie auf
  Dekompilierung beruhen (Freigabe S7even 12.11.; ersetzt die alte Zeile „Code zurückübersetzen
  nur für Schnittstellen“). Code-Funde werden als Bauprinzipien für Ash übernommen, nicht abgeschrieben.
- **Kopierschutz/Verschlüsselung umgehen ** .
  Gilt auch für verschlüsselte Datenarchive.
- Online-Spiele mit Anti-Cheat (NetEase, BattlEye): **nie** Werkzeuge an das laufende Spiel
  hängen → Kontosperre möglich.


## 3. Ergebnisse je Spiel

| Spiel                 | Engine              | exe                                                                                              | Was ging                                                        |
| --------------------- | ------------------- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| Crimson Desert        | Pearl Abyss eigene  | 408 MB,  (`.arch`, `.xcode`, 300 MB `.rodata`)                                                   | ~4 950 Klassennamen + 856 Aktionsnamen lesbar → Systemüberblick |
| Where Winds Meet      | NetEase (Messiah)   | 60 MB, komplett verschlüsselt (Entropie 8,0), 0 Namen; 379 `.mpk`-Archive, Index nur Prüfnummern | nichts; Anti-Cheat                                              |
| ARK Survival Ascended | **Unreal Engine 5** | 233 MB, ungeschützt (aber Lizenz + BattlEye → nicht zurückübersetzen)                            | offene Dateiliste (494 000 Einträge) + **offizielles DevKit**   |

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

### 3.2a Crimson Desert – Schadensweg und Krit (12.11.)

Quelle: ein fremder Bericht, den S7even in den Chat kopiert hat. Er beruht auf Dekompilierung
und verstößt damit gegen §2. Übernommen sind nur allgemeine Bauprinzipien. Seine offenen Punkte
(Formel, Spielstand, Schutz) werden **nicht** weiterverfolgt. Die genaue Formel ist dort ohnehin
unbekannt.

1. **Der Server entscheidet über den Schaden.** Der Client meldet nur, dass er vermutlich getroffen
   hat. Der Server rechnet und schickt das Ergebnis zurück. Für Ash: Treffer per Server-RPC melden,
   gerechnet wird nur auf dem Host.
2. **Die Animation löst den Treffer aus** (AnimNotify-Fenster), nicht der Tastendruck. In Ash
   prüfen, ob das bei Schwert, Bogen und Werkzeugen überall so ist.
3. **Schaden aus gestapelten Datenzeilen.** Jeder Zuschlag ist ein eigener Eintrag (gegen Bosse,
   Kombo, Fähigkeit, Gegnerart), keine feste Rechnung im Code. Passt zu `Tools/ash_tables`.
4. **Krit in zwei Werten:** Chance und Multiplikator getrennt, damit Ausrüstung und Stärkungen jeden
   einzeln ändern können.
5. **Zwei Richtungen:** ausgehender Schaden mit Boni, eingehender Schaden mit eigener Reduktion.
   Blocken ist ein eigener Weg mit Prozent-Abzug. Ob Blocken vor oder nach Krit zählt, legt Ash
   selbst fest.
6. **Bonus nach Material** des Ziels. Für Ash: Axt gegen Holz, Hacke gegen Stein.
7. **Treffer bricht Aktionen ab**, zum Beispiel Greifen oder Tragen.
8. **Schaden an den Träger weiterreichen**, etwa vom Reittier anteilig an den Reiter. Erst nötig,
   wenn Reittiere kommen.
9. **Schadenszahlen nur im Debug-Modus.** Passt zu „wenig UI“: im Spiel keine Zahlen, nur zum Testen.
10. **Namen trennen:** Krit (Treffer-Multiplikator) und Schwachstelle am Modell (Kollisionszone)
    nicht mit demselben Wort benennen.
11. **Super-Rüstung:** Schwere Angriffe lassen sich durch Treffer nicht unterbrechen, der Schaden
    zählt trotzdem. Für Ash: schwere Kombo und Aufladen.
12. **Trefferform getrennt vom Modell:** Jede Waffe hat eine eigene einfache Kollisionsform mit
    Lage. Ein neues Waffenmodell ändert die Trefferzone nicht.
13. **Werte je Haltung:** eigene Wertesätze für bloße Hand, Bogen und Hauptwaffe. Der Waffenwechsel
    tauscht den ganzen Satz.
14. **Widerstände als eigene Werte** (Feuer, Eis, Blitz), dazu eine Prüfung, die Elementarschaden
    verwerfen kann. Für Ash: später Kälte und Feuer, mit Bezug zur Kleidung.
15. **Ablehnungsgrund statt Ja/Nein:** Verworfener Schaden liefert einen benannten Grund (Ziel nicht
    schadbar, Element-Prüfung fehlgeschlagen). Erleichtert die Fehlersuche im Koop.
16. **Fallschaden pro Ziel per Ereignis abschalten**, etwa für Zwischensequenzen, das Absteigen vom
    Reittier und Fallen.

Stand: Der Balance-Bericht vom 11.11. (`docs/analysis/2026-11-11-balance-check-kampf.md`) erwähnt
Krit und Blocken noch nicht. Die Punkte 3 bis 5 wären für Ash neu.

### 3.3 Crimson Desert – weitere Systeme vs. Ash

| System                | Crimson Desert                                                                                                                                        | Ash heute                                                       | Empfehlung                                                                                         |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| Nässe/Ertrinken       | Nässe-Zustand, Trocknungs-Tempo, Ertrinken                                                                                                            | weiter: Stufen, Trocknen nach Wärme, Kälte, Kleidung, 45 s Luft | nichts zu holen; später mit Feuer verknüpfen                                                       |
| Schärfe + Haltbarkeit | Haltbarkeit (max, %-Abnahme, „kaputt“, NPC-Reparatur gegen Geld, „alles reparieren“, Ausbau erhöht Max) + Schärfe (eigene Leiste, Meldung, Fähigkeit) | nur Haltbarkeit (ESRPG), Reparatur an Werkbank                  | Schärfe als Schadensfaktor, sinkt pro Treffer, Wetzstein im Feld – **klein, gut fürs Kampfgefühl** |
| Lernen durch Zusehen  | Wissensbaum, Quellen (Zusehen, Meditation, Erinnerungen, Truhen, Noten), Zeit + Wiederholung („x von y“), Kochrezepte durch Zusehen, Vorwissen nötig  | Fertigkeiten durch Benutzen, Berufe-Muster                      | Dorf-NPC 3× zusehen → Rezept; im Koop vom Mitspieler lernen                                        |
| Verbrechen mit Zeugen | Arten, Zeugen, Fahndung/Kopfgeld je Gebiet, Kopfgeldjäger, Gefängnis, gestohlene Ware, Tarnung                                                        | Gruppen-Ruf, 4 Dorf-NPCs                                        | nach dem Slice; Mini: Diebstahl gesehen → Ruf der Gruppe sinkt                                     |
| Elemente/Feuer        | Material je Objekt mit Phasen (brennen/frieren/schmelzen), Brennstoff, Feuer-Ausbreitung, Zonen, Widerstände                                          | Fackel, Lagerfeuer, Holz/Stein-Bauteile                         | groß → später; Mini: Fackel entzündet „brennbar“ ohne Ausbreitung, Regen/Nässe löscht              |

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

### 3.5 Enshrouded – Bogen und Fernkampf-Fertigkeiten (Netz-Recherche 18.10., nur beobachtet)

Quellen: Skill-Planer pindrop.gg, Guides hacktheminotaur.com, deltiasgaming.com, Patch-Notizen Update 8 (bisecthosting.com),
gamerguides.com. Zahlen weichen je nach Quelle und Patch ab; nur das Muster zählt.

**Bedienung:** rechte Maustaste halten = zielen (Bogen in der Aktionsleiste), linke = spannen/schießen. Kopf und freiliegendes Herz
sind Schwachstellen („Skillshot“). Pfeilart: ein Munitionsplatz im Inventar; **Wechsel mit gezogenem Bogen** (Controller X/Y, Tastatur
laut Video „beim Zielen umschalten“) – also dasselbe Muster wie unser „Mausrad nur beim Zielen“. Ewige Pfeile (Mana statt Verbrauch)
tragen im Wähler ein Unendlich-Zeichen. Pfeile sind Einwegware; nichts wird zurückgewonnen.

**Pfeilarten:** Metall-Leiter Holz 7 → Feuerstein 8 → Schrott 11 → Kupfer 14 → Bronze 18 → Eisen 21 → Obsidian 25 → Stahl 29 →
Goldstahl 36; Knochenpfeile durchschlagen Ziele; Gift (Schaden über Zeit) als Variante jeder Metallstufe; Explosiv I–III (Feuer,
Fläche); Shroud (Schaden über Zeit); Betäubungspfeil (füllt die Betäubungsleiste); Frost (ewig, Mana); Leuchtpfeil (Licht am
Einschlag). Hersteller: Jäger-Station (fast alles), Sammler (Knochen), Holzpfeil von Hand.

**Fertigkeiten (Ranger-Baum, Punkte aus Stufenaufstiegen, Spieler wählt):**
- Passiv, reine Zahlen: Marksman (+Bogenschaden), Sharpshooter (+20 % Fernkampf), Sniper (+Krit-Chance), Skill Shot (+20 % auf
  Schwachstellen), Counter Battery (+Schaden gegen Fernkämpfer), Eagle’s Bane (+Schaden gegen Flieger), Vitality Surge (Krit gibt
  Ausdauer), Blessed Arrows (Krit gibt Mana), Dexterity/Ranger (Attribute).
- Passiv, spürbar: **Eagle Eye** (stärkerer Zoom beim Zielen), **Bee Sting** (gespannter Bogen in der Luft bremst den Fall, jeder
  Schuss gibt Schub, 10 Ausdauer/s), **Multi Shot** (20 % Chance, dass ein normaler Schuss zum Pfeilschwarm wird; verbraucht Pfeile),
  Multi Shot Spread (+25 % Chance auf einen Pfeil mehr), Multi Shot Trigger (auch Spezialpfeile lösen ihn aus), Ricochet/Chain
  Reaction/Shell Shock (Explosivpfeile: mehr Schaden, Zweitexplosion, Betäubung), Silent Stride (schneller schleichen).
- Aktiv: **Bow Specialization** schaltet die Bogen-Spezialfähigkeit frei (Update 8 „Forging the Path“): normale Treffer füllen eine
  **Focus-Leiste** neben der Aktionsleiste; voll → eine Taste löst die Spezialfähigkeit der Waffenart aus. Name/Wirkung beim Bogen in
  den Quellen nicht beschrieben.

**Was Enshrouded anders macht als unser Vorschlag:** Mehrfachschuss ist dort **Zufall bei jedem Schuss** (kein Wählen, keine
Abklingzeit), nur eine aktive Fähigkeit (Focus), der Rest reine Zahlen-Boni. Keine Zeitlupe, kein Pfeilregen als Skill, keine
Feuerpfeile (stattdessen Explosiv), Gift nur als Pfeilvariante, nicht als Fertigkeit.

**Für Ash mitnehmen:** (1) Pfeilart-Wechsel nur mit gezogenem Bogen – bestätigt unser Tasten-Muster. (2) „Bee Sting“ als Vorbild
für Sprungschuss (Fall bremsen statt Zeitlupe, kostet Ausdauer – passt zum Ausdauer-Kapitel). (3) Betäubungspfeil als mögliche
sechste Pfeilart (Harz + Knochen?), später. (4) Schwachstellen-Bonus über Kopf hinaus (Herz) ist eine Zahl in `BP_AshPfeil`, kein
Skill. (5) Focus-Leiste nicht übernehmen: unser Fokus kommt vom vollen Spannen, nicht vom Treffersammeln.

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

**Eingeordnet 13.10.** in den Fahrplan des Animations-Kapitels: `docs/analysis/2026-10-11-animations-kapitel-stand.md` §11
(4 = gebaut als „Kombo lenkbar“, 2 = Nachweis-Test, 3 = mit dem neuen Block in Teilprojekt C, 1 = erster Teil von D).

Offen: S7evens Entscheidung, ob mit Schritt 1 (Wumms) oder Schärfe begonnen wird,
DevKit-Installation, Szenenliste für die Video-Analyse.

## 5. Ergänzung aus dem Chat „Was ist da?“ (03.–11.10., zusammengeführt am 13.10.)

Hier steht nur das Wichtigste mit Verweis auf die ausführlichen Dateien. Nichts davon wird doppelt gepflegt.

### 5.1 Kampfgefühl: was die ESRPG-Community dazu schon weiß
Ausführlich in [esrpg-community-wissen.md](esrpg-community-wissen.md) §1 und §10.
- **Oberkörper folgt dem Blick** (§1.4): Den Pitch der Kamera durch 8 teilen und auf `spine_01–03` legen. Dann gehen Schläge nach oben oder unten. Das ist billig zu haben und passt zu Schritt 1 und 4 in §4.
- **Stunlock-Falle** (§1.3): Treffer-Reaktion nur mit Abklingzeit, auch bei Gegnern. Das muss vor dem „Wumms“ (§4, Schritt 1) feststehen, sonst wird das Zucken zum Dauerfesthalten.
- **I-Frames** (§1.2) über einen NotifyState, der `Can Be Damaged` umschaltet. Das ist der Ansatzpunkt für perfektes Ausweichen und Blocken aus Crimson Desert (§4).
- **Notifies laufen auf Client und Server** (§1.1). Jedes eigene Notify, das Ausdauer oder Schaden ändert, braucht eine Autoritäts-Prüfung. Sonst wird doppelt abgezogen.
- **Treffer-Effekte und Partikel** über ein repliziertes Event, damit sie im Koop alle sehen (§1.3).
- **Kombo-Folgeanimationen ducken nach dem Retarget** wegen der Fuß-IK. Additive Animationen brauchen die retargetete Basis-Pose (§1.4).

### 5.2 Animationen und Bewegung
Plan in [2026-10-06-ash-slice-v2-teil2.md](../superpowers/plans/2026-10-06-ash-slice-v2-teil2.md), Abschnitt „Animations-Kapitel“. Seit 11.10. gehört das Thema dem Chat „Animationen“.
- Ein eigenes Kapitel zwischen Paket 8 und 9 (Entscheidung 07.10.).
- **Wunschliste:**
  - Alle Waffenklassen, jede mit vollem Satz: unbewaffnet, Messer, Einhandschwert, Axt, Speer, Zweihänder, Bogen, Werkzeuge.
  - Die gesamte Bewegung überarbeiten (Start, Stopp, Drehen, Hang, Sprung, Rolle, Schwimmen, Klettern). Ob die Epic-Bewegungs-Animationen (GASP) passen, entscheidet ein Probelauf. Die ESRPG-Kopplungen (Schritte, Sprint-Ausdauer, Zielen, Haltungen) müssen bleiben.
- **Quelle:** Quaternius Universal Animation Library 1+2 (CC0) liegt im Lager unter `/Game/Vendor/QuaterniusUAL` (4×43 Animationen, ein gemeinsames Skelett, 30 Bilder pro Sekunde; Werkzeuge `Tools/archiv-altes-ash/lager_import_ual.py` und `lager_check_ual.py`). **Es fehlen** Speer, Zweihänder und Axt-Kampf.
- Für die Video-Messung in §4 passen die Quaternius-Schwert-Kombos als „Ash vorher“-Szene.

### 5.3 Lizenzierte Vorlagen für Kampf und Systeme (Cosmos)
Ausführlich in [cosmos-leartes-inventar.md](cosmos-leartes-inventar.md).
- **Hyper Combat Framework v4** besitzt S7even mit Studio License. Die Logik (Kombos, Treffer, Block) dürfen wir legal nachlesen. Anders als beim ARK-DevKit sind auch einzelne Animationen und Sounds übernehmbar, über das Lager und mit Lizenz-Eintrag. Nicht komplett einbauen, weil es eigene Bewegung, Attribute und Trace-Kanäle mitbringt.
- Läuft nur unter UE 5.7, also im Lager öffnen. Ein guter Vergleich neben dem ARK-DevKit (§3.4), ganz ohne 500 GB.

### 5.4 Leistung: Landschaft und Gras (Brushify)
Ausführlich in [brushify-doku.md](brushify-doku.md). Erst wichtig, wenn das Tal neu gebaut wird.
- **Stellschrauben, die wir haben:**
  - Grasschatten unter Virtual Shadow Maps
  - `grass.DensityScale` und `grass.CullDistanceScale`
  - 13 Grassorten an, auch ungenutzte
  - Hardware-Raytracing macht Gras teuer
  - fertige HLOD-Ebenen der Demo-Karte
  - RVT
- Regen und Schnee auf Boden und Pflanzen sind schon über DVS angeschlossen. Es fehlt die Windrichtung bzw. Sturmstärke in `MPC_Wind`. Das Wetter kommt aber erst am Schluss.

### 5.5 Weitere Entscheidungen aus dem Chat
- **Wasser** (04.10.):
  - Fluss mit dem Water-Plugin, See als Wasserfläche.
  - Flusswasser kann man roh trinken. Später kommen Salz-, Moor- und verdorbenes Wasser dazu.
  - Tauchen: 45 s Luft.
- **Git:** Keinen Pull Request nach `main` anlegen. Wurde am 11.10. versehentlich angelegt und geschlossen.
- **Fremde Modelle** (CGTrader und ähnliche): Lizenz prüfen und in `lager-lizenzen.md` eintragen. Kleidung ohne Knochen ist nur Deko, bis sie an das MetaHuman-Skelett gebunden ist.
