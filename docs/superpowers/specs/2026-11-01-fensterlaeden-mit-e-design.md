# Fensterläden und Stall-Türen mit E – Entwurf

Stand 02.11.2026, Chat „Bauen“. Gebaut auf Platz 23 der [Reihenfolge](../../archiv/vor-umps/analysis/2026-11-01-reihenfolge-chats.md), im Spiel mit zwei Spielern geprüft (`Tools/archiv-altes-ash/check_laden.py`), Handtest offen. Abschnitt „Im Editor geklärt“ steht am Schluss.

## Ziel

Läden und Fenster lassen sich mit E öffnen und schließen. Nichts geht mehr von selbst auf.

## Vorgaben von S7even

- 01.11., über den Koordinator: „aktuell geht alle automatisch auf, das soll man aber mit E öffnen und schließen können“.
- 01.11., Frage F17 auf der Koordinator-Seite: „Einzeln“. Jeder Laden am Stall geht für sich auf und zu, auch die oberen, nicht mit dem Tor gekoppelt.
- 28.10., Handtest: Das Fenster lässt sich nicht öffnen.
- Der [Bauteile-Entwurf](../../archiv/vor-umps/superpowers/specs/2026-10-27-bauteile-house-forge-design.md) hatte Läden zum Öffnen ausgeklammert. Das ist damit überholt.

## Lösung

### Was heute aufgeht

| Teil | Heute | Klassen |
|---|---|---|
| Tür, Bogen-Tür (Bauteil) | mit E | `BP_AshBuild_Door`, `BP_AshBuild_DoorArc`, Kinder von `BP_Building_Door` |
| Weidetor | mit E | `BP_AshZaunTor`, Kind von `BP_Building_Fence_Gate_Base` |
| Fenster und Läden (Bauteil) | gar nicht, sie stehen fest | `BP_AshBuild_Window` (Stroh, Stein), `BP_AshBuild_WindowShutter_L`/`_R` (Holz), `BP_AshBuild_WindowShutterArc_L`/`_R` (Stein) |
| Stall: 2 Doppeltüren, 3 Fensterpaare, zusammen 10 Teile | von selbst, sobald ein Spieler näher als 4 m ist | `AC_AshStallTuer` in `BP_AshStall`, `BP_AshStall_Holz` erbt es |

Nach Dateilage ist der Stall die einzige Automatik im Spiel. Zwei Türen aus fremden Paketen könnten von selbst aufgehen (`BP_Door` in `Vendor/Modular_MedievalTown_WI`, `BP_MH_02_Door_01` in `Vendor/Medieval_Environment`), sie werden aber nirgends benutzt.

### Automatik

Sie wird abgeschaltet, nicht durch Nähe ersetzt. Spielersuche und Ruhe ab 30 m entfallen damit.

### Wie E in ESRPG läuft

Der Rechner des Spielers sucht das Ziel mit einem Kamerastrahl auf Kanal Visibility. Der Treffer darf höchstens `UsableRange` (300 cm) von der Figur entfernt sein, der Actor muss `BPI_InteractionObject` haben. Der Server ruft dann `TryInteract_BPI(Release, PlayerController)`. Den Hinweis liefert `GetInteractionText_BPI`, aber nur, wenn `CheckCanInteract_BPI` wahr ist.

Die Tür hat diese Schnittstelle: `TryInteract_BPI` ruft bei `Release` `TryOpenCloseDoor`, das ruft `OpenDoor` oder `CloseDoor` im Türrahmen. `DoorIsOpened` wird übertragen, eine Zeitleiste dreht `DoorAxis`.

Übernommen wird: Der Server schaltet, nur bei `Release` wie die Tür, der Hinweis folgt dem Zustand, dazu die Töne `SC_Door_Open` und `SC_Door_Close` über den vorhandenen Multicast der Grundklasse. `esrpg-intern.md` widerspricht sich zu `Release` (Zeile 90 und 214). Gemessen kommt je Druck ein Signal (`Tools/archiv-altes-ash/add_water.mjs`), es gilt also Zeile 90.

Drei Dinge gehen nicht wie bei der Tür:

