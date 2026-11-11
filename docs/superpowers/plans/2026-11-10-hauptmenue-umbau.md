# Plan: Hauptmenü-Umbau (Struktur nach Absicht)

Stand: 10.11.2026 nachts. Status: Plan, nichts gebaut. Entwurf dazu: [Hauptmenü: Ablauf und Struktur](../specs/2026-11-10-hauptmenue-ablauf-design.md), Bilder: [Ash Hauptmenü Ablauf](https://claude.ai/artifact/EtP9YwMNVjNA4UZmRDVn6V) (Fassung 6). Wer baut, liest beide.

> Für Bau-Chats: Aufgabe für Aufgabe abarbeiten, Kästchen abhaken. Skill `superpowers:executing-plans` oder `superpowers:subagent-driven-development`.
> Entscheidungen von S7even am 11.11. (Fragen-Seite), die über den Text der Aufgaben hinaus gelten: (1) Die Reise-Regel ist später änderbar: Der Knopf Settings in Worlds öffnet die Seite New World im Änderungs-Modus, mit beiden Zeilen. (2) Join Co-op zeigt vor dem Beitritt eine Rückfrage, wenn etwas zurückbleibt (Aufgabe 6, im kleinen Rückfrage-Fenster). (3) Backups hat nur einen Weg zurück, Welt und Charakter zusammen (Aufgabe 5). (4) Eigener Charaktername, Delete mit Beiseitelegen, Lager nur bei offener Welt, Reihenfolge im Band und das Nachziehen der gebauten Menüs sind bestätigt. Vorgewählt ist immer die mittlere Reise-Regel.

## Ziel
Das Hauptmenü bekommt die Struktur Continue · Worlds · Join Co-op · Characters · Configuration · Quit. Die neuen Seiten sehen aus wie die gebauten Menüs und sind aus denselben Bausteinen gebaut.

## Lösung in drei Sätzen
- Ein neues Bau-Skript `Tools/hm_menue.py` lädt `Tools/u4b_menue.py` als Helfer (Muster `Tools/u5_u6_05_fenster.py`) und hat je Aufgabe einen Abschnitt.
- Neue Seiten sind eigene Widgets unter `/Game/Ash/UI/Menus/`, gebaut aus `WBP_AshWindowFrame`, den Zeilen-Mustern und den Knopf-Helfern. Vorhandene Seiten werden kopiert und umgebaut, nicht neu erfunden.
- Die Daten kommen aus dem Speicher-Umbau. Solange der nicht fertig ist, zeigt jede Seite Daten aus einer Platzhalter-Funktion, die später durch den echten Aufruf ersetzt wird.

## Feste Vorgaben (gelten für jede Aufgabe)
- **Größen-Regel (S7even 10.11.):** Groß und hell ist nur, was man anklicken kann, dazu die Überschriften. Klein und grau ist alles, was nur Zusatzinfo ist. Werte in UMG-Punkt, weil die gebauten Menüs die Zahlen so eintragen:

  | Rolle | Schrift | Größe | Sperrung | Farbe |
  |---|---|---|---|---|
  | Band-Eintrag | Cinzel SemiBold | 24 | 140 | `#C9BFA9`, gewählt `#F0CF7A` |
  | Fenstertitel | Cinzel Medium | 18 | 180 | `#E6C784` |
  | Name im rechten Fenster | Cinzel Medium | 28 | 60 | `#ECE4D2` |
  | Zeilen-Name | Cinzel Medium | 19 | 60 | `#ECE4D2` |
  | Knopf | Oswald | 12 | 60 | `#ECE4D2` |
  | Hauptknopf | Cinzel SemiBold | 12 | 60 | `#1A130A` auf Gold |
  | Einstellungs-Zeile, Wert mit ‹ › | Source Sans 13, Oswald 14 | – | – | `#ECE4D2`, Wert `#F0CF7A` |
  | Zusatzinfo: Unterzeile im Band | Source Sans | 8 | – | `#8D887E` |
  | Zusatzinfo: Info-Zeile, Wertzeilen | Source Sans | 9 | – | `#8D887E`, Wert `#B5AB97` |
  | Zusatzinfo: Zeile unter dem Namen | Source Sans | 9 | – | `#8D887E` |
  | Zusatzinfo: Marke rechts in der Zeile | Oswald | 8 | 80 | `#8D887E`, abweichend `#C9963E` |

  Diese Werte entsprechen Fassung 6 der Bild-Seite (dort Pixel bei 1920 Breite, hier durch 4/3 geteilt). Als Konstanten oben in `hm_menue.py` ablegen und nur von dort nehmen.
- Nur Klicken: keine Tasten-Kästchen (`knopf(..., taste=None)`), die Tastatur bleibt bedienbar.
- Jede neue Seite sitzt in der mittigen 16:9-Fläche (`Mitte169`, SizeBox mit `set_width_override(1920.0)`), Rahmen oben 130, unten 108, links und rechts 96.
- Alle Buttons `is_focusable = False`. Die Seite holt sich den Tastatur-Fokus selbst.
- Texte nur über `ST_AshUI`, Englisch zuerst. Neue Schlüssel `hm.*` in `Tools/ash_tables/ash_st_texte.csv`, einspielen mit `u4a_a3.py st`, danach die Zahl der Tabellenzeilen mit vorher vergleichen.
- Fremde Paket-Graphen nicht neu schreiben, nur knotengenau einhängen. Eigene Graphen per DSL, benannte Parameter, vor dem Speichern kompilieren.
- Editor-Regeln aus `CLAUDE.md`: Play-Status prüfen, Oberfläche Englisch, kein `reload_packages`, `ash_pie.lock` beachten, nichts löschen.
- Bilder für Belege mit `Tools/pie_fenster_bild.ps1`, bei 1280×720, 1920×1080 und 2560×1440.

## Worauf die Abnahme besonders achtet
1. **Breitbild:** Rahmen dürfen sich bei 2560 und 3440 nicht überlappen (Aufgabe 2, Prüfung).
2. **Lange Namen:** Ein Welt- oder Charaktername mit 30 Zeichen und ein deutscher Text dürfen keine Zeile sprengen (Aufgabe 2 und 6).
3. **Leere Listen:** keine Welt, kein Charakter, keine Sicherung, kein Freund online. Jede Seite zeigt dann einen Satz statt einer leeren Fläche (je Seite).
4. **Erster Start:** ohne Charakter führt jeder Einstieg zuerst ins Aussehen-Fenster und danach ans Ziel (Aufgabe 8).
5. **Zurück:** Esc geht auf jeder Seite genau eine Ebene zurück und nie ins Leere (Aufgabe 9).

## Voraussetzungen
- S7even hat die vorläufigen Entscheidungen im Entwurf bestätigt oder geändert.
- Der Editor ist frei (U5 abgenommen oder pausiert).
- S7even hat die neuen Dateien in `H:\ASH\Content` freigegeben:
  - `/Game/Ash/UI/Menus/WBP_AshWorlds`, `WBP_AshNewWorld`, `WBP_AshBackups`, `WBP_AshCharacters`, `WBP_AshCharacterRow`, `WBP_AshBackupRow`
- Für echte Daten: Speicher-Umbau Aufgabe 2 (Charakter-Datei), 6 (Reise-Stufe) und 8 (Sicherungen). Ohne sie laufen die Seiten mit Platzhalter-Daten.
- Git-Tag in `H:\ASH`: `vor-hauptmenue-umbau`.

## Neue Teile
| Teil | Aufgabe |
|---|---|
| `Tools/hm_menue.py` | Bau-Skript, Abschnitte `basis`, `band`, `worlds`, `neuewelt`, `backups`, `coop`, `characters`, `aussehen`, `start`, `groessen` |
| `Tools/hm_pruefung.py` | Prüfskript mit Bildern, je Abschnitt ein Fall |
| `BFL_AshMenuDaten` (Funktionsbibliothek, über `BlueprintFunctionLibraryFactory`) | eine Stelle für alle Menü-Daten: `Charaktere()`, `AktuellerCharakter()`, `Welten()`, `WeltEinzelheiten(Key)`, `Sicherungen(Key)`. Erst Platzhalter, später Aufrufe in den Speicher-Umbau |

## Aufgaben

### Aufgabe 1: Basis
- [x] **Schritt 1:** `Tools/hm_menue.py` anlegen: Kopf wie `u5_u6_05_fenster.py` (`sys.argv` umlegen, `exec` von `u4b_menue.py`), darunter die Größen-Konstanten aus „Feste Vorgaben“ und die Helfer `st(key)` und `mitte169(bp)` (SizeBox plus Overlay nach `u4a_a3_u10.py` `einst_fix`). (Texte in `Tools/hm_texte.py`, Bau-Skript `Tools/hm_menue.py`, Aufruf mit Wiederholung über `Tools/hm_ue.sh`.)
- [x] **Schritt 2:** Texte sammeln: alle englischen und deutschen Texte der Bild-Seite als Schlüssel `hm.*` in `ash_st_texte.csv` eintragen (Band-Einträge, Fenstertitel, Knöpfe, Wertzeilen-Labels, Leer-Sätze, Rückfragen). Einspielen, Zeilenzahl vorher und nachher vergleichen.
- [x] **Schritt 3:** `BFL_AshMenuDaten` mit Platzhalter-Daten anlegen: zwei Charaktere, zwei Welten, vier Sicherungen, wie auf der Bild-Seite. Datensätze sind Zeichenketten (Felder mit `;`, Datensätze mit `~`), weil die DSL Rückgabe-Listen nicht schreibt.
- [x] **Prüfung:** `hm_pruefung.py basis`: Alle `hm.*`-Schlüssel sind in `ST_AshUI`, keine alte Zeile fehlt, `BFL_AshMenuDaten.Welten()` liefert zwei Einträge. Beleg 11.11.: `hm_pruefung.py basis` 9 von 9; ST_AshUI 2413 → 2504 Einträge (+91 `hm.*`, CSV = Tabelle).
- [x] **Commit:** `H:\ASH` und `G:\Game` „Hauptmenü 1: Bau-Skript, Texte, Menü-Daten“.

### Aufgabe 2: Worlds (aus der Spielstände-Seite)
- [x] **Schritt 1:** `WBP_AshSaveWindow` nach `WBP_AshWorlds` duplizieren, `WBP_AshSaveRow` bleibt die Zeile. Das Original bleibt unverändert, bis Aufgabe 3 das Band umstellt.
- [x] **Schritt 2:** Reiter-Ring (`Ring`, Kästchen Q und E, `SpeichernGrund`) aus der Kopie nehmen. Beide Rahmen in `Mitte169` ziehen.
- [x] **Schritt 3:** Rechts: Fenstertitel „Enter“, Bild, Name (Größe 28), Zeile darunter, drei Wertzeilen (`wert_zeile`): „Guests may bring“, „<Charakter> left here“, „Last backup“. Knöpfe: Backups, Settings, Back, Hauptknopf „Enter as <Charakter>“.
- [x] **Schritt 4:** Links unten ein Knopf „New World“. Leer-Satz „No world yet.“
- [x] **Schritt 5:** Marke rechts in der Zeile: „Solo“, „Friends“ oder „Everyone“ aus „Who may join“.
- [x] **Schritt 6:** Größen-Regel anwenden: Info-Zeile, Marke, Zeile unter dem Namen und Wertzeilen auf die Zusatzinfo-Werte.
- [~] **Schritt 7:** Enter: wie heute Laden (`CreateModifySave`, `SetServerSaveName`, `StartGame`). Ist „Who may join“ nicht „Nobody“, geht es ins Lager, sonst direkt in die Welt. Teil: Enter lädt echte Spielstände, Lager-Weg über Koop-Muster (WBP_AshLager); Platzhalter-Welten tun nichts. Aufgabe 9 prüft den Start.
- [x] **Prüfung:** `hm_pruefung.py worlds`: Bilder bei 1280, 1920, 2560 und 3440 Breite. In jedem Bild liegt der rechte Rand des linken Rahmens links vom linken Rand des rechten (Lage über `BFL_AshUI.ScreenRect`). Ein Weltname mit 30 Zeichen bleibt in der Zeile. Mit leerer Liste steht der Leer-Satz da. Kein Widget mit „Taste“ im Namen ist sichtbar.
- [x] **Commit:** `H:\ASH` „Hauptmenü 2: Seite Worlds“.
 Beleg 11.11.: `hm_pruefung.py worlds` 13 von 13 (Bilder 1280/1920/2560/3440, lange Namen, leere Liste in `H:/ASH/Saved/qa/hm/`).
### Aufgabe 3: Band und Continue
- [x] **Schritt 1:** `EINTRAEGE` in `WBP_AshMainMenu` auf sechs neue Schlüssel: `hm.continue`, `hm.worlds`, `hm.coop`, `hm.characters`, `hm.config`, `hm.quit`. Der `switch` in `Bestaetigen`: 0 Weiterspielen, 1 `WBP_AshWorlds` öffnen, 2 Koop-Seite wie bisher, 3 `WBP_AshCharacters` öffnen, 4 Einstellungen, 5 Rückfrage Beenden.
- [x] **Schritt 2:** Unterzeile von Continue: „<Charakter> · <Welt> · Day N, HH:MM“ aus `BFL_AshMenuDaten`. Ohne Stand ist der Eintrag gedimmt wie heute.
- [x] **Schritt 3:** Unten rechts (`Unten`): statt des Steam-Namens der Name des gewählten Charakters, das Steam-Bild bleibt.
- [x] **Schritt 4:** Größen-Regel: Untertitel, Unterzeile und Versionszeile auf Zusatzinfo-Werte.
- [x] **Schritt 5:** Continue bei nicht erreichbarer Freundes-Welt: gedimmt, Unterzeile „<Host> is offline“, und der Klick führt nach Worlds. Gebaut über `ContinueZeile`; Korrektur 11.11.: leere Zeile = kein Stand (grau, Satz „no saved game“), sonst hell und beim Öffnen gewählt. Offline-Zweig im Play nicht geprüft (Platzhalter liefert keinen Host).
- [x] **Prüfung:** `hm_pruefung.py band`: Bild bei 1280 und 1920. Sechs Einträge, der längste („Configuration“) endet vor der Band-Linie. Klick auf jeden Eintrag öffnet die richtige Seite (Klasse des obersten Widgets im SecondaryMenu). Die Unterzeile nennt den Charakter. Beleg 11.11.: Bild 1920 (`band_1920.png`) Continue hell, gewählt, Goldlinie über der Unterzeile; Klick je Eintrag im Play: Worlds → WBP_AshWorlds, Join Co-op → WBP_AshCoop, Configuration → WBP_AshSettings, Quit → Rückfrage sichtbar, Characters → Platzhalter-Zeile (Seite folgt Aufgabe 7), Continue gewählt/nicht gedimmt (Weiterspielen selbst nicht ausgelöst, würde das Spiel laden).
- [x] **Commit:** `H:\ASH` „Hauptmenü 3: Band mit sechs Einträgen“. Dazu Korrektur Worlds-Zeile: der Goldrand blieb bei Deckkraft 0 sichtbar (Rundkasten-Rand folgt der Deckkraft nicht) → `GrundWahl` ist eingeklappt, wenn nicht gewählt; nicht gewählt weißer Rand 8 %.

### Aufgabe 4: New World (Muster Einstellungen)
- [x] **Schritt 1:** `WBP_AshNewWorld`: zwei Rahmen in `Mitte169`. Links „New World“ mit drei Zeilen: Weltname (Eingabefeld), „Guests may bring“ und „Who may join“ als `WBP_AshSettingRow` mit ‹ Wert ›.
- [x] **Schritt 2:** Rechts die Erklärung zur gewählten Zeile wie in `WBP_AshSettings`: gewählter Wert groß (28), ein Satz Zusatzinfo, darunter die anderen Werte als Wertzeilen. Knöpfe Back und Hauptknopf „Create“.
- [x] **Schritt 3:** Vorgaben: „Gear and skills“ und „Friends“. Create legt die Welt an wie heute „Neues Spiel“ (`M_NEU`) und schreibt die Reise-Stufe in `SAV_ServerData.AshReiseStufe`. **Offen: „Who may join“ hat noch kein Feld im Welt-Stand und wird deshalb beim Anlegen nicht gespeichert (Worlds zeigt bis dahin „Friends“); kommt mit Aufgabe 6, wenn die Sitzungs-Einstellung feststeht.** Create bleibt in der Menü-Ebene: die Seite schließt, Worlds baut die Liste neu (Daten jetzt aus den echten Spielständen, ohne Spielstand die Platzhalter).
- [x] **Schritt 4:** Leerer oder doppelter Weltname: Create ist gedimmt, unter dem Feld steht der Grund.
- [x] **Prüfung:** `hm_pruefung.py neuewelt`: Bild bei 1280 und 1920. ‹ › wechselt die drei Stufen im Kreis, die Erklärung rechts wechselt mit. Mit leerem Namen ist Create gedimmt. Nach Create steht die Welt in Worlds, die Welt-Datei enthält die gewählte Stufe.
- [x] **Commit:** `H:\ASH` „Hauptmenü 4: Seite New World“.
 Beleg 11.11.: `hm_pruefung.py neuewelt` 12 von 12 (Bilder `neuewelt_*` in `H:/ASH/Saved/qa/hm/`, Fehler E/D, ‹ › im Kreis, Welt-Datei Reise=0, Welt erscheint in Worlds). Settings in Worlds öffnet dieselbe Seite im Änderungs-Modus (Titel „World settings“, Knopf „Save“, Name gesperrt); nur Aufruf gebaut, Speichern nicht im Play geprüft.

### Aufgabe 5: Backups
- [x] **Schritt 1:** `WBP_AshBackups` und `WBP_AshBackupRow` als Kopien von `WBP_AshWorlds` und `WBP_AshSaveRow`. Links „Backups“, rechts „Restore“.
- [x] **Schritt 2:** Zeile: Zeitpunkt als Name, darunter Welt und Spieltag, Marke „Automatic“ oder golden „Named“.
- [x] **Schritt 3:** Rechts: Bild, Zeitpunkt groß, zwei Wertzeilen („<Charakter> in this backup“, „Lost in this world“). Knöpfe Back, „World only“, Hauptknopf „World and character“.
- [x] **Entscheidung S7even 11.11.: „World only“ entfällt.** Es gibt rechts nur Back und den Hauptknopf „Restore“; in Schritt 3, 4 und 5 und in der Prüfung gilt nur dieser eine Weg, der Aufruf ist `SicherungZurueckholen(n)` mit Welt und Charakter.
- [x] **Schritt 4:** Der Knopf öffnet die Rückfrage (`FrageRahmen`, 440 breit). Der Text nennt, was verloren geht; bei „World only“ zusätzlich, dass der Charakter behält, was die Welt zurückbekommt.
- [x] **Schritt 5:** Aufruf `SicherungZurueckholen(n, MitCharakter)` aus dem Speicher-Umbau, bis dahin Platzhalter mit Log-Zeile.
- [x] **Prüfung:** `hm_pruefung.py backups`: Bild bei 1280 und 1920. Benannte Sicherung ist golden markiert. Ohne Sicherung steht der Leer-Satz. „World only“ zeigt die Rückfrage mit dem Zusatz, Nein schließt sie ohne Aufruf.
- [x] **Commit:** `H:\ASH` „Hauptmenü 5: Seite Backups“.
 Beleg 11.11.: `hm_pruefung.py backups` 12 von 12 (Bilder `backups_*` in `H:/ASH/Saved/qa/hm/`). **Teil: Die Liste zeigt noch die Platzhalter-Sicherungen** (`BFL_AshMenuDaten.Sicherungen`); die echten Sicherungen liegen im Welt-Stand (`SAV_ServerData.AshSicherungen`, Einträge `Kürzel|Unix-Zeit|Name|Nr|CharId`) und werden nach Aufgabe 10 angeschlossen. „Ja“ ruft `AC_AshCharakterClient.SicherungZurueckholen(Welt, Kürzel)` am Spieler-Controller auf, wenn die Welt-Datei existiert; bei Platzhalter-Welten nur eine Log-Zeile. Das echte Zurückholen ist im Menü nicht geprüft (Speicher-Chat hat es in Aufgabe 8 geprüft). Nur „World and character“, wie entschieden.

### Aufgabe 6: Join Co-op
- [x] **Schritt 1:** In `WBP_AshWorldRow` rechts die Reise-Regel der Welt als Marke (Zusatzinfo-Größe, golden bei „Everything“ und „World characters only“). Die Regel kommt aus den Sitzungs-Einstellungen, die der Host beim Start setzt.
- [x] **Schritt 2:** In `WBP_AshCoop` das rechte Fenster „Join“: Name groß, Zeile darunter, drei Wertzeilen („Guests may bring“, „You bring“, „Stays in <Welt>“). Bei der strengen Regel stattdessen ein Satz „You start with a new character in this world.“ oder „Your character in this world: Level N“.
- [x] **Schritt 2a: Warnung (S7even 11.11., wichtig).** Bleiben Vorräte zurück, öffnet „Join as <Charakter>“ zuerst die Rückfrage (`FrageRahmen`): „<Liste> will not come with you. They stay in <Welt>. Store them in a chest first if you want them safe.“ mit „Join anyway“ und „Back“. Die Liste nennt die Gegenstände mit Menge, bei mehr als vier Arten die ersten vier und „and N more“. Text über `ST_AshUI` mit deutscher Fassung.
- [x] **Schritt 3:** Hauptknopf „Join as <Charakter>“. Der Teil „Eröffnen“ der Koop-Seite entfällt, weil Worlds ihn ersetzt: ausblenden, nicht löschen.
- [x] **Schritt 4:** Größen-Regel auf die Zeilen der Koop-Seite. `WBP_AshCoop` in `Mitte169`, falls noch nicht.
- [x] **Prüfung:** `hm_pruefung.py coop`: Bild bei 1280 und 1920. Zwei Spieler im Editor-Play: Die Zeile der Host-Welt zeigt dessen Regel. Bei der strengen Regel steht rechts der Ersatz-Satz. Ohne Freund online steht der Leer-Satz.
- [x] **Commit:** `H:\ASH` „Hauptmenü 6: Join Co-op mit Reise-Regel“.
 Beleg 11.11.: `hm_pruefung.py coop` 19 von 19 (Bilder `coop_*` in `H:/ASH/Saved/qa/hm/`, Zeilen mit festen Testwerten). **Teil:** Ohne zweiten Rechner und ohne Steam sind die Zeilen aus festen Sätzen gebaut (`HmTest`, Art `t`); `Setzen(Sitzung)` liest `AshReise` aus der echten Sitzung, das ist im Editor-Play nicht gelaufen. „Bleibt zurück“ und die Welt, in der es liegt, kommen noch aus `BFL_AshMenuDaten.Beitritt` (Platzhalter); der Anschluss an die Charakter-Datei folgt mit Aufgabe 10. Auswahl in der Liste nur mit der Maus (Hoch/Runter wählt nichts), Enter tritt der gewählten Welt bei.
 Änderungen über den Text hinaus: (1) **Reise-Stufen korrigiert:** Menü und Speicher-Umbau zählten verkehrt (Menü 0 = nur Welt, Speicher 0 = alles). Jetzt überall 0 alles, 1 Ausrüstung und Können, 2 nur Welt-Charaktere (New World, Worlds, Zeile, Join). (2) Host: Worlds-Enter ruft `WBP_AshCoop.HmSitzungStart`; `LagerAuf` schreibt `AshReise` in die Sitzung und nimmt „Who may join“ für „nur Freunde“; der alte „Eröffnen“-Teil bleibt ausgeblendet. (3) Die alten Knöpfe „Spielstand wählen“ und „Freunde einladen“ der Koop-Seite sind jetzt „Back“ und „Join anyway“ in der Rückfrage (Namen `KnopfStand`, `KnopfEinladen` blieben), die Ereignisse zeigen auf `HmNein` und `HmGehe`, „Join as“ ist `KnopfStart`. (4) Beitritt per Code läuft über dieselbe Warnung (`HmCodeGefunden`). (5) Der Reiter Friends öffnet weiter nur das Steam-Overlay, dort gibt es keine Warnung.

### Aufgabe 7: Characters
- [x] **Schritt 1:** `WBP_AshCharacters` und `WBP_AshCharacterRow` als Kopien von Worlds und der Zeile. Links „Characters“, rechts „Character“.
- [x] **Schritt 2:** Zeile: Name, darunter „Last in <Welt> · N h played“, Marke „Level N“.
- [x] **Schritt 3:** Rechts: Bild der Figur allein vor schönem Hintergrund, Name groß, Zeile darunter, drei Wertzeilen (Skills, Carries, Last world). Knöpfe Delete, Appearance, Back, Hauptknopf „Choose“. Links unten „New Character“.
- [~] **Schritt 4:** Das Bild: eine Aufnahme der Figur am Editor-Platz aus Aufgabe 8 (SceneCapture auf ein RenderTarget, beim Wählen der Zeile neu). Bis Aufgabe 8 fertig ist, ein festes Platzhalter-Bild.
- [x] **Schritt 5:** Choose setzt `AshCurrentCharacter` und geht zurück ins Hauptmenü. Delete öffnet die Rückfrage und legt die Datei als `CHAR_<Id>_DELETED` beiseite.
- [x] **Prüfung:** `hm_pruefung.py characters`: Bild bei 1280 und 1920. Nach Choose steht der Name unten rechts im Hauptmenü und in der Unterzeile von Continue. Nach Delete fehlt der Charakter in der Liste, die Datei `CHAR_<Id>_DELETED` liegt vor und ist byte-gleich mit der alten.
- [x] **Commit:** `H:\ASH` „Hauptmenü 7: Seite Characters“.
 Beleg 11.11.: `hm_pruefung.py characters` 22 von 22 (Bilder `characters_*` in `H:/ASH/Saved/qa/hm/`; Testcharakter `CHAR_T1_Host` über `AC_AshCharakterClient.TestDateiSchreiben`, Optionen über `HmTestOptionen`). Choose: Name unten rechts und Unterzeile von Continue wechseln, Seite schließt. Delete: Rückfrage mit Namen, „Back“ lässt die Datei liegen, „Delete“ legt `CHAR_T1_Host_DELETED` byte-gleich (md5) an und entfernt das Original. **Teil, offen:** (1) Schritt 4: Das Bild der Figur ist noch das feste Platzhalter-Bild (SceneCapture folgt mit Aufgabe 8). (2) „New Character“ und „Appearance“ tun noch nichts (Log-Zeile), sie führen mit Aufgabe 8 auf den Editor-Platz. (3) Echte Charaktere zeigen Name und Stufe (aus der Charakter-Datei); Spielstunden, letzte Welt, Können und Trägt stehen als „—“, bis es eine Quelle dafür gibt; ohne echten Charakter zeigt die Liste die Platzhalter Runa und Halvar. (4) Die Unterzeile von Continue nennt den gewählten Charakter, Welt, Tag und Uhr sind noch Platzhalter (`ContinueZeile`). (5) `BFL_AshMenuDaten.AktuellerCharakter` liest `AshCurrentCharacter` aus `SAVE_LocalData`; im Editor heißt die Datei `CHAR_<Id>_Host`, gepackt `CHAR_<Id>` (wie `CharakterPlatzName`).
 Gelernt: `listen_logik` mit Namen (`nur`) leert trotzdem EventGraph, OnKeyDown und OnMouseButtonDown, schreibt sie aber nicht neu. Ein Lauf mit `nur` ohne Vollauf danach lässt die Seite ohne Ereignisse zurück (Worlds und Characters waren betroffen, beide danach mit Vollauf repariert). Ein Aufruf auf eine noch fehlende Funktion lässt die ganze Funktion leer (Prüfung in `chars_logik`).

### Aufgabe 8: Appearance am eigenen Platz der Lager-Karte
> Entschieden S7even 11.11.: eine Karte, zwei Plätze. Aufgabe 9a (Lager-Szene mit Himmel und Kulisse) wird **vor** dieser Aufgabe gebaut, weil der Editor-Platz in derselben Kulisse steht.
- [x] **Schritt 1:** Auf `L_AshLobby` einen Editor-Platz anlegen: eine Ecke ein paar Meter neben dem Feuer, mit der Kulisse aus Aufgabe 9a im Rücken (Haus und Bäume, durch die Tiefenschärfe weich). Vom Editor-Platz aus sind die Lager-Plätze nicht im Bild, und umgekehrt. Keine zweite Karten-Datei. Ein fester Platz für die Figur, ein Hauptlicht von vorn links (EV100 0,9 wie im alten Editor), Hintergrund dunkel und unscharf (Tiefenschärfe der Kamera).
- [x] **Schritt 2:** Kamera-Werte aus dem alten Editor: ganze Figur Abstand 420 cm, FOV 50, Figur links der Bildmitte; Gesicht 150 cm, FOV 30. Fahrt 0,6 s.
- [x] **Schritt 3:** Auf der Karte steht ein `BP_LobbyPod` oder eine eigene Figur mit `AC_AshFigur`. `WBP_AshCharacterPick` nimmt diese Figur statt des Pods im Lager (Funktion `FensterPod`/`FensterFigur` in `u5_u6_05_fenster.py` bekommt eine zweite Quelle).
- [x] **Schritt 4:** Fenster rechts in den Goldrahmen (`rahmen_um`), Titel „Appearance“. Unter dem Titel das Namensfeld (EditableText, höchstens 20 Zeichen, vorbelegt mit dem Steam-Namen), sofern S7even den eigenen Namen bestätigt.
- [x] **Schritt 5:** Wechsel: „New Character“ und „Appearance“ in Characters fahren die Kamera auf den Editor-Platz und öffnen das Fenster, ohne Laden. Kommt man aus dem Hauptmenü (nicht aus dem Lager), wird `L_AshLobby` dafür einmal geladen. Done schreibt Aussehen und Namen in die Charakter-Datei und geht zurück nach Characters. Back verwirft mit Rückfrage.
- [~] **Schritt 6 (entfällt: Appearance bleibt im Lager-Band sichtbar und öffnet den Editor-Platz):** Im Lager den Eintrag Appearance aus dem Band nehmen (`u5_u6_05b_lager_eintrag.py` rückwärts: Eintrag ausblenden, nicht löschen).
> **Stand 11.11. (Bau-Chat 4), ohne neue Datei:** (c) gebaut: `WBP_AshCharacterPick` im Goldrahmen „Appearance“, darunter `NameFeld` (Funktionen `HmNameQuelle`, `HmNameSetzen`, `HmNameKappen`, Kürzung auf 20 Zeichen per Zeitgeber), vorbelegt mit dem gewählten Charakter, sonst Steam-Name; Play: „Testa“ steht drin, langer Text wird auf 20 gekürzt, Bild `aussehen_1920.png`/`_1280.png`. (e) Lager-Band zurück auf fünf Einträge (L4 = Back, L5 = Appearance eingeklappt, nicht gelöscht); im Play noch nicht geprüft (Editor hängt, siehe Übergabe). **Achtung:** Bis (a), (b), (d) (brauchen `BP_AshEditorFigur`, nicht freigegeben) gibt es keinen Weg zum Aussehen-Fenster mehr: „Appearance“ und „New Character“ in Characters tun nichts. Offen: (a), (b), (d).
- [ ] **Prüfung:** `hm_pruefung.py aussehen`: Bild der ganzen Figur und des Gesichts bei 1920. Im Bild steht genau eine Figur. ‹ › am Kopf ändert die Figur sichtbar (zwei Bilder, verschieden). Nach Done enthält die Charakter-Datei den neuen Code und Namen. Das Lager hat fünf Einträge.
- [x] **Commit:** `H:\ASH` `3217008`, `G:\Game` `e73517c11`. Beleg 11.11. nachts: Die Figur `BP_AshEditorFigur` (Kind von `BP_LobbyPod`, nur zur Laufzeit erzeugt, weil das Lager jeden `BP_LobbyPod` als Platz zählt) steht auf `Marke_Editor_Platz`; Kameras `CameraActor_0` (Ganz), `CameraActor_2` (Gesicht) mit Blende 22; Bilder `ed1_*`, `ed2_*`, `ed3_*`, `ed4_*` in `H:/ASH/Saved/qa/hm/`. Nicht gebaut: `hm_pruefung.py aussehen` als Skript.

### Aufgabe 9: Erster Start, Lager-Regel, Zurück
- [x] **Schritt 1 (11.11. nachts, Play geprüft: erster Start → Aussehen → Done → Worlds):** Erster Start: Gibt es keinen Charakter, öffnen Worlds, Join Co-op und Continue zuerst Appearance. Nach Done geht es dorthin weiter, wo man hinwollte (gemerktes Ziel in `WBP_AshMainMenu`).
- [x] **Schritt 2 (11.11., Bau-Chat 5):** Lager-Regel: Enter in einer Welt mit „Nobody“ startet direkt (`StartGame` ohne Lager). Beitritt in eine laufende Welt landet direkt im Spiel, in eine noch nicht gestartete im Lager. Beleg: „Who may join“ liegt jetzt in der Welt-Datei (`SAV_ServerData.AshWerDarf`, New World schreibt es beim Anlegen und im Änderungs-Modus, Worlds liest es); Play: Welt mit Nobody → Enter, Lager nie da, `servertravel L_AshWorld` abgesetzt; Welt mit Everyone → Enter, Lager da. Beitritt in laufende Welt: nicht prüfbar ohne zweiten Rechner.
- [x] **Schritt 3 (11.11.):** Zurück: Esc und Back gehen auf jeder Seite genau eine Ebene zurück (Rückfrage zu, dann Seite zu, dann Hauptmenü). Als Kette im Prüfskript durchgehen. Beleg: `hm_pruefung.py zurueck` 6 von 6 (Worlds, New World, Backups, Characters mit Rückfrage, Join Co-op, Lager; Coop hat jetzt `HmZurueck`). Nicht in der Kette: das Aussehen-Fenster (Pick).
- [~] **Prüfung (Teil: Zurück-Kette und Solo/Offen belegt, erster Start offen):** `hm_pruefung.py start`: Ohne Charakter-Datei öffnet Worlds das Aussehen-Fenster, nach Done ist Worlds offen. Solo-Welt: nach Enter läuft das Spiel, das Lager-Widget war nie sichtbar. Von jeder der sieben Seiten führt Esc in höchstens drei Schritten ins Hauptmenü, nie auf einen leeren Bildschirm.
- [ ] **Commit:** `H:\ASH` „Hauptmenü 9: erster Start, Lager-Regel, Zurück“.

### Aufgabe 9a: Lager-Szene (S7even 11.11.)
- [x] **Schritt 1:** Bestand lesen: Karte `L_AshLobby`, Plätze der `BP_LobbyPod`, Feuer, Licht, Kamera. Vorher-Bild bei 1920.
- [ ] **Entscheidung S7even 11.11.: Das Dekorieren macht S7even selbst.** Der Bau-Chat baut auf `L_AshLobby` nur das Gerüst: Himmel (Schritt 4), die vier Figuren-Plätze im Halbkreis (Schritt 3), den Editor-Platz (Aufgabe 8 Schritt 1), die Kameras (Schritt 5) und je Platz eine sichtbare Markierung im Editor, damit S7even sieht, wo Figuren und Kameras stehen. Haus, Bäume, Feuerstelle und alles Schmückende setzt S7even von Hand. Danach richtet der Bau-Chat nur noch Kameras und Belichtung nach und macht die Bilder. Eine kurze Anleitung „wo steht was, was darf ich verschieben“ kommt als § in `docs/anleitungen/editor-einstellungen.md`.
- [ ] **Schritt 2 (macht S7even):** Kulisse: ein Haus aus House-Forge-Teilen im Hintergrund, ein paar Bäume, die Feuerstelle im Vordergrund. Der Editor-Platz aus Aufgabe 8 steht in derselben Kulisse. Nur Teile mit Quelle im Projekt (House Forge unter `/Game/Ash/Buildings/`), Herkunft steht schon in `docs/reference/lager-lizenzen.md`.
- [x] **Schritt 3:** Die vier Figuren-Plätze im Halbkreis um das Feuer, zur Kamera offen, alle Figuren zum Feuer gedreht. Namen und Schilder („ready“) bleiben über den Köpfen lesbar und überdecken sich nicht.
- [~] **Schritt 4:** Licht über Ultra Dynamic Sky (`/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky`, wie auf `L_AshTests`): den Himmel auf die Karte setzen, feste Uhrzeit früher Nachmittag, Zeit läuft nicht. Die vier festen Lichter der Karte vorher lesen und nur die ersetzen, die Sonne und Himmel nachbilden; nichts löschen, ausblenden und auf die Löschliste. Der Himmel gilt für Lager und Editor-Platz. Das Feuer brennt weiter, wirkt aber nur noch als Farbtupfer. Belichtung so, dass Gesichter und Kleidung klar zu sehen sind (kein Gegenlicht auf die Figuren).
- [~] **Schritt 5:** Kamera so, dass das Band links (620 breit) keine Figur verdeckt.
- [ ] **Prüfung:** `hm_pruefung.py lager`: Bilder mit einem, zwei und vier Spielern bei 1280 und 1920. Keine Figur liegt hinter dem Band, kein Schild überdeckt ein anderes, alle Figuren stehen auf dem Boden (Füße nicht in der Luft, nicht im Feuer). Nahbild von vorn je Figur.
- [ ] **Commit:** `H:\ASH` „Hauptmenü 9a: Lager-Szene mit Haus, Halbkreis und Tageslicht“.
 **Gerüst gebaut 11.11. (HALT, S7even dekoriert):** `Tools/hm_lager.py geruest` (idempotent). Bestand: 131 Actors, Himmelskugel plus feste Sonne, Feuer, vier `BP_LobbyPod`, zwei Kameras (die Lager-Ansicht nutzt `CameraActor`, Sichtfeld 40; Bild `lager_vorher_1920.png`). Gebaut: Himmel `Ultra_Dynamic_Sky` (14:00, Zeit steht), alte Sonne, `SkyLight`, Himmelskugel und `VolumetricCloud` nur ausgeblendet (Löschliste), die vier Pods im Halbkreis um das Feuer (R 3,3 m, Figuren schauen zum Feuer, Pod-Yaw = Blick + 180), `CameraActor` verschoben (16 m Abstand, Halbkreis rechts vom Band; Bild `lager_geruest_1920.png`), Editor-Platz 7,6 m östlich mit `Kamera_Editor_Ganz` (FOV 50, 420 cm) und `Kamera_Editor_Gesicht` (FOV 30, 150 cm), Markierungen (Scheiben und Texte, im Spiel ausgeblendet) im Ordner `Lager-Geruest`. Anleitung: `docs/anleitungen/editor-einstellungen.md` § 64. **Nachtrag 11.11. (17:10):** Kamera auf 19 m Abstand, alle vier Plätze liegen bei 1280 und 1920 ganz im Bild rechts vom Band (`lager_geruest_1920.png`, `lager_geruest_1280.png`, ein Spieler). **Nachtrag 11.11. (Bau-Chat 4):** Bilder mit zwei und vier belegten Plätzen (Play-Schritt `pods` ruft `Load Pod` am `BP_LobbyPod`, ohne Spielerdaten, darum erscheinen die Zusatz-Figuren nur als Köpfe): `lager_2_1920.png`, `lager_4_1920.png`, `lager_4_1280.png` in `H:/ASH/Saved/qa/hm/`. Kein Namensschild überdeckt ein anderes (auch ein langer Name), das Band verdeckt keine Figur. Echte Figuren je Platz und Nahbild brauchen weiter mehrere Clients. **Offen:** Schritt 2 (S7even, bleibt offener Punkt), Belichtung der Gesichter und Kamera-Feinjustage nach dem Dekorieren, Bilder mit 2 und 4 Spielern und Nahbild je Figur (brauchen mehrere Clients und die Speicher-Behebung `LoadPlayer`, wartet), Commit „Hauptmenü 9a: Lager-Szene mit Haus, Halbkreis und Tageslicht“.

### Aufgabe 10: Gebaute Menüs nachziehen, Handtest
- [ ] **Schritt 1:** Größen-Regel auf die schon gebauten Menüs: Lager-Band (Unterzeile „not ready yet“, Kopfzeile), Pausenmenü, Einstellungen (Erklärtext rechts), Rückfragen. Je Menü ein Bild vorher und nachher.
- [ ] **Schritt 2:** `Tools/ash_fenster_pruefung.py` laufen lassen: weiter 52 von 52.
- [ ] **Schritt 3:** Sprachbeleg im eigenständigen Spiel: `-game -culture=en` und `-game -culture=de`, je ein Bild von Hauptmenü, Worlds und Characters. Kein deutscher Text sprengt einen Knopf.
- [ ] **Schritt 4:** Testkarte `L_AshTests`: Schild und Prüfpunkt „Menü“ im passenden Hof, `Tools/testkarte_v2/umzug.json` nachziehen.
- [ ] **Schritt 5:** Handtest als Artifact-Seite mit Urteils-Knöpfen, Liste in `docs/tests/2026-11-10-hauptmenue-handtest.md`: je Seite ein Punkt, dazu erster Start, Solo ohne Lager, Koop mit Lager, Zurück-Kette, Breitbild.
- [ ] **Commit:** `H:\ASH` und `G:\Game` „Hauptmenü 10: gebaute Menüs nachgezogen, Handtest“.

## Abschluss
- Bericht nach `docs/analysis/` (Gebaut mit Commits · Entscheidungen · Gelernt · Fehler · Offen).
- `docs/STAND.md` und Kapitel-Tabelle in `docs/ROADMAP.md` nachtragen.
- Löschliste für S7even: `WBP_AshSaveWindow` (ersetzt durch `WBP_AshWorlds`), der ausgeblendete Teil „Eröffnen“ in `WBP_AshCoop`, der ausgeblendete Lager-Eintrag Appearance.

## Was dieser Plan nicht baut
- Die Speicher-Logik selbst ([Plan Speicher-Umbau](2026-11-10-speicher-umbau.md)).
- Die Frau als Figur, Barbier im Spiel.
- Controller-Bedienung über das hinaus, was die gebauten Menüs heute können.
