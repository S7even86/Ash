# Crafting Stufe 1 – Abschluss (06.10.2026)

Plan `docs/superpowers/plans/2026-10-05-crafting-stufe1.md`, Spec `docs/archiv/vor-umps/superpowers/specs/2026-10-05-crafting-stufe1-design.md`. Alle 12 Aufgaben gebaut, Abschluss-Durchsicht durch einen frischen Prüfer, dessen wichtige Befunde behoben.

## Was jetzt im Spiel ist

- **Rezepte freischalten:** Am Anfang gibt es nur einfache Rezepte. Weitere kommen über Berufsstufen oder gefundene Baupläne.
- **Drei Berufe mit 5 Stufen:** Holz und Bauhandwerk, Leder und Schneidern, Schmieden. Sie steigen beim Herstellen. Herstellen gibt keine Charakter-Erfahrung mehr.
- **Erfahrung an Stationen:** Bekommt immer, wer den Auftrag gestartet hat, auch wenn er weggeht oder das Fenster schließt. Klappt jetzt auch, wenn zwei Spieler gleichzeitig klicken.
- **Nachlernen:** 2 s und 10 s nach dem Erscheinen der Figur (Spielstart, Laden, Wiederbeleben) lernt jeder alle Rezepte bis zu seiner Stufe nach. Ändern wir später Rezepte, verliert kein Spielstand etwas.
- **Qualität:** „gut“ über die Berufsstufe, „meisterhaft“ nur über Baupläne. Mehr Haltbarkeit und Wirkung, mehr Zutaten.
- **Reparieren:** Knopf im Werkbank-Fenster, repariert alles im Werkbank-Fach. Die Meldung nennt die Kosten.
- **Material:** Stoff ist jetzt Leinen. Stroh ersetzt Palmblätter. Knochenwaffen brauchen Knochen.
- **Wasserbehälter:** Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke. Der Trinkschlauch verliert alle 40 Minuten einen Schluck. Brunnen und Wasserspeicher haben den Knopf „Behälter füllen“.
- **Berufs-Übersicht:** Mit Taste B. Jeder sieht seine eigenen Stufen. Das Aussehen ist noch schlicht.

Alle automatischen Prüfungen sind grün: Crafting 23 von 23, Speicher-Prüfung der Setup-Skripte, dazu die drei Kampf-Prüfungen von P6. Lokal committet, nicht gepusht (Push nach dem Handtest). Offene Punkte und Handtest-Lauf liegen seit 06.10. abends beim Chat „Offen“ (docs/analysis/2026-10-06-uebergabe-offen.md).

## Braucht dich