1. **Die Schnittstelle fehlt.** Läden und Fenster stammen von `BP_Building_BaseObject` ab, die sie nicht hat. Weder Python noch das Blueprint-Werkzeug von UE 5.8 können sie eintragen.
2. **Die Wand ist im Weg.** Die Hüllen der Fensterwände sind fast ganz zu: Holz, groß, Stein und Stein-Bogen haben eine Hülle, Holz-Bogen zwei, Stroh vier mit einem kleinen Spalt. Gerechnet trifft ein senkrechter Strahl von beiden Seiten fast immer zuerst die Wand. Einen freien Durchgang wie im Türrahmen gibt es nicht.
3. **Der Stall belegt E schon.** E öffnet dort das Stall-Fenster, und ESRPG gibt nur den Actor weiter, nicht das getroffene Teil.

### Läden an den Bauteilen

- **Schnittstelle:** einmal je Klasse von Hand eintragen (Class Settings, Implemented Interfaces), 5 Klassen. Die sieben Funktionen schreibt danach das Skript. Laut Abzug ist das unbedenklich: `BP_Building_Door` trägt die Schnittstelle genauso auf derselben Grundklasse. Geschrieben hat so etwas in Ash aber noch niemand, darum erst an `BP_AshBuild_WindowShutter_L` probieren. `check_hausteile.py klassen` prüft künftig, dass sie da ist, weil `setup_hausteile.py` sie beim Neuanlegen verlieren würde.
- **Griff:** unsichtbare Kiste `AshGriff` im Laden, gebaut wie `AshLauframpe` in `Tools/setup_hausteile.py`. Sie blockiert nur Visibility und seit dem 02.11. die Kamera (`check_laden.py bau`: Mit dem Rücken zur Wand lag die Schulterkamera sonst in ihr, jeder Strahl begann im Griff und traf den Laden), ragt quer zur Wand rund ±50 cm heraus (die Hüllen reichen bis 44 cm) und bleibt beim Schwenken stehen. Bei Fensterpaaren deckt sie nur die eigene Hälfte ab.
- **Folgen des Griffs:** E, Hammer und Waffen treffen an dieser Stelle den Laden, das ist gewollt. Die Wand dahinter erreicht man daneben, andocken ebenso. Die Bauvorschau stört er nicht: Der Bau-Strahl nimmt die eigene Vorschau aus, ungebaute Teile überlappen nur.
- **Bedienung:** Jeder Laden schaltet einzeln, im Grundzustand ist er zu. Hinweis „Öffnen“ oder „Schließen“ wie bei der Tür.
- **Stufen:** Nur `BP_AshBuild_Window` lässt sich aufwerten. Stroh und Stein haben die Angel auf entgegengesetzten Seiten (Gier 180 und 0), das Vorzeichen des Winkels hängt also an der Stufe (Schalter `Spiegeln` an der Komponente). Beim Aufwerten geht der Laden zu, sonst stimmt der gemerkte Zu-Winkel nicht mehr: `BP_AshBuild_Window.CompleteUpgrade` ruft zuerst `Zuruecksetzen`.
- **Speichern:** Der Zustand wird nicht gespeichert, nach dem Laden sind alle Läden zu. Falls das stört, geht es nachträglich über `GetFormattedVariables_BPI` wie bei der Zucht.

### Stall

`BP_AshStall` hat die Schnittstelle von `BP_Building_Fridge` und bekommt ein eigenes E:

- `AshZielTeil(PlayerController)` schießt denselben Strahl wie ESRPG und liest den Merker `Beweg<n>` der getroffenen Komponente, sonst −1.
- `TryInteract_BPI`: bei `Release` und einem Teil dieses Teil schalten, bei einer Doppeltür beide Flügel, sonst `OpenContainer_BPI` wie bisher. Das ersetzt die Logik des Elternteils, Vorbilder sind `BP_AshGrindstone` (eigenes E ohne Eltern-Aufruf) und der Abzug von `BP_LootContainer` (dieselbe eine Zeile).
- `GetInteractionText_BPI`: für ein Teil „Öffnen“ oder „Schließen“, sonst der Text des Stall-Fensters. Ohne Eltern-Aufruf, den legt das Werkzeug bei Schnittstellen-Funktionen nicht an (`Tools/archiv-altes-ash/baum_setup.py`).

So trifft E auch den offenen Flügel und wirkt von innen, Hammer und Waffen bleiben unberührt, und Ash/Content bekommt keine neue Datei. Die Flügel haben Kollision: Eine zu Tür hält den Spieler jetzt auf.

Was zusammen schaltet (Nummern aus `Tools/archiv-altes-ash/stall_beweglich.json`):

