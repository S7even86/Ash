# Bericht: Tiere eingebaut

S7even 30.10.: alles eigenständig prüfen, Tiere einbauen und animieren, alle sollen funktionieren, Beute und KI in Gruppen wie Flüchten oder Angreifen je Tierart.

## Gebaut
- **35 Bodentiere** als Kinder von `BP_AshEnemy_Wolf` unter `/Game/Ash/Characters/Animals` mit eigenem Animations-Blueprint, Kadaver unter `/Game/Ash/Items/Animals`, Werte in `DT_AshEnemyAttributes`. Bau: `Tools/archiv-altes-ash/create_tiere.py`, `Tools/archiv-altes-ash/add_wolf.mjs tiere` und `abp`.
- **Drei Verhaltensgruppen** (`AC_AshWolf.Behavior`). Greift an: Einzelwolf, Alphawolf, Bär, Barghest, Ripper Dog, Krokodil, Viper, Skorpion. Wehrt sich nach Treffer: Wildschwein, Wildsau, Hirsch, Stier, Eber, Bock, Widder, Hahn. Flieht: alle übrigen, über `PreyTick`.
- **Herde** `BP_AshAnimalHerd`: Tiere erscheinen nur nahe am Spieler, verschwinden in der Ferne, Rückkehr nach Spieltagen.
- **Adler und 5 Fischarten** als `BP_AshAmbient_*`: ziehen Kreise, Treffer gibt Kadaver.
- **Beute:** 17 Listen `Ash_Tier_*`, neuer Gegenstand `Ash_Feather` (Symbol vorerst Stoff). Feder in Testkiste `Ash_Debug_Roh_Tier`.
- **Stier** in dunkler Farbe (`M_AshStier`). **Jungtiere** verkleinert, wie S7even entschied.
- **Testkarte:** Ordner `V2/Neu/Tiere`, Herden, Schilder, Prüfpunkte `V2_tier_<Id>_P`, Navigations-Volumen, Critters-Kulisse. Skript `Tools/testkarte_v2/tiere.py`.

## Geprüft
- `Tools/archiv-altes-ash/check_tiere_alle.py` im Play: alle Bodentiere erscheinen, haben ihren Animations-Blueprint, sterben und hinterlassen einen Kadaver mit Beuteliste. Der Bär erschien im Durchlauf nicht, weil der Prüfpunkt im Hang lag; direkt geprüft erscheint er.
- Biss belegt bei Barghest und Skorpion. Flucht belegt bei Hirschkuh, Kuh. Adler, Barsch, Hai: Kreisbewegung, Treffer über `apply_damage`, Kadaver.

## Entscheidungen
- Rudel = bisheriger Wolf aus Forest/Animal Variety mit Revier, nachts. Einzelwolf = AnimX T24. Alpha = ROG T34.

## Gelernt
- `load_blueprint_class` geht im Play nicht, `load_asset(...).generated_class()` schon.
- Klassen-Variablen: `BlueprintEditorLibrary.add_member_variable` + `get_class_reference_type`, das MCP-Werkzeug kann sie nicht.
- Außerhalb eines NavMeshBoundsVolume entsteht kein Netz, auch nicht um Invoker.
- Spawn höher als die Kapsel, sonst steckt das Tier im Boden.
- `Game|Damage|EventAnyDamage` ist der DSL-Name des Treffer-Ereignisses.

## Fehler
- `AC_AshKampf.DrehTick` meldet im Play tausendfach „Accessed None GetController“. Es gehört zur Spielerfigur, nicht zu den Tieren, und ist nicht behoben.

## Offen
- Handtest: `archiv/vor-umps/tests/seiten/tiere-handtest.html`. Koop, Bildrate und echter Pfeilschuss auf Adler und Fische sind ungeprüft, Critters-Kulisse nicht im Bild geprüft.
- Nicht gebaut: 3 Felle und zufällige Farbtöne, zufällige Größen, Fangen der Fische mit der Angel, Quest-Einbindung des Alphawolfs.
- Krake läuft an Land, Fische leben nur im Badeteich, Adler nur auf der Testkarte. Einzelne Tiere haben Ersatz-Clips: Viper, Skorpion und die Tiere aus Animal Pack Ultra haben keine Treffer-Reaktion.
- AnimX T24 hat 487.000 Ecken; als Einzeltier gedacht, Leistung nicht gemessen.
- `Ash_Feather` ohne eigenes Symbol, Modell und Verwendung. `DT_Items` und `DT_LootLists` nicht committet, weil dort Änderungen anderer Chats liegen.