- **Handtest Crafting:** 29 Punkte auf der Seite „Ash Testlauf Crafting“ (https://claude.ai/artifact/WTedJzwmShXJpgD1Ca9Qui). Neu: Berufe nach Speichern und Laden (cf27), Kosten beim Reparieren (cf28), nur das Werkbank-Fach wird repariert (cf29).
- **Zweiter Editor:** Ein zweiter Unreal-Editor läuft noch (wohl das AshLager). Das Spiel läuft dann nur mit 15 bis 20 Bildern pro Sekunde. Danach prüfe ich das Wasserbecken neu.
- **Rezept-Liste:** Deutsche Anzeigenamen statt Tabellen-Namen? (Frage aus dem Chat „Crafting-Stationen“)
- **Nächste Stufen:** Kupfer/Bronze, Eisen, Stahl: Wann planen wir die nächsten Leiter-Stufen?

## Entschieden

- **Baupläne (06.10.):** Bleiben vorerst nur in der Test-Kiste. Wo sie im normalen Spiel liegen, kommt mit einer eigenen Beute-Runde.
- **Reparieren (06.10., gebaut):** Repariert wird nur, was im Werkbank-Fach liegt. Inventar und Schnellleiste nicht mehr. Material erst aus der Werkbank, sonst aus dem Inventar. Handtest cf29.
- **Push (06.10.):** Erst nach dem Crafting-Handtest. Bis dahin bleiben die Commits lokal.

## Platzhalter

Strohdach sieht aus wie das ESRPG-Holzdach. Stroh hat das Palmblatt-Bild. Trinkschlauch und Tonkrug haben ESRPG-Symbole. Der ungebrannte Krug ist ein Lehmbrocken. Das Trinkschlauch-Modell SM_Pouch_01 hat nur eine Personal-Lizenz (steht auf der Release-Liste).

## Zurückgestellte kleine Punkte (aus der Durchsicht)

- apply_slice.py als Ganzes erneut ausführen macht Task 3/5/10 rückgängig (Erfahrung, Listen, volle Behälter); Kopf sagt noch „Wiederholbar“
- apply_crafting_lists.py entfernt Rezepte/Listen ohne Zeile in ash_recipe_info.csv ohne Namen zu nennen
- keine Prüfung, dass die AC_AshProfessions-Standardwerte zu ash_recipe_info.csv passen; setup_crafting schluckt Fehler
- Qualitäts-Kopien zeigen „someone\'s“/„isn\'t“ (4 Beschreibungen)
- apply_quality/apply_plans/apply_slice/apply_loot ohne Play-Sperre
- setup_crafting kennt nur 2 Listen je Rezept
- Lernen zeigt ESRPG-Meldungen „New blueprint: …“ (englisch, je Liste) statt einer deutschen Sammelmeldung
- docs/archiv/esrpg/esrpg-changes.md ohne Zeilen für Task 3 (Listen), Task 7/8 (Bauplan- und Qualitäts-Gegenstände)
- Schmieden-Erfahrung am echten Ofen nicht automatisch geprüft
- Baupläne über den echten Benutzen-Weg (Animation) nicht geprüft
- station_xp/abbrechen nur mit einem Starter
- Prüfschritte nach Echtzeit statt Spielzeit (Fehlalarme bei langsamem Editor)
- Knopf-Prüfungen rufen die Klick-Funktion direkt, nicht den Knopf
- MulticraftCount muss 1 bleiben (Anleitung sagt es nicht)
- keine Prüfung von Meldungen (Plan schon bekannt, nichts beschädigt)
- Erfahrung von Stationsaufträgen geht verloren, solange der Starter tot ist
- Leck-Uhr beginnt jede Sitzung neu und überspringt Grenzen während des Todes des Hosts
- Reparieren lässt angelegte Ausrüstung aus [erledigt 06.10.: es wird nur noch das Werkbank-Fach repariert]
- Gießkanne verbraucht 6 Glasflaschen (auch leere)
- Anleitung nennt Class Defaults, die die Setup-Skripte überschreiben; weitere Abweichungen §22/§26/§27
- Reparieren repariert alles Beschädigte auf einmal, jede Zutat mindestens 1 (Frage an S7even: Schwelle?) [erledigt 06.10.: es wird nur noch das Werkbank-Fach repariert]
- Gegenstandsnamen in der Kosten-Meldung kommen aus ESRPG (englisch, z. B. „Wood“)

## Alle Entscheidungen, die Claude unterwegs getroffen hat (Wortlaut Ledger)

Je Zeile: was entschieden wurde, warum, und was es kostet, falls es falsch war.

- Setup: Ruling: kein Worktree, Arbeit auf phase0-fundament wie beim Wasser — das UE-Projekt ist im laufenden Editor geöffnet, alle Sitzungen committen hier — Kosten falls falsch: Commits liegen zwischen fremden.
- Setup: Ruling: Commits je Task lokal, nur eigene Dateien per Pfad, kein Push.
- - Task 3 <-> Task 10: Task 3 nimmt Workbench_Cloth laut Tabelle; Task 10 Schritt 1 stellt Rezepte auf Ash_Linen um. Reihenfolge-Risiko: zwischen Task 3 und 10 brauchen Start-Rezepte noch Component_Cloth -> Ruling: Workbench_Cloth bleibt bis Task 10 Start-Rezept (Unlock=Start), erst Task 10 nimmt es heraus.
- Task 2: Ruling: fünfte Freischalt-Art „Fest“ für Rezepte ohne Liste (30 Baukosten Modular_*, 5 ESRPG-Quest-Rezepte) — der Plan nannte nur Start/Beruf/Fund/Raus; diese Zeilen werden von keinem Werkzeug angefasst — Kosten falls falsch: keine, reine Kennzeichnung.
- Task 2: Ruling: Schmelzofen (Character_Furnace) = Beruf Holz 2 (der Bauhandwerker baut ihn), Barren schmelzen und Glas = Start in der Ofen-Liste — sonst käme niemand an Schmieden-Erfahrung (Henne-Ei); Gruppentext sagte „finden oder erarbeiten“ — Kosten falls falsch: Ofen stattdessen als Fund/Start, eine Zeile.
- Task 2: Ruling: großer Rucksack vorerst „Raus“ — S7even: besseres Leder statt Eisen; dickes Leder gibt es erst mit Stufe 2 der Leiter — Kosten falls falsch: bis dahin kein großer Rucksack herstellbar.
- Task 2: Ruling: Gerben (Ash_Recipe_Leather) und Schlafrolle bleiben Start — ohne Leder weder Trinkschlauch (Leder 1) noch Aufstieg im Beruf — Kosten falls falsch: keine Sperre auf Leder.
- Task 2: Ruling: Staffelung Schmieden: 2 = Eisenwerkzeug, Schlüssel/Dietrich/Schloss, Glaskrug, leichtes Kit; 3 = Schwert, Speer, grobes Schwert, Wurfklinge, Falle; 4 = Axt, Hammer, Stangenwaffe, Säbel, Eisenjacke, Eisenhelm. Holz: 2 = Bogen, Palisaden, Möbel, Töpfe, Ofen; 3 = Armbrust, Bolzen, Glasregal, Puppe, Wasserspeicher, Eisen-Zauntor; 4 = Lagertruhe, verstärkte Tür, Metall-Türschloss. Leder: 2 = Leinen-Satz, Tasche; 3 = Woll- und Leder-Satz — Vorschlag aus den Gruppentexten abgeleitet; Kosten falls falsch: Zeilen in build_recipe_info.py.
- Task 3: Ruling: das Einspielen der neuen Listen (Schritt 2) wandert hinter Task 5 — sonst wären zwischen Task 3 und Task 5 alle Beruf-Rezepte (Eisenwerkzeug, Bogen, Leinen …) im Spiel unerreichbar, S7even testet nebenher — Kosten falls falsch: keine, nur Reihenfolge.
- Task 2: Ruling: statt Struktur + DataTable DT_AshRecipeInfo liegen die Rezept-Angaben als gleichlange Listen in den Standardwerten von AC_AshProfessions (RecipeNames, RecipeProfession, RecipeLevel, RecipeXP, RecipeLists, RecipeUnlock), gesetzt von setup_crafting.py aus der CSV — eine eigene Struktur lässt sich per Python nicht mit Feldern anlegen, die CSV bleibt die Quelle — Kosten falls falsch: später auf eine Tabelle umstellen (ein Werkzeug + eine Lese-Funktion).
- Task 5: Ruling: Berufs-Erfahrung als ESRPG-Spielerwert (PlayerAttributes am Controller, Kennzeichen Ash.Profession.Holz/Leder/Schmieden in DT_AshGameplayTags) statt eigener replizierter Felder im Bauteil — übersteht den Tod, wird übertragen und gespeichert, ohne eigenen Speicherteil; Stufe = aus Erfahrung und LevelThresholds berechnet — Kosten falls falsch: neue Kennzeichen brauchen einen Editor-Neustart; Werte erscheinen evtl. in ESRPG-Attributlisten.
- Task 5: Ruling: Herstellen an der Figur hängt sich über das überschriebene Ereignis CraftingCompleted in BP_AshPlayerCharacter ein (Ereignis -> AshCraftingCompleted: Original-Inhalt CompleteCrafting_BPI + AC_AshProfessions.OnCraftDone), nicht über den Dispatcher OnPlayerCompleteCrafting — kein Binden von Dispatchern nötig, gleiches Muster wie ItemUsed_Server — Kosten falls falsch: ESRPG-Änderungen am Original nachziehen. Stations-Aufträge kommen in Task 6.
- Task 6: Ruling: kleiner ESRPG-Eingriff in BP_PlayerManagerComponent.StartCrafting_Server/CancelCrafting_Server (Einhängen vor/nach dem Original) statt reinem Abfragen über ActivePlayers — nur dort ist der Starter eindeutig bekannt; Sicherung VendorBackup/2026-10-06-crafting — Kosten falls falsch: ESRPG-Update überschreibt die zwei Funktionen -> add_crafting.mjs neu ausführen.
- Task 6: Ruling: Merkliste AC_AshCraftTracker wird zur Laufzeit an die Station gehängt (nur Server), prüft alle 0,1 s die vorderste Zeile (Restmenge sinkt / Zeile weg = 1 Stück fertig) — keine Eingriffe in BP_CraftingComponent — Kosten falls falsch: (a) nicht gespeichert: offene Aufträge über Speichern/Laden geben niemandem Erfahrung; (b) Spieler, der das Spiel verlassen hat, bekommt nichts (Plan sah eine Warteliste vor – entfällt); (c) Autocrafting (Ofen, Lagerfeuer) gibt niemandem Erfahrung.
- Task 6: Ruling: Autocrafting-Zeilen gehören dem Spieler, der das Stationsfenster zuletzt offen hatte (AC_AshProfessions.WatchStation alle 0,5 s, Tracker.RememberOpener) — kein weiterer ESRPG-Eingriff — Kosten falls falsch: wer Erz in einen fremden Ofen legt und ihn dann ein Mitspieler öffnet, verliert die Erfahrung an diesen.
- Task 3: Ruling: Workbench_Cloth bleibt Start (wie im Pre-flight festgelegt) – keine Abweichung nötig, steht als g03 Start in der CSV.
- Task 5: Ruling: „alte Spielstände nachlernen“ (Plan Task 5 Schritt 3) entfällt vorerst — Berufs-Erfahrung gibt es erst seit heute, es gibt keine Spielstände mit Erfahrung ohne gelernte Rezepte (Aufstieg lernt selbst, Tod behält beides) — Kosten falls falsch: Rezepte über SetProfessionXP von Hand nachlernen. [überholt: am 06.10. nachts doch eingebaut (Nachlernen beim Erscheinen der Figur)]
- Task 7: Ruling: ein Fähigkeits-Blueprint für alle Baupläne (BP_AshAbility_Plan, Kind von BP_Ability_AddBlueprint, beendet sich nur), Lernen über den Gegenstandsnamen Ash_Plan_<Rezept> in AC_AshProfessions.OnPlanUsed, eingehängt in die vorhandene Überschreibung ItemUsed_Server (add_water.mjs Abschnitt 4: bekannt -> nicht verbrauchen) — keine Kindklasse je Bauplan, keine ESRPG-Tabellen-Einstellungen — Kosten falls falsch: Bauplan-Namen müssen genau dem Rezeptnamen folgen (Werkzeug apply_plans.py erzeugt sie).
- Task 8: Ruling: „gut“ = Berufsstufe des einfachen Rezepts +1 (mindestens 2), Erfahrung ×1,5; „meisterhaft“ = nur Bauplan, Erfahrung ×2; Namen „… (gut)“ / „… (meisterhaft)“ statt gebeugter Formen — die ESRPG-Namen sind englisch, Beugung unmöglich — Kosten falls falsch: Namen später mit der Übersetzung anpassen. Farbiger Rand am Bild (Spec §4.4) entfällt vorerst (braucht Eingriff ins ESRPG-Inventarfenster).
- Task 8: Ruling: Wirkung ×1,2 / ×1,4 nur für Schaden, Holz-/Erzschaden, Rüstung, Isolation, Hitzeschutz; Reichweite, Krit, MaxWeight/MaxEnergy/MaxHealth bleiben — Kosten falls falsch: Liste EFFECT in apply_quality.py.
- Task 9: S7even 06.10.: Reparatur per Taste G bei offener Werkbank (kein eigenes Fenster). Ruling: Material je Behälter alles oder nichts (erst Werkbank, dann Inventar) wie ESRPG beim Herstellen — Plan-Prüfung „halb Werkbank, halb Inventar“ entfällt — Kosten falls falsch: Material muss vollständig an einer Stelle liegen.
- Task 9: Ruling: Reparatur nur an Stationen mit Liste „Workbench“ (Prüfung über GetCraftingListHandle), alle reparierbaren beschädigten Gegenstände im Werkbank-Behälter auf einmal, Meldung je Gegenstand; Server-Befehl ServerRepair (Run on Server über ash_rpc.mjs). Der Ereignis-Graph von AC_AshProfessions wird nur beim ersten Lauf geschrieben (sonst ginge das Server-Kennzeichen verloren).
- Task 9 Nachtrag (06.10., Handtest S7even „reparieren geht nicht“, Keule an der Werkbank): Ursache vermutlich Bauweise – nur der Werkbank-Behälter wurde repariert, die Keule war bei ihm. Ruling: G an offener Werkbank repariert jetzt Werkbank-Behälter, Inventar und Schnellleiste (Material erst Werkbank, dann Inventar); Meldung „Nichts Beschädigtes gefunden“ bzw. Hinweis „Öffne zum Reparieren eine Werkbank (E), dann G“. Protokoll-Zeilen ASH-REPAIR (Taste G gedrückt / Server angefragt / Gegenstand) zeigen, ob die Taste ankommt. Ob G bei offenem Fenster ankommt: noch unbelegt (im Log seiner Sitzung gab es keinen Hinweis, damals ohne Protokoll-Zeilen).
- Task 9 Nachtrag 2 (06.10., Handtest S7even: G bei offenem Fenster tut nichts): Ursache ESRPG OpenHUD_Client schaltet die Eingabe der Figur ab. S7even: „Mit offenem Fenster über die Oberfläche“, Ordner Ash/UI. Ruling: eigenes Fach /Game/Ash/UI/WBP_AshWorkbenchContainer (Kopie UI_LootContainer + Knopf „Reparieren“, Titel WERKBANK), bei BP_Building_Workbench als ContainerWidgetClass eingetragen (einziger ESRPG-Eingriff, Sicherung VendorBackup/2026-10-06-crafting) — Kosten falls falsch: ESRPG-Update überschreibt die Werkbank -> setup_crafting.py erneut ausführen.
- Task 9 Nachtrag 2: Ruling: Taste G bleibt an der Figur (wirkt nur ohne offenes Fenster und meldet dann den Hinweis auf den Knopf) — Kosten falls falsch: eine Zeile in Abschnitt 5 entfernen.
- Task 10: Ruling: Schlucke über das ESRPG-Kennzeichen Consumable.Rechargeable (ConsumeItem zieht einen Schluck ab und behält den leeren Behälter, laut Gegenprüfung gelesen) statt eigener OnContainerUsed — weniger eigener Code — Kosten falls falsch: eigener Abzug in ItemUsed_Server (Prüfteil behaelter zeigt es).
- Task 10: Ruling: Leck-Uhr zählt nur die Figur des ersten Spielers auf dem Server (GetPlayerController 0); Suche über alle Actors mit BP_ContainerComponent nur alle 40 min; Schläuche am Boden lecken nicht; stirbt der Host genau an einer 40-min-Grenze, kann ein Schluck ausfallen — Kosten falls falsch: Uhr in ein dauerhaftes Bauteil (GameState) verlegen.
- Task 10: Ruling: Speichern/Laden der Schlucke = Handtest (ESRPG SaveData/LoadData tragen Charges laut Gegenprüfung); Knopf am Wasserspeicher = Handtest (auf L_AshTests steht nur ein Brunnen) — Kosten falls falsch: späterer Prüfteil.
- Task 10: Ruling: Werkbank-Behälter-Schleifen laufen wie bisher über 80 Plätze (range 80) — Kosten falls falsch: Truhen mit mehr Plätzen lecken/füllen nicht ganz.
- Task 10: Ruling: Rezept-Kette (build_recipe_info, check_recipe_info, check_inhalte, crafting_gruppen) liest jetzt eingefrorene Kopien Tools/ash_tables/frozen/*_vor_Task3.json (aus Git vor 7f975f4be) – eine andere Sitzung hat um 15:34 export_tables.py laufen lassen, check_recipe_info fiel auf 103 Fehler — Kosten falls falsch: keine, die Exporte dürfen jetzt frei aufgefrischt werden.
- Task 10: Ruling: check_inhalte erwartet alle geplanten Tausche je Zeile (planned()), nicht nur einen – Übungspuppe/Schweinestall/Knochenhammer haben zwei — Kosten falls falsch: keine.
- Task 10: Ruling: Anleitung Abschnitt 25 nur als eigener Teil committet (Index-Blob HEAD+Abschnitt), die Abschnitte 17–24 einer anderen Sitzung bleiben ungestaged im Arbeitsstand.
- Task 10 Block D/E: Knoten-Namen gelesen (kein ChangeItemCharges -> Container SetItem + ItemsLibrary SetItemCharges; GetComponentsByClass). Ruling: Schluck-Abzug selbst (AC_AshWater.Sip aus ItemUsed_Server) statt ESRPG ConsumeItem – dessen Ladungs-Zweig ist im gelesenen Graphen nicht eindeutig; Kennzeichen Rechargeable bleibt — Kosten falls falsch: keine (Prüfteil behaelter grün).
- Task 11 (06.10. abends): Prüfteil anzeige RED (AshProfessionsToggle fehlt) -> gebaut: WBP_AshProfessions in /Game/Ash/UI (Ruling: Ash/UI statt Systems/Crafting – S7even hat für Fenster Ash/UI gewählt), add_crafting.mjs Abschnitt 7 (GetProgress, Refresh alle 0,5 s, DebugRow, Taste B -> AshProfessionsToggle, Fenster wird beim zweiten B ausgeblendet und wieder gezeigt). Ruling: Prüfung zählt nur angezeigte Fenster (ausgeblendetes Fenster bleibt als Objekt) — Kosten falls falsch: keine. GREEN: Host (0.25 „Stufe 2 · 150 / 300“, 0 „Stufe 1“, 0 „Stufe 3“), Mitspieler sieht eigene Werte (Leder 0.5), zweites B schließt nur beim Host. Ruling: Taste B (P6: frei); wirkt nur ohne offenes ESRPG-Fenster (Pawn-Tasten sind dort abgeschaltet) — Kosten falls falsch: Taste tauschen. Ruling: Fenster schlicht im ESRPG-Stil, Interface-Stil später — Kosten: Umbau, falls die Interface-Runde ein gemeinsames Fenster „Fertigkeiten & Berufe“ beschließt.
- Wasser-Untersuchung (06.10. abends, Editor-Fenster von P6): Becken ausgemessen (nur gelesen): Spiegel −50, Schwimm-Volumen endet −62 (SWIM_SINK 12, wie gebaut), Marker −50, AC_AshWater-Werte unverändert -> Becken nicht verändert. Diagnose Bild für Bild: Unterwasser-Schalter beim Host 70/72 Bilder an, beim Mitspieler 99/108 (Client-Vorhersage treibt die Figur zwischen Server-Korrekturen nach oben, Kamera pendelt −48..−80). Erneuter Lauf: unterwasser nur noch Mitspieler-Teil rot (Einzel-Stichprobe trifft ein Aus-Bild), becken rot mit Luftverbrauch 1,86 statt 2,22/s gemessen und Wippen −32..+37 cm -> Muster niedriger Bildrate (Spielzeit < Echtzeit). Gleichzeitig zwei UnrealEditor-Prozesse (Ash + AshLager mit ungespeicherten Assets von S7even, darf nicht geschlossen werden). check_combat beim zweiten Lauf PASSED (erster Lauf Mitspieler-Rolle rot, bekannt bildratenabhängig). Ruling: becken/unterwasser vorerst als bildratenabhängig eingestuft, nicht als Task-10-Fehler (Task 10 berührt weder Schwimmen noch Luft noch ClientLook) — Kosten falls falsch: ein echter Fehler bleibt bis zum Lauf ohne Lager-Editor unentdeckt; Bestätigung: Lager schließen (S7even), dann becken + unterwasser erneut.
- Final: Ruling: Speichern/Laden von Berufen und gelernten Rezepten bleibt Handtest (cf27 auf der Seite) — ESRPG-Speichern aus Python nicht auslösbar; das Nachlernen beim Erscheinen heilt fehlende Rezepte, solange die Erfahrung gespeichert wird — Kosten falls falsch: Erfahrung selbst ginge beim Laden verloren, cf27 zeigt es.
- Final: Ruling: Baupläne nur in der Test-Kiste (Fund-Rezepte, alle meisterhaften Sachen im normalen Spiel unerreichbar) — Verteilung auf echte Beute ist eine Spielentscheidung, Frage an S7even — Kosten falls falsch: Fund-Inhalte fehlen im Slice.