| Teil | Nummern | Schaltet |
|---|---|---|
| Obere Läden | 0, 1 | jeder einzeln |
| Rückfenster | 2, 3, 4, 5 | jeder einzeln |
| Seitentür | 6, 7 | beide Flügel zusammen |
| Großes Tor | 8, 9 | beide Flügel zusammen |

Dass die Doppeltüren zusammen schalten, ist eine Annahme: „Einzeln“ galt den Läden, und eine Doppeltür ist eine Tür. Der Handtest zeigt, ob es so passt.

**Obere Läden: eigene Reichweite.** Sie hängen ab 4,1 m. ESRPG nimmt ein Ziel nur, wenn der Treffer höchstens `UsableRange` (300 cm) von der Figur entfernt ist, vom Boden also bis etwa 3,9 m Höhe. Der Strahl selbst reicht 10 m, und der Server prüft die Reichweite nicht nach.

Darum ein kleiner Eingriff in `BP_InteractionComponent.UpdateTargetActor`: Eine neue Funktion `AshReichweite(Komponente)` liefert 600 cm, wenn die getroffene Komponente den Merker `AshWeit` trägt, sonst `UsableRange`. Der Vergleich nimmt diesen Wert. Den Merker bekommen nur die Teile 0 und 1. Für alles andere im Spiel bleibt es bei 300 cm. Die Knoten werden umgehängt wie bei `AshEinsturzErstatten`, der Graph wird nicht neu geschrieben, und es kommt ein Eintrag in `docs/reference/esrpg-lehren.md`. Man schaut also den Laden an und drückt E, aus bis zu etwa 4 m Abstand.

Verworfen: Eine Griff-Kiste nach unten ziehen. Der Strahl trifft die Kiste auf Höhe des Ladens, also weiter als 300 cm. Es hilft nur, unter den Laden auf die leere Bretterwand zu zielen, oder eine rund 3 m tiefe unsichtbare Kiste vor der Wand, die dann bei schräger Sicht den falschen Laden liefert. `UsableRange` allgemein höher setzen scheidet ebenfalls aus, weil dann alles andere im Spiel auch auf 6 m greifbar wäre.

Ersatzweg, falls der Nachrichten-Knoten nicht geht oder der Gast das falsche Teil trifft: je Laden und Doppeltür ein eigener Griff-Actor (Elternklasse `BP_InteractionSwitcher_Base`). Der ist teurer: eigene Replikation, Aufräumen in `EndPlay`, er verschluckt Hammer und Waffen auf der Tür, offene Flügel bleiben ohne E, und Ash/Content bekommt eine neue Datei.

### Schwenken und Koop

- `AC_AshStallTuer` bleibt die eine Komponente für Läden und Stall. Sie bekommt `Schalten(Nr1, Nr2)` und die Liste `Offen` (je Teil auf oder zu, übertragen, nur für den Hinweis). Bit-Schiebe-Knoten gibt es in Blueprints nicht, darum eine Liste statt einer Zahl, und der zweite Flügel einer Doppeltür kommt als zweite Nummer.
- Der Takt läuft nur auf dem Server und nur beim Schwenken. Heute läuft er dauernd auf jedem Rechner. Bei den Läden ginge das nicht, weil ihr Modell schon samt Lage repliziert (`Tools/setup_hausteile.py`) und zwei Rechner dieselbe Lage schrieben.
- `Stand`, `Zu` und `WegIst` werden übertragen, der Gast dreht die Teile über `OnRep_Stand` selbst. So stimmt auch ein Gast, der später beitritt oder aus 150 m zurückkommt: Die übertragene Lage des Modells allein kam beim neu angelegten Laden nicht an (02.11. gemessen). Die zehn Stall-Teile replizieren darum nicht einzeln. Preis: Der Gast sieht das Schwenken in Schritten.
- Der Zu-Winkel wird beim ersten Schalten gelesen statt in `BeginPlay`, weil die Bauzeile das Modell später setzen kann.
- Eigenes Skript `Tools/add_laden.mjs`. `TuerStart` und `TuerTakt` sind aus `Tools/archiv-altes-ash/add_wolf.mjs` dorthin umgezogen, die Automatik kommt also nicht zurück. Der Abschnitt `gehege` schreibt aber weiter `AC_AshZucht.Anzeige` neu: Liefe er noch einmal, wären die Daten des Stall-Fensters weg.