## Nachtrag Zucht (30.10.)
- **Gebaut:** `AC_AshZucht`, `BP_AshZuchtBase`, `BP_AshZucht_<Huhn|Schwein|Rind|Schaf|Ziege>` unter `/Game/Ash/Systems/Farming`. Bauen an der Werkbank (20 Holz, 10 Fasern, 2 Fleisch), jeder Trog bringt ein Startpaar mit. Testkarte: Ordner `V2/Neu/Zucht`.
- **Regel:** täglich 1 Futter; mit Futter, mindestens einem lebenden Weibchen und Männchen und unter 8 Tieren kommt täglich ein Jungtier, alle 2 Tage wird eines erwachsen (Zufall männlich/weiblich). Hühner legen Eier, Schafe geben Wolle in den Trog.
- **Geprüft:** Huhn über 8 Spieltage mit `Tools/archiv-altes-ash/check_zucht.py`: Geburt, Wachsen, Futterverbrauch, Hahn getötet -> keine Geburt bis ein Jungtier zum Hahn wurde.
- **Speichern (gelöst):** Zahlen stehen in der Werteliste der Zuchtstelle (`BP_AshZuchtBase.GetFormattedVariables_BPI`), `LoadData_BPI` liest sie zurück und stellt die Tiere neu auf. Geprüft mit `Tools/archiv-altes-ash/check_zucht_save.py` im laufenden Spiel über `SaveLevelData`/`LoadLevelData`: 2 Hennen gespeichert, getötet, geladen -> wieder 2, keine doppelten Tiere, ein Trog. Noch nicht geprüft: echter Spielstand auf der Platte über das Hauptmenü, von Hand gebauter Trog.
- **Gelernt:** `LoadData_BPI` der Bau-Basis ist nachgebaut, Parent-Knoten gehen im DSL nicht. Ändert ESRPG die Basis, muss die Kopie mit. Beim Laden mitten im Spiel meldet ESRPG „Issue in the LoadData_BPI … BP_AshPlayerCharacter“, das gehört zur Spielfigur und nicht zur Zucht.
- **Offen:** Tiere bleiben nicht im Gehege, Zaun fehlt; Trogmodell für Rind, Schaf, Ziege ist der leere Schweinetrog; Symbol vorerst vom Vorrat; Milch fehlt als Gegenstand; Tempo (täglich) nicht abgestimmt.

## Nachtrag Stall und Gehege (31.10.)
Entwurf: `superpowers/specs/2026-10-31-stall-gehege-design.md`. Ersetzt die Zucht am Trog.
- **Gebaut:** `BP_AshStall` (ein Stall für alle Arten, je Art ein `AC_AshZucht`), `BP_AshTrog`, `BP_AshZaun`, `BP_AshZaunTor`, Rezepte an der Werkbank, Lockfutter je Zuchttier, fünf Testgehege auf `L_AshTests_V2`. Skripte: `setup_zucht.py stall`, `setup_gehege.py`, `setup_lockfutter.py`, `add_wolf.mjs gehege`.
- **Entscheidungen:** Fläche des Umrisses bestimmt die Tierzahl, alle Arten teilen sie (Huhn 2 m², Schwein, Schaf, Ziege 6 m², Rind 12 m², höchstens 20 je Art). Die Prüfung rechnet nur mit der Lage der Zaunteile, Hänge stören also nicht. Tore sind so lang wie ein Zaunfeld.
- **Im Spiel geprüft:** Gehege dicht 144 m², Tor auf und zu, fehlendes Feld, nur eigener Trog, Füttern, Paarung, Jungtier, Platzgrenze, Folgen mit Futter, Aufnahme ins Gehege, Zahlen speichern und laden.
- **Nicht geprüft:** Bauen und Einrasten von Hand, Laufen zum Trog im Bild, Eier und Wolle im Stall, Fütterung gemischter Gehege, Laden über das Hauptmenü, Koop, Bildrate.
- **Offen:** Modelle (Stall ist vorläufig der Brushify-Heuschuppen, Zaun und Tor Windmills, Trog Medieval Game Environment; Vergleichsseite `archiv/vor-umps/tests/seiten/stall-vergleich.html`). Der Trog nimmt noch jeden Gegenstand an. Beim Laden mitten im Spiel blieb ein altes Tier stehen.
- **Gelöscht (Ja von S7even, 31.10.):** `BP_AshZucht_<Art>` und die Tabellenzeilen `Ash_Zucht_*`, `Ash_Build_Zucht_*`, `Ash_Recipe_Zucht_*`, Sicherung in `Tools/ash_tables/backup/*_ZuchtAlt_*`.
- **Gelernt:** Actor-Tags an ESRPG-Bauteilen sind im Spiel leer, deshalb über Klassen suchen. `select` im DSL rechnet beide Zweige, ein Array-Zugriff auf ein leeres Feld wirft dann Fehler. Abgebrochene DSL-Läufe lassen Knoten stehen, die jeden Compile stoppen.