### Prüfung und Testkarte

- Neu `Tools/archiv-altes-ash/check_laden.py`, Teile `bau`, `karte`, `weg`, mit zwei Spielern und echter Taste im Gast-Fenster: Strahl von beiden Seiten trifft den Griff, E öffnet und schließt, Wand und Nachbarteile bleiben setzbar. Gast geht über 150 m weg und zurück; das ist derselbe Weg wie ein späterer Beitritt, den Beitritt selbst prüft nur der Handtest. Stroh-Fenster offen aufwerten, danach E. Beide Fenster-Stufen schwenken nach außen, je ein Bild.
- `Tools/archiv-altes-ash/check_laden.py`, Teil `stall`, mit zwei Spielern: E schaltet jeden Laden einzeln und jede Doppeltür, auch die oberen Läden vom Boden aus, E auf die offene Tür schließt, E von innen öffnet, E daneben öffnet das Stall-Fenster, ohne E bleibt bei 1 m Abstand alles zu. Gegenprobe: Das Tor wird aus 4 m kein Ziel. Die Stallwand trägt keinen Merker `AshWeit` und nimmt denselben Zweig.
- Umstellen, weil sie die Automatik voraussetzen: `check_stall_holz.py`, `check_stall_rueckgabe.py`, `check_gehege_bau.py` Teil `durch`.
- `L_AshTests_V2`: im Hof Bauen je Stufe eine Fensterwand mit Läden, Schild und Prüfpunkt dazu. Die Ställe `V2_Zucht` (Prüfpunkte `V2_zucht_P`) erben die Änderung.
- Handtests samt Seiten: Tiere Punkt 16 (dort steht „näher als 4 m“). Bauteile Punkt 6: Ein offener Laden sperrt den zweiten an der kleinen Holz-Fensterwand nicht mehr, das bleibt so. Die Vorbereitung dort auf `L_AshTests_V2` ändern, falls Platz 22 das nicht erledigt.

## Was nicht dazugehört

- Fenster und Türen der Fertighäuser auf `L_AshTests_V2`, das sind feste Modelle.
- Öffnung in der Fensterwand frei machen: Die Hüllen bleiben, wie sie sind, durchs offene Fenster fliegt also fast nichts.
- Türen und Weidetore, sie gehen schon mit E.
- Schlösser an Läden.

## Offene Fragen

An S7even ist keine Frage offen. Winkel und Richtung beurteilt S7even im Handtest.

**Im Editor geklärt (02.11.):**

- `UpdateTargetActor` war unverändert wie im Abzug, der Eingriff ging wie geplant.
- Lagen der Stall-Teile in `BP_AshStall_Holz` wie in `BP_AshStall`. Von der Stelle 3 m vor dem Giebel liegt der Treffer am oberen Laden 4,8 m von der Figur, 600 cm reichen.
- `OpenContainerBPI(Message)` lässt sich schreiben, der Eingang heißt `Container`.
- Der Server wählt für den Gast dasselbe Teil: Steht die Figur still, stimmen Kamera und Treffer auf beiden Rechnern überein, gemessen auch am kleinen Rückfenster (38 × 81 cm).
- Stroh-Fenster: schwenkt zur Seite wie eine Tür, die Öffnung ist danach frei. Bleibt so, bis der Handtest etwas anderes sagt.
- Winkel 100 Grad, Richtung nach Wand +y. Der Griff umfasst das ganze Modell (Stroh und Stein), Maße aus den Modellen statt aus der Baukollision.
- Schnittstelle eintragen: Das Klick-Skript `Tools/archiv-altes-ash/add_schnittstelle.mjs` hat alle 5 Klassen geschafft, keine Handarbeit nötig. Klassen ohne eigene Funktionen zeigt der Editor erst als Daten-Blueprint, das Skript öffnet dann den vollen Editor.
- Die übertragene Lage des Modells kommt bei einem neu angelegten Laden nicht an (Gast 150 m weg und zurück, gemessen). Darum `OnRep_Stand`, siehe „Schwenken und Koop“.
- Die Taste im Gast-Fenster kam ohne Benutzer am Rechner nicht an (`Tools/archiv-altes-ash/pie_taste.ps1`, Vordergrund-Sperre von Windows) und Alt im schon aktiven Fenster schluckte die nächste Taste. Behoben, die Prüfung wartet zudem auf den Zustand statt auf feste Zeiten.