## Nachtrag Ställe, Zäune, Pfosten (31.10., Nacht)
Auftrag S7even: Stall wie in der Demokarte, derselbe in den Holzteilen von House Forge, beide voll funktionsfähig; Zäune in Holz und Stein, Einrasten geradeaus und im rechten Winkel, Pfosten freiwillig.
- **Gebaut:** `BP_AshStall` mit `SM_AshStall_Demo` (aus dem Stall von S7even in `Windmills_Demo`, 58 Teile verschmolzen), `BP_AshStall_Holz` mit `SM_AshStall_Holz` (26 House-Forge-Holzteile, 6 × 9 m). Je 2 Doppeltüren und 3 Fenster, `AC_AshStallTuer`. Zaun, Tor und `BP_AshZaunPfosten` in Holz und Stein. Testkarte: fünf Gehege von 24 × 24 m (32 Felder). Skripte: `stall_verschmelzen.py`, `setup_gehege.py zaun`, `setup_zucht.py stall`, `check_gehege_bau.py`.
- **Entscheidungen:** Türen und Fensterläden bleiben einzelne Teile und gehen auf, wenn ein Spieler näher als 4 m ist; das läuft auf jedem Rechner selbst und muss nicht übertragen werden. Zaunfelder sind 3 m lang und ohne Pfosten, Pfosten sind ein eigenes Teil und stecken 1,5 m tief, damit nichts gestaucht wird. Tore bringen ihren Angelpfosten mit. Der Holzstall hat wegen der Modelle zwei einzelne Türen nebeneinander als Doppeltür, Türen sind 1,1 m breit. Die Tiere warten vor dem Tor, ins Innere gehen sie nicht.
- **Im Spiel geprüft:** Einrasten geradeaus, links, rechts, schiefe Eingabe wird auf 90 Grad gerundet, zurück wird geradeaus. Setzen über Vorschau und FinishBuild für alle Zaunteile, Trog und Holzstall; Scheunenstall nur auf flachem Gelände bestätigt. Geländer und Tor blockieren, offenes Tor lässt durch und meldet das Gehege offen. Fläche 577 m², Paarung und Jungtier im Holzstall, Speichern der Zahlen. Türen und Läden öffnen, Durchgang durch die offene Tür bei beiden Ställen frei.
- **Optimiert:** Die Gehege-Messung nimmt nur noch Zaunteile im Umkreis von 33 m. Vorher brach Play bei fünf großen Gehegen mit „Infinite loop“ ab. Türtakt ruht, wenn kein Spieler näher als 30 m ist. Beide Ställe und alle Zaunmodelle nutzen Nanite. Die Stützpunkte der Ställe liegen eng, damit sie auf leichten Hängen stehen.
- **Nicht geprüft:** Fensterläden und Türen im Bild (nur die Winkel), Bauen von Hand mit Maus, Hänge beim Scheunenstall, Koop, Bildrate, Laden über das Hauptmenü, Anlocken nach diesem Umbau (Logik unverändert).
- **Offen:** Symbole für Stall und Pfosten sind Platzhalter. Der Trog nimmt noch jeden Gegenstand an. Über dem Stall gibt es keine Restzeit, nur Zustand und Platz. Der House-Forge-Holzsatz wirkt im Bild steinig, das ist das Modell. Modular Town liegt ungenutzt im Lager (7 GB), Löschen nur mit Ja von S7even.
