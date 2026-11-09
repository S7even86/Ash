# QA-Prüfung 07.11. (Prüf-Leitung, Nacht)

Gegenstand: das gebaute Spiel in H:\ASH (U3a Gegenstände, M0 Koop, U4a Spiel-Fenster und Paket-Systeme). Altes Ash (Schwert, Bogen, Wolf, Stall, Wasser) gilt nur als Soll bis U6. Ablauf in fünf Runden: Übersicht und Briefing ([Briefing](2026-11-07-qa-briefing.md)), drei getrennte Prüfer (A Fehler und Ausnutzen, B Gleichgewicht und Wirtschaft, C Bedienung und Spielspaß, nur lesen), Beratung (jeder liest die anderen zwei Berichte), Behebung im Editor, Zusammenführung. Grundlage der Tabellen: Auszug H:/ASH/Saved/m0/ist (05.11.), nach den Behebungen neu in H:/ASH/Saved/qa/ist. Der Editor war bis 02:20 vom U4a-Chat belegt, Tasten-Befunde haben wir abgesprochen.

**Handtest:** [Seite](https://claude.ai/artifact/T754u6UYmdt8epmpcLthxJ), [Liste](../tests/2026-11-07-qa-handtest.md), Testkarte `L_AshTests` Platz 12 „QA“.

## Gebaut (H:\ASH, gepusht)
- **98a0817** Preise aus einer Regel, Paket-Restzeilen und tote Rezepte raus (Tabellen, `Tools/ash_tables/qa_tabellen.py`, Preisregel `qa_preise.py`, Prüfung `qa_check.py` 25/25 grün).
- **65eaefe** Reparatur höchstens halb so teuer (`u4a_reparatur.py --neu`).
- **880b9f4** Taste I öffnet das Paket-Fenster „GIVE ITEM“ nicht mehr (`BP_PlayerController`, Input Graph).
- **6cebf71** Verkauf hebt den Preis nicht mehr auf mindestens 1 (`BPC_PlayerInventoryComponent` › Sell Item).
- **ed3e50e** Testkarte `L_AshTests` Platz 12 „QA“ (`qa_testkarte.py`).
- G:\Game: `sinn_pruefung.py` (Schnitt der Spawner-Namen, Zeilen mit Chance oder Menge 0 zählen nicht als Quelle), die QA-Skripte, diese Unterlagen.

**Im Play geprüft** (kleine Stücke, Spielstand vorher beiseite und danach Byte-gleich zurück): Taste I öffnet nichts, der direkte Aufruf öffnet das Fenster (Gegenprobe). Händler: 3 Planken kaufen −4, 1 Planke verkaufen +0, Stoffbeutel +48. Tabellen-Endstand mit `qa_check.py` gelesen; Reparaturkosten stichprobenartig gelesen (Bogen 1 Holz, Steinbeil 2 Holz, Kupferhacke 1 Barren).

## Entscheidungen (Streit mit Quelle entschieden)
- **A4 Wasser als Zutat im Kochtopf:** abgelehnt. S7even hat entschieden, dass Wasser keine Topf-Zutat ist (STAND Zeile 59). Der Krug ohne Quelle (Sand fehlt) bleibt als Vorschlag für U6a (B13).
- **A12 Zerreißen der Beutel:** Schwere Mittel statt Optimierung (C, Beratung): unumkehrbar, ohne Rückfrage.
- **C22 Reparatur über den Platz-Index:** als Ausnutzen widerlegt. `RepairItem` auf dem Server prüft, ob am Platz dieselbe ID liegt und das Teil beschädigt ist. Liegt dort etwas anderes, verfällt der Auftrag still. Bleibt Optimierung (Meldung fehlt).
- **C-V4 Abriss verliert Lagerinhalt:** widerlegt (A, Beratung). Der Inhalt fällt als Beutel `BP_StorageStash` heraus. Offen bleibt A20: ob dieser Beutel gespeichert wird.
- **C-V3 Doppelklick isst Essen:** widerlegt (C selbst): Es gibt keinen Doppelklick-Handler.
- **A-V2 Ziffern und F im offenen Fenster:** vom U4a-Chat mit echten Tasten geprüft, nicht nachvollziehbar.
- **Preisregel (Beratung B):** Wert = billigstes Rezept × 1,2, Rohstoffe fest (gesammelt 1, Holz/Stein/Lehm/Sand/Feuerstein 2, Eiche/Esche 3, Erz 5, Tierbeute 6). Verkauf = abrunden(0,5 × Wert), ohne Mindestwert. Händler = aufrunden(1,5 × Wert × Menge). Fundstücke ohne Rezept behalten ihren Preis.
- **Codeschloss (B11):** nicht entfernt, weil Truhen damit gesperrt werden (Koop-Schutz). Frage an S7even.

## Gelernt
- Die Sinn-Prüfung kann Wirtschaft nicht sehen. Preise brauchen eine eigene Regel und Prüfung (`qa_preise.py`, Selbstprüfung beim Start ohne Unreal).
- `Sell Item` hatte eine versteckte Untergrenze 1. Die fand sich erst im Play, nicht in den Tabellen. Rechnen allein hätte einen neuen Kreislauf hinterlassen (Holz zu Stöcken).
- Ein Paket-Fenster hängt im Input Graph und nicht in einer Variable; der DSL-Abzug zeigt die Kette nicht (leere Rümpfe), erst `get_node_infos`. Im Viewport sieht man es nicht, weil es in W_HUD steckt.
- Play-Prüfungen schreiben den Spielerstand `SAVE_C59…`. Vor jedem Lauf beiseitelegen, danach zurück.

## Fehler
- Meine ersten drei Händler-Läufe schrieben in den Spielerstand `SAVE_C59…` (Geld, Beutel, Planken). Zurückgespielt aus der Sicherung des U4a-Chats von 00:57 (Byte-gleich), mein Stand liegt als `.qa_test_beiseite` daneben. `DefaultServerSave.sav` blieb unverändert.
- Der erste Lauf von `qa_tabellen.py` speicherte die Rezepttabellen, DT_ItemData aber nicht (vier Paket-Jacken wichen ab). Im zweiten Lauf gespeichert und gegengelesen; die Ursache der Abweichung ist ungeklärt (ein Rundlauf ohne Änderung war gleich).

## Offen
Siehe Matrix (Stand „Vorschlag“ oder „Frage“) und Prioritäten unten. Nicht geprüft: Schaden, Haltbarkeitsverlust und Sammelmengen (Blueprints), Koop mit echtem Steam, Gast-Spielstand (A-V1), Abriss-Beutel nach dem Laden (A20).

## Matrix

Spalte „Prüfer“: Zahl der zustimmenden Prüfer (Bericht oder Beratung); L = Prüf-Leitung.

### Kritisch (Logikfehler, Ausnutzbares)
| Nr | System | Befund | Quelle | Prüfer | Stand | Prüfweg L_AshTests |
|---|---|---|---|---|---|---|
| A1, A2, A9, B1, B18, B22, A19 | Händler | Geld ohne Ende: Planke 3 für 3 kaufen, je 8 verkaufen; Stoffbeutel 5000; Verarbeiten vervielfacht Wert | DT_ShopList, DT_ItemData Sell Price, u3_umrechnen.py:110 | 3 | behoben 98a0817 | Platz 12 Händler, Handtest 1–4 |
| A21 | Händler | Verkauf hebt jeden Preis auf mindestens 1 → Holz zu Stöcken bringt Gewinn | BPC_PlayerInventoryComponent › Sell Item (Clamp) | L | behoben 6cebf71 | Handtest 2, 4 |
| A18 | Cheat | Taste I öffnet W_InputInfo mit „GIVE ITEM“ (jeder Gegenstand) | BP_PlayerController Input Graph | 2 | behoben 880b9f4 | Handtest 5 |

### Mittel (Gleichgewicht, Bedienfehler)
| Nr | System | Befund | Quelle | Prüfer | Stand | Prüfweg |
|---|---|---|---|---|---|---|
| A11, B6, C3 | Reparatur | „Hälfte, aufgerundet, mind. 1“ = oft voller Preis | u4a_reparatur.py | 3 | behoben 65eaefe; Kostenanzeige (C3) Vorschlag U4a | Handtest 6 |
| A3 | Stapel | Teil-Entfernen setzt Haltbarkeit des Reststapels auf 1,0; Wurfklinge Stapel 12 | RemoveItem, DT_ItemData | 3 | Wurfklinge Stapel 1 (98a0817); RemoveItem selbst Vorschlag U6b | Daten (Wurfklinge ohne Quelle) |
| A5 | Bauen | Steinwand lieferte nichts, Steintürrahmen den Holzrahmen | DT_Crafting_Building | 2 | behoben 98a0817 | Handtest 11 |
| A6, B3 | Werkzeuge | Paket-Axt Haltbarkeit 5, billiger als Steinbeil, beim Händler und in Kisten | DT_Crafting_Player, Spawner, ShopList | 2 | Haltbarkeit 1 behoben; Ersatz durch Steinbeil Frage | Daten |
| A10, B5, B17 | Rezepte | Paket-Verband (3 Fasern) und Paket-Pfeil unterbieten Ash-Rezepte | DT_Crafting_Player/Workbench | 3 | Verband, Pfeil behoben; übrige Paket-Doppel (B17) mit U3b | Handtest 7, 8 |
| B10 | Kleidung | Lederwams an der Werkbank billiger als an der Schneiderbank | DT_Crafting_Workbench | 1 | behoben | Handtest 8 |
| B11 | Stil, Sinn | Garage, Selbstschussgerät, Codeschloss herstellbar | DT_Crafting_* | 1 | Garage, Selbstschuss behoben; Codeschloss Frage | Handtest 8 |
| B14, B15, B16 | Rezepte ohne Wirkung | Blasebalg, Löschtrog, Schleifstein, Ausdauertränke, verbranntes Fleisch | DT_Crafting_Player/Workbench/AlchemyTable/CookingPot | 1 | behoben | Handtest 7, 9 |
| A12, C12 | Inventar | Zerreißen der Beutel ohne Ertrag | DT_ItemData Actions | 2 | behoben | Handtest 10 |
| C13, B19 | Werte | Beutel 10 % Schutz; Rucksack 10 kg für +10 kg | DT_ItemData | 2 | Schutz behoben; Gewicht Vorschlag | Handtest 10 |
| A16, B12 | Werkzeug | Sinn-Prüfung schnitt Spawner-Namen falsch, zählte Chance 0 als Quelle; prüft Stationen nicht | sinn_pruefung.py:35 | 2 | Schnitt und Chance 0 behoben; Stationen (B12a/b) Vorschlag | Lauf ohne Editor |
| A13 | Spawner | Brot Menge 0–0, Apfel Chance 0, Glasflasche bis 2 bei Stapel 1 | DT_ItemSpawner_* | 1 | behoben | Daten |
| B20 | Rezept | Hühnertrog verbrauchte eine Schaufel | DT_Crafting_Workbench | 1 | behoben | Daten |
| C1 | Inventar | Knöpfe Drop, Destroy, Repair nehmen das zuletzt überfahrene Fach; auf dem Weg zum Knopf ein anderes | W_Inventory AshHover/AshSelInfo | 2 (C, A-V2), U4a-Chat bestätigt | Frage (Auswahl per Klick?) | – |
| C4 | Stationen | Reparieren an jeder Station (Mörser, Alchemie …) | H:\ASH f7a8690 | 1 | Frage | – |
| C5, C6 | Tasten | F vierfach (Licht, Sortieren, Sortieren Truhe, Anheften); G in der Kiste „alles einlagern“ | Vorgaben, u4a_selbstpruefung.py | 1 | Frage | – |
| C2, A15 | Warteschlange | Zutaten erst am Ende abgezogen, „All“ rechnet mit vollem Vorrat; Server prüft Station und Abstand nicht | W_CraftingQueue, BPC_PlayerInventoryComponent | 2 | Vorschlag U4a | – |
| A7 | Gegner | Auf L_AshWorld Gegner mit Gewehr, Beute Munition und Cash | L_AshWorld, BP_AI_HumanRanged | 1 | Frage (vor dem Tester-Build) | L_AshWorld |
| A8, A20 | Speichern | Im Editor gesetzte Behälter auf L_AshWorld speichern nichts; Abriss-Beutel vermutlich nicht im Spielstand | L_AshWorld, BPC_Chest | 2 | Vorschlag U3b, Prüfpunkt offen | – |
| A-V1 | Koop | Gast-Inventar wird vermutlich nicht gespeichert (SetLockSaving nur beim Wirt) | BPC_PlayerInventoryComponent SERVERLoadData | 1 (Vermutung) | offen, Prüfung mit zwei Spielern | – |
| A4, B13 | Wasser | Krug ohne Quelle (Sand fehlt in u6a_welt.csv) → Brunnen und Wasserspeicher nutzlos | DT_Crafting_Well, u6a_welt.csv | 2 | Vorschlag U6a | – |
| B2, B7, B8, C14 | Waffenleiter | Alle Stufen teilen eine Halteklasse; Kosten laufen gegen die Stufe; Armbrust = Bogen; Werkzeuge als Messer/Fernwaffe | DT_ItemData Holdable Class | 3 | Vorschlag U6b Schritt 11 (bekannt) | – |
| B4 | Planke | Hand 1 Holz → 3 Planken, Werkbank 2 Holz → 1 | DT_Crafting_Player/Workbench | 2 | Frage | – |
| B9 | Alchemie | Mörser-Kräutertrunk schlägt die ganze Alchemie | DT_Crafting_Mortar, u3_essen.py | 1 | Vorschlag | – |
| C7, C8, C9, C10, C11 | Fenster, HUD | Feuer-Ansicht nur Paket-Inhalt; HUD-Teile im Paket-Stil; Reiter Social/Skills/Journal öffnen Paket-Seiten; keine Schaden- und Essenswerte; Fenster-Handlungen ohne Ton | Vorgaben HUD §1/§3, herstellen.md, inventar.md | 1–2 | Vorschlag U4a-Rest / U4b | – |

### Optimierung
| Nr | System | Befund | Stand |
|---|---|---|---|
| A14, C16 | Geld | zwei Währungen (Cash, Ash_Coins), Anzeige zählt beide | Vorschlag U4b Händler |
| neu (L) | Händler | Gegenstände mit Wert 0 lassen sich für 0 verkaufen (sind dann weg) | Vorschlag U4b: Verkaufsliste ohne Wert-0-Teile |
| C22 | Reparatur | Auftrag verfällt still, wenn das Teil verschoben wurde | Vorschlag U4a |
| A17, C21 | Namen | gleiche Namen für Paket- und Ash-Zeile; Large Fence dreimal | Vorschlag U3b |
| B21 | Reparatur | 7 Fundwaffen ohne Reparaturzeile | Vorschlag nach M2 |
| B23 | Herstellen | Werte-Anzeige zeigt Rezept-Haltbarkeit der Paket-Zeilen | mit B17 |
| C15, C17, C18, C19, C20, C23 | Bedienung | Werkzeuge landen im Rucksack; Paket-Tasten X/L/N/O/T/K; Handtest 16 an Editor-Truhe; Kistentitel „Storage“; Kopf „ingredients green“; kein Doppelklick | Vorschlag U4a-Rest / U4b |

## Prioritäten für Unbehobenes (nach Roadmap-Kapiteln)
1. **U4a-Rest (läuft):** C1 Auswahl per Klick (Frage), C5/C6 Tastenbelegung (Frage), C4 Reparieren nur an Werkbank/Amboss/Schneiderbank (Frage), C2 Zutaten beim Einreihen vormerken, C3 Reparaturkosten anzeigen, C22 Meldung beim verfallenen Auftrag, C18 Handtest 16 auf gebaute Truhe, C19, C20, C23, C8 HUD-Teile in Bericht und STAND nachtragen.
2. **U4b Menüs:** C9 Reiter Social raus, C17 Paket-Tasten aus IMC_Default, A14/C16 eine Währung, Verkaufsliste ohne Wert-0-Teile, C7 Feuer-Ansicht, C10 Werte, C11 Ton.
3. **U3b Bauen:** B17 Paket-Doppelzeilen mit dem Setzbar-Machen streichen, B3 Paket-Axt, Codeschloss (B11), A8/A20 Behälter und Abriss-Beutel, A17/C21 Namen.
4. **Vor dem Tester-Build:** A7 Gewehr-Gegner auf L_AshWorld, A-V1 Gast-Spielstand mit zwei Spielern prüfen, A15 Server-Prüfung von Station und Abstand.
5. **U6a:** B13 Sand und Blumen in `u6a_welt.csv` (Krug, Brunnen, Wasserspeicher), B9 Alchemie gegen Mörser.
6. **U6b:** B2/B7/B8/C14 Waffen- und Werkzeugleiter, A3 RemoveItem behält Haltbarkeit, B21.
7. **Werkzeuge:** B12a/b Sinn-Prüfung rechnet Stationen als Pflicht-Zutat und „Setzen“ nur mit Bau-Halteklasse.

## Fragen an S7even (je Runde eine)
1. C1: Sollen die Knöpfe Drop, Destroy und Repair auf ein angeklicktes Fach wirken (goldener Rand) statt auf das zuletzt überfahrene?
2. C5: Soll F nur das Licht nehmen und Sortieren/Anheften eine andere Taste bekommen?
3. C6: Soll „Alles einlagern“ an der Kiste auf Shift+G wandern?
4. C4: Reparieren nur an Werkbank, Amboss und Schneiderbank statt an jeder Station?
5. B4: Planken von Hand 1 Holz → 3 oder wie an der Werkbank 2 Holz → 1?
6. B3/A6: Paket-Axt bei Händler und in Kisten jetzt durch das Steinbeil ersetzen?
7. B11: Codeschloss (Truhen sperren) behalten, bis es ein Ash-Schloss gibt?
8. A7: Gewehr-Gegner auf L_AshWorld vor dem Tester-Build gegen Nahkampf-Banditen tauschen?

---

# Anhang

Briefing der Prüfer: [2026-11-07-qa-briefing.md](2026-11-07-qa-briefing.md). Einzelberichte gekürzt auf Befund, Quelle, Schwere und Vorschlag; Belege und Hilfsskripte lagen in den Prüfer-Ordnern unter Temp.

## Prüfer A: Fehler und Ausnutzen (Tabellen 05.11. 17:17, DSL-Abzüge H:/ASH/Saved/u4a_dsl 06.11. 01:04)

Nicht gefunden: Herstellen+Zerlegen mit Gewinn (Zerlegen gibt nie mehr zurück; Ausnahme Carpet 12→12), Zutaten ohne Zeile (außer A5), Mengen ≤0.

| Nr | System | Befund | Quelle | Schwere | Vorschlag |
|---|---|---|---|---|---|
| A1 | Händler | Geld ohne Ende: 3 Planken für 3 kaufen, je 8 verkaufen; Holz/Stein 3 für 8, Verkauf 3×4 | DT_ShopList:8–10; DT_ItemData:499; SERVERSellItem holt Preis aus GetItemDatafromID | Kritisch | Verkauf ≤ halber Kaufpreis je Stück; Prüfung in sinn_pruefung.py |
| A2 | Händler | Ash_Bag_Cloth Verkaufspreis 5000 (Zutaten ~158, Fiber beim Händler) | DT_ItemData:508; Player:84, Workbench:166 | Kritisch | Preis ~50; Prüfung Verkauf ≤ Zutatenwert×1,5 |
| A3 | Stapel/Haltbarkeit | Teil-Entfernen setzt Rest-Stapel auf Haltbarkeit 1.0 (repariert); ThrowingBlade Stapel 12, Spear 8, Molotov 3 | BPC_PlayerInventoryComponent RemoveItem (SetArrayElem … 1.0); DT_ItemData:589 | Mittel | Waffen/Werkzeuge mit Haltbarkeit MaxStack 1 |
| A4 | Kochtopf/Wasser | Trinkwasser aus 1 Holz (2 Ash_Water_Boiled), Wasser keine Zutat; Ash_Jar ohne Quelle → Brunnen/Wasserspeicher nutzlos | CookingPot:2; Well; WaterStorage | Mittel | Wasser als Zutat; Quelle für Jar/Sand |
| A5 | Bauen | StoneWall liefert „Stone Wall“ (keine Zeile); StoneDoorFrame liefert Holz-DoorFrame (umgeht Planken/Nägel); Stein-Teile mit Holznamen | Building:26,32; ItemData:133,138 | Mittel | Crafted Item ID berichtigen |
| A6 | Werkzeuge | Paket-Axt Haltbarkeit 5.0 (5-fach), Händler, Kisten 50–60 %; weitere Paket-Rezepte Haltbarkeit >1 (Plank 3, Stick 2, Arrow 5, Bandage 3, Campfire/Workbench 10) | Player:2–6; ShopList:11; Spawner | Mittel | Durability der Paket-Zeilen auf 1.0 oder Axt raus |
| A7 | Gegner/Beute | Auf L_AshWorld Gegner mit AK47/M4, Beute Gewehrmunition und Cash | L_AshWorld (BP_AI_HumanRanged, BP_EnemyCamp, BP_AISpawner) | Mittel | Banditen ohne Gewehr, Items to Drop auf Ash |
| A8 | Speichern | Auf L_AshWorld im Editor gesetzte Behälter (LootSpawner Box/ToolBox, Rafinery Campfire/Furnace) verlieren Eingelagertes beim Neuladen | L_AshWorld; BPC_Chest | Mittel | Ablegen sperren oder Bauweg |
| A9 | Wirtschaft | Herstellen vervielfacht Verkaufswert (1 Holz→3 Planken 4→24, Fahne 10 Holz→92 …) | wert.py; Workbench:101 | Mittel | Preise nach Formel |
| A10 | Rezepte | Doppelte Rezepte: Ash_Arrow_Wood aus Schrott+3 Stöcke →5 und aus 1 Stock →5; Bandage dreifach; Ausblenden doppelter Rezepte (ebeb021) zeigt nur eins | Player:5,6,11,12; Workbench:7,38; Mortar:3 | Mittel | Paket-Zeilen Arrow/Bandage löschen |
| A11 | Reparieren | „Hälfte aufgerundet, mind. 1“: 26 von 38 Zeilen mit mind. einer Zutat so teuer wie neu; Bogen = Rezept; „first wins“ | u4a_reparatur.py | Optimierung | Griffe/Einzelteile raus, abrunden |
| A12 | Zerlegen | Backpack/Bag_Cloth „Tear“ ohne Rückgabe | ItemData:507,508 | Optimierung | Tear raus oder Decraft eintragen |
| A13 | Spawner | LootBox Bread 0–0, Common Apple Chance 0, Airdrop „Grenade“ → Ash_Carrot, Food bis 2 GlassBottle bei Stapel 1 | Spawner-Tabellen | Optimierung | Zeilen berichtigen |
| A14 | Geld | Zwei Währungen (Cash Stapel 100, Ash_Coins ohne Quelle/Nutzen); großer Verkauf passt nicht ins Inventar | ItemData:83,533 | Optimierung | eine Währung |
| A15 | Koop/Server | SERVERCraftItem/PurchaseItem/RepairItem nehmen Tabelle und ID vom Client; Warteschlange zählt auf dem Client; keine Abstandsprüfung | BPC_PlayerInventoryComponent; W_CraftingQueue | Optimierung | Server prüft Station und Reichweite |
| A16 | sinn_pruefung.py | Spawner-Namen falsch geschnitten ([16:-4]) | sinn_pruefung.py:35 | Optimierung | [15:-4] |
| A17 | Gegenstände | Paket- und Ash-Zeile mit gleichem Namen (Wood/Ash_Wood …); falls ein Graph alte ID liefert, zählt sie in keinem Ash-Rezept | DT_ItemData; u3_bp_ids.py | Optimierung | Paket-Zeilen umbenennen/löschen, Graphen durchsuchen |

Vermutungen: V1 Gast-Inventar wird evtl. nie gespeichert (SetLockSaving false nur bei IsLocallyControlled); V2 Reparatur über falschen Platz; V3 Veredler voll → Gegenstand trotzdem weg; V4 Beutekisten füllen sich bei jedem Start neu; V5 Ausblenden verbirgt Alternativ-Rezepte.
Nicht geprüft: neue Ash-Funktionen (AshDropOrRemove, AshSwapOk, AshStackIdx, AshRefund), Sell/Decraft/Repair/Split ohne DSL-Abzug; nichts im Play gemessen.

## Prüfer B: Gleichgewicht und Wirtschaft (Tabellen 05.11. 17:17, Reparatur aus u4a_reparatur.py nachgerechnet)

| Nr | System | Befund | Quelle | Schwere | Vorschlag |
|---|---|---|---|---|---|
| B1 | Händler | Endlos-Geld: Händler verkauft 3 Planken für 3, kauft je Planke für 8 zurück; Holz 3 für 8, 1 Holz → 3 Planken von Hand. Stoffbeutel 5000 Münzen aus 98 Fasern | DT_ShopList:8–10; DT_ItemData:499,506,508; DT_Crafting_Player:3 | Kritisch | Verkaufspreis aus Rohstoffkosten × ≤0,5 (u3_umrechnen.py:110), Händler-Planke ≥3 je Stück, Stoffbeutel ~50 |
| B2 | Waffen-/Werkzeugleiter | Alle Stufen teilen eine Halteklasse → gleiche Werte; Kupfer/Eisen/Stahl ohne Nutzen | items.txt, schaden-werte.md:31–32,63–65 | Mittel (bekannt U3-Plan Frage 3, Roadmap Schritt 11) | Kind-Klassen je Stufe in Schritt 11 |
| B3 | Leiter Einstieg | Paket-Axt (3 Stöcke, 5 Stein, Spawner, Händler) schlägt Steinbeil | DT_Crafting_Player:2; Spawner; DT_ShopList:11 | Mittel | Axe in Spawnern/Händler/Handrezept durch Ash_Hatchet_Stone ersetzen |
| B4 | Planke | Hand 1 Holz → 3 Planken (Paket-Zeile), Werkbank 2 Holz → 1 Planke (Soll); Werkbank-Zeile tot | DT_Crafting_Player:3, Workbench:186 | Mittel | Handzeile streichen oder 1:1; S7even entscheidet Verhältnis |
| B5 | Verband | Paket-Verband aus 3 Fasern macht Ash-Verbände sinnlos | Player:6 gegen :12, Mortar:3 | Mittel | Handzeile Bandage streichen |
| B6 | Reparatur | „mindestens 1“ hebelt die Hälfte-Regel aus (Bogen 100 %, Steinwerkzeug 82 %); feste Kosten auch bei 95 % | u4a_reparatur.py:55–57 | Mittel | Menge-1-Zutaten weglassen, abrunden |
| B7 | Schwertkosten | Kosten laufen gegen die Stufe (Entermesser 20 Barren, Stahlschwert 5 Stahlbarren); Eisenwaffen an Werkbank, Werkzeug am Amboss | Workbench:167,170,175,189; Anvil:22 | Mittel | Schritt 11: Fundwaffen wieder Fund oder Amboss 4–6 Barren |
| B8 | Fernwaffen | Armbrust = Bogen-Klasse mit Holzpfeilen, viel teurer; Bolzen ohne Waffe; Bogen 3 kg | Workbench:35,174,134; ItemData:577,575,176 | Mittel | Armbrust+Bolzen bis U6b raus, Bogen 1,5 kg |
| B9 | Alchemie | Mörser-Kräutertrunk (3 Kräuter: 15 Leben/15 Durst) schlägt Alchemie; Kräutertrunk 1 am Alchemietisch für 20 Kräuter | AlchemyTable:2–8, Mortar:2,4; u3_essen.py:20–22 | Mittel | Alchemie-Zeile Ash_HerbalPotion_1 streichen, Mörser-Trank auf ~5/15 |
| B10 | Kleidung | Lederwams an Werkbank (5 Leder) billiger als Schneiderbank (6 Leder, 2 Sehnen) | Workbench:34, TailorBench:2; u3_umrechnen.py:198 | Mittel | Paket-Zeile LeatherShirt streichen |
| B11 | Sinn/Stil | Moderne Paket-Teile herstellbar: Codeschloss, „Sentry“-Selbstschussgerät, Garagenteile | Player:10, Workbench:26,29,32, Building:21,24,36 | Mittel | Zeilen jetzt streichen (m0_tabellen.py) |
| B12 | sinn_pruefung.py | Stationen nicht geprüft (Holzkohle „ok“ trotz Lehm ohne Quelle), „Setzen“ nach Namensanfang, Schnitt-Fehler [16:-4] | sinn_pruefung.py:8,30,68 | Mittel | Station als Pflicht-Zutat, Setzen nur mit Building-Klasse, [15:-4] |
| B13 | Quellenplan | Sand und Blumen fehlen in u6a_welt.csv | roadmap-spielbar-umps-design.md:97 | Mittel | Zeilen ergänzen |
| B14 | Stationsstufen | Blasebalg, Löschtrog, Schleifstein herstellbar ohne Wirkung | Player:13,61,69; Workbench:40,81,93 | Optimierung | bis U6b raus |
| B15 | Ausdauertränke | wirken nicht (0/0/0/0), kosten bis ~39 Kräuter | u3_essen.py:26; AlchemyTable:9–11 | Optimierung | Rezepte bis EffectID streichen |
| B16 | Essen | Kochtopf „verbranntes Fleisch“ reiner Verlust; Fischsuppe schlechter als Braten; roher Kürbis 30/30 schlägt alles | CookingPot:9,5; u3_essen.py | Optimierung | Zeile streichen, Werte anpassen |
| B17 | Doppelzeilen | Paket-Zeilen (Werkbank, Bett, Lagerfeuer, Truhe, Pfeil) unterbieten Ash-Gegenstücke | Player:5,7–9; Workbench:6,7,14 | Optimierung | in U3b mit dem Setzbar-Machen streichen |
| B18 | Verkaufswerte | Verarbeiten senkt den Wert (4 Erz 40 → Barren 20) | ItemData:358,389 | Optimierung | Preis = Rohstoffsumme × 1,2 je Schritt |
| B19 | Gewicht | Stapel Holz 50 kg, Erz 100 kg bei 30 kg Tragkraft; Rucksack wiegt 10 und gibt +10 | ItemData:506,507,572 | Optimierung | Stapel 40/20, Rucksack 2 kg |
| B20 | Rezept | Hühnertrog verbraucht Eisenschaufel | Workbench:137 | Optimierung | Schaufel raus |
| B21 | Reparatur | 7 Fundwaffen ohne Reparaturzeile | u4a_reparatur.py:47–53 | Optimierung | nach M2 eintragen |

Vermutungen: Händler zahlt vollen Preis (W_Shop nicht gelesen); Trinkschlauch/Tonkrug nach einem Schluck weg; Köhlermeiler/Großes Beet/Ofen nur mit Überladung herstellbar.
Stimmt: Stationskette ohne Sackgasse; Kupfer-/Eisen-/Stahl-Werkzeugrezepte gleich dem alten Soll.
Nicht geprüft: Schaden, Haltbarkeitsverlust, Sammelmenge, Händler-Logik (Blueprints ohne Editor nicht lesbar).

## Prüfer C: Bedienung und Spielspaß (Zeichenketten aus .uasset, IMC_Default entschlüsselt, Tabellen 05.11.)

Erledigt beim Prüfen: Hosen/Handschuhe auf Brust-Platz (behoben 8ae1b2c).

| Nr | System | Befund | Quelle | Schwere | Vorschlag |
|---|---|---|---|---|---|
| C1 | Inventar-Knöpfe | Drop/Destroy/Repair wirken auf das zuletzt überfahrene Fach; auf dem Weg zum Knopf überfährt die Maus andere Fächer; a496b19 behob nur Entf/Rechtsklick | W_Inventory (AshBtnDrop, AshBtnDestroy, AshRepairSel) | Mittel | Klick wählt Fach fest aus; Knöpfe nehmen die feste Auswahl |
| C2 | Warteschlange | Zutaten erst nach Ablauf abgezogen, „All“ rechnet mit vollem Vorrat; zweimal All → „Crafting Failed“ | u4a_fenster.csv:23; W_CraftingQueue | Mittel | Verplante Mengen abziehen oder beim Einreihen abziehen |
| C3 | Reparieren | Kosten vorher nicht sichtbar; „Repair all“ ohne Übersicht und Rückfrage | herstellen.md:28 | Mittel | Kostenzeile, Summe + eine Rückfrage |
| C4 | Stationen | Reparieren an jeder Station (Mörser, Alchemie, Bienenkorb); jede Station zugleich Kiste mit 16 Fächern | f7a8690; Handtest 45 | Mittel | Repair nur Werkbank/Amboss/Schneiderbank |
| C5 | Tasten | F vierfach: Licht, Sortieren Rucksack, Sortieren Truhe, Rezept anheften; Schnellleiste zeigt „F“ am Lichtplatz | Vorgaben; u4a_selbstpruefung.py:69,111,123 | Mittel | F nur Licht (Entscheidung S7even) |
| C6 | Tasten | G im Inventar „ein Teil fallen lassen“, in der Kiste „alles einlagern“ | kiste.md:7; Selbstprüfung:168 | Optimierung | Kiste: Shift+G für alles |
| C7 | Lagerfeuer/Ofen | Feuer-Ansicht = Paket-Refinery, Brennstoff/Garen über Rechtsklick-Menü, Paket-Großbuchstaben-Texte | W_Refinery; herstellen.md:14,25,49 | Mittel | Umbau nach Vorgabe #feuer |
| C8 | HUD | Zielpunkt, Anschau-Hinweis, Aufheben-Log („AGILITY POINTS“), Setz-Hinweis, Zustände, Kompass im Paket-Stil, im Bericht nicht als offen | u4a_fenster.csv:5–8,16,32,33,35 | Mittel | In Bericht/STAND nachtragen, Umbau nach §1/§3 |
| C9 | Fenster-Ring | Reiter Skills/Journal/Map/Social öffnen Paket-Seiten; Social in keiner Vorgabe | inventar.md:20–28 | Mittel | Social raus, Hinweisseiten |
| C10 | Herstellen-Werte | Schaden/Fällen fehlen, Essen ohne Sättigung/Durst, kein Tooltip | herstellen.md:9 | Mittel | Werte zeigen, Stack/Value bei Einzelstücken weg |
| C11 | Ton | Fenster-Handlungen stumm (nur Paket-Klick) | HUD §3:76 | Mittel | Materialklänge je Handlung |
| C12 | Zerreißen | Backpack/Bag_Cloth „Tear“ ohne Ertrag | DT_ItemData | Mittel | Ertrag eintragen oder Tear raus |
| C13 | Figur-Werte | Ash-Kleidung Schutz 0, Beutel 10 % Schadensminderung | DT_ItemData | Optimierung | Beutel auf 0 |
| C14 | Halten/Treffer | Hacke/Schaufel/Scharfer Stein als Messer, Keulen als Schwert, Beile/Spitzhacken/Fackel/Angel/Speere Item Type „Range Weapon“ | DT_ItemData | Mittel | Item Type Werkzeuge → Melee Weapon; Umbau U6 |
| C15 | Aufheben | Werkzeuge/Waffen landen im Rucksack, nicht auf freiem Platz 1–9 | U4a-Bericht:15 („vorerst“) | Optimierung | Vorschlag an S7even |
| C16 | Münzen | Münzanzeige zählt Ash_Coins + Cash; Bericht widerspricht sich | 59cc86c; U4a-Bericht:17,54 | Optimierung | eine Währung |
| C17 | Tasten | Paket-Funktionen belegt: X Drohne, L Begleiter, N Maske, O Emotes, T Aufwertmodus, K Nahbereichs-Chat | IMC_Default | Optimierung | aus IMC_Default nehmen (U4b) |
| C18 | Handtest | Punkt 16 verlangt Speichern/Laden an im Editor gesetzter Truhe, die das Paket nicht speichert | Handtest:22 | Optimierung | Truhe selbst bauen |
| C19 | Kiste | Titel immer „Storage“ | kiste.md:5,14 | Optimierung | Name des Behälters |
| C20 | Wenig UI | Kopf „Backpack · ingredients green“ | herstellen.md:7 | Optimierung | „Backpack“ |
| C21 | Namen | „Large Fence“ dreimal, „Short Fence“ zweimal, „Backpack“ doppelt | DT_ItemData | Optimierung | unterscheidbare Namen |

Vermutungen: V1 Cheat-Fenster W_InputInfo („GIVE ITEM“, „Allow Client Cheating“) evtl. über I/P erreichbar; V2 Tasten im offenen Fenster lösen zusätzlich Spieleingabe aus; V3 Doppelklick in der Truhe verbraucht Essen; V4 Abriss ohne Rückfrage, Stationslager-Inhalt verloren; V5 Werkzeuge als Fernwaffe zeigen Nachladen; V6 Ping/FPS-Zeile im HUD.
Nicht prüfbar: Bild, Ton, Maus/Tasten im Play.

## Beratung (Runde 3)
## Beratung Prüfer B
- Korrektur: B12c-Schnitt steht in sinn_pruefung.py:35.
- Widerspruch A4: Wasser ist bewusst keine Topf-Zutat (STAND Z. 59, S7even); Ursache Krug/Sand = B13, Behebung in U6a.
- Widerspruch A2 Zahl: Stoffbeutel = 98 Fasern ≈ 368 Münzen beim Händler; Formel ergibt 69.
- Halb-Widerspruch C13: 10 % kommt aus Paket-Vorlage; eigentlicher Fehler Ash_Backpack 10 kg bei +10 kg (B19).
- Bestätigt: A1/A2/A9 (=B1/B18), A3, A5, A6 (Durability 5/3/2/5/3/10), A10 (=B5/B17), A11 (=B6), A16 (=B12c), C10/C14 (=B2), C13.
- Neu B22 (Kritisch): keine Preisregel, gemeinsame Ursache von A1, A2, A9, B1, B18. B23 (Optimierung): Werte-Anzeige zeigt Rezept-Durability 3–10 bei Paket-Zeilen.
- Formel: Grundwert G (gesammelt 1, Holz/Stein/Lehm/Sand/Feuerstein 2, Eiche/Esche 3, Erz 5, Tierbeute 6); W = Σ(Menge×W)×1,2÷Ertrag, billigstes Rezept; Sell = abrunden(0,5×W) ohne Mindestwert; Buy je Bündel = aufrunden(1,5×W×Menge). Prüfung: Sell/Stück ≤ 0,5×Buy/Stück; Sell×Ertrag ≤ 0,6×Σ Zutaten.

## Beratung Prüfer C
- Widerspruch B19 teilweise: nur Ash_Backpack 10 kg/+10 kg; Ash_Bag_Cloth 3 kg/+10 kg/+8 Plätze → nur der billige Beutel lohnt.
- Widerspruch A12 Schwere: Mittel statt Optimierung (Zerreißen unumkehrbar, keine Rückfrage; W_ItemSlot TryUse öffnet nur Menü).
- Bestätigt: A15/C2 (W_CraftingQueue Z. 40–42 ruft SERVERCraftItem erst am Ende), A3 (Remove_Item.dsl Z. 21 setzt 1.0), A2/B1, A8 (12 LootSpawner_Box, 6 ToolBox auf L_AshWorld), A10/A-V5 mit C21, A11/B6 mit C3, A12=C12, A14=C16, B2=C14, A-V2 über C1/C22.
- Neu C22 (Mittel): Reparatur merkt nur Platz-Index; Sperre nur Anzeige; Sortieren/Umlagern während Laufzeit → anderes Teil repariert.
- Neu C23 (Optimierung): kein Doppelklick-Handler; C-V3 widerlegt; Kiste-Vorgabe „Doppelklick legt um“ und Handtest 4 laufen ins Leere.
- Offen: Wirkung IA_Emote/IA_DeployDrone (Abzug leer).

## Beratung Prüfer A
- Widerspruch C-V4 zweiter Teil: Lagerinhalt geht beim Abriss nicht verloren, fällt als BP_StorageStash heraus (BPC_Chest EndPlay → SpawnDestroyedItems). Ash-Stationen sind ohnehin nicht setzbar (161 Ash_Build_* ohne Halteklasse), nur im Editor gesetzt.
- Widerspruch B1-Vermutung: erledigt, SERVERSellItem liest Preis über GetItemDatafromID.
- Bestätigt: B1=A1+A2, B3=A6 (Axe Haltbarkeit 5.0), B4/B17 zu A10, B5=A10, B6=A11 (26 von 38), B12=A16, C2, C12=A12, C16=A14, C18; C-V4 erster Teil schwach (keine Rückfrage-Texte).
- Neu A18 (Kritisch bei Weitergabe): Cheat-Fenster W_InputInfo/W_Testing_ItemInfo („GIVE ITEM“) vom BP_PlayerController über Tastenereignisse I/P erreichbar; Server-Aufruf „Inv Linker Add Item Cheating“, Wirt immer, Gast mit „Allow Client Cheating“.
- Neu A19 (Mittel): Preise widersprechen sich in beide Richtungen; ein Preisskript nötig.
- Neu A20 (Mittel, Vermutung): Abriss-Beutel wird vermutlich nicht gespeichert.

## Runde 2 (07.11. vormittags, nach den Entscheidungen von S7even)
Entscheidungen auf der Seite [QA-Entscheidungen](https://claude.ai/artifact/P9hn1nj9UcU4xN6QeDSfvT) (`docs/analysis/2026-11-07-qa-entscheidungen.html`): C1 angeklicktes Fach, C5 bleibt (F wirkt je Fenster), C6 Shift+G, C4 nur Workbench/Anvil/Tailor's Bench, B4 Planke nur an der Workbench 1 Holz → 1, B3 Steinbeil statt Paket-Axt, B11 Codeschloss bleibt, A7 vor dem Tester-Build.

**Gebaut**
- H:\ASH 04e295c (Tabellen, `qa_tabellen.py --runde2`): B4 (Handrezept Planke raus, Werkbank-Handrezept 7 Holz + 2 Stein statt Planken, sonst Henne-Ei), B3 (Händler, vier Spawner, Handrezept Axe), C21 (zwölf Steinteile hießen „Wooden …“, Zäune I/II/III), Preise nach Regel neu (49 Verkaufspreise, Planke 1, drei Planken 11).
- H:\ASH 1169a28 (Oberfläche): C1 `W_Inventory.AshPickHover/AshUsePick` + Bild `W_ItemSlot.AshPick`; C6 `AshKey`; C19 `AshChestName` (Build ID der Bau-Komponente); C4 `AshRepOk/AshRepVis`, `AshRepairSel` gesperrt; C2 `W_Crafting.AshReserved/AshCanMake/AshClampAmt` (vorher prüfte Craft nur die letzte Zutat); C3 `AshRepCostCalc/Tick`, `AshAskRepAll`, `AshDoYes` Fall 3; C22 `W_CraftingQueue.AshRepCheck`; C10 `AshRExtra/AshRDmgSet/AshRFoodSet` (Klassenwerte der Halteklasse); C20; C9 `W_InventoryHUD.AshTabStep` ohne Social; C17 `IMC_Default` ohne X/N/L; C8 Vorgabetext `W_ShortNotification`.
- `sinn_pruefung.py`: Händler-Quelle über die Spalte Item ID statt jede Zelle.

**Geprüft im Play** (`qa_r2.py`, Spielstände vorher gesichert und Byte-gleich zurück): C1 Knopf nimmt das angeklickte Fach, Rand wandert mit; C2 12 eingeplant, zweites All blockiert; C10 Steinbeil Damage 30, Verband Health +40. Übrige Punkte nur im Handtest 12–21.

**Offen**: A7 braucht einen Nahkampf-Banditen (im Paket nur `BP_AI_HumanRanged`), eigenes Kapitel vor dem Tester-Build; C7, C8 (HUD-Umbau), C9 Hinweisseiten, C11, C16, Tasten O/K/T für U4b; C15 bleibt nach Entscheidung aus dem U4a-Handtest.

## Runde 3 und Gesamtprüfung Fenster und Tasten (07.11. nachmittags)
Auftrag S7even: Tasten an allen Knöpfen, danach „alle Fenster, Funktionen, Tastenbelegung und Verknüpfungen prüfen, das muss jetzt funktionieren“.

**Gebaut**
- H:\ASH c650f4a: Tasten-Schilder an allen Knöpfen, Tastenlogik `W_Inventory.AshKey`, Tipp-Sperre `W_InventoryHUD.AshTyping`, Gamepad-Reiter ohne Social.
- H:\ASH db71405: Chat `W_Chat.AshChatClose` (Enter ohne Text, Esc, Klick daneben schließen das Feld); Fensterfokus `W_InventoryHUD.AshFocusSelf` im Tick (Karte per M); Testkarte: Lagerfeuer Platz 11 aus dem Kletterblock von Platz 10 auf 9560/-1350.
- H:\ASH f4b0453: Rechtsklick-Menü `W_Inventory.AshOptKey` vor `AshKey` (Esc schließt nur das Menü, Del fragt Destroy für das Menü-Teil).
- `Tools/ash_fenster_pruefung.py`: 26 Prüfungen mit echten Tasten im Play, Spielstand gesichert und Byte-gleich zurück. Erster Lauf 26/26.

**Geprüft**
- Alle Aufrufe eigener Funktionen in 35 Fenster- und Kern-Blueprints mit ihren festen Werten (`node_infos`): keine weiteren verlorenen Werte.
- Tastenbelegung: alle vier Eingabe-Kontexte, Tasten-Ereignisse in `BP_PlayerController` und `ThirdPersonCharacter`, alle Tasten-Schilder der Oberfläche gegen ihre Wirkung.
- Im Play: Rucksack, Herstellen, Kiste (T, Shift+G, H, G, F), alle zehn Stationen per E, Ofen und Lagerfeuer, Händler, Bauen (B), Karte (M), Pause (P), Chat, Rechtsklick-Menü, Spieltasten nach dem Schließen.

**Gelernt**
- Ein Fenster, das per Tick den Fokus setzt, bekommt ihn nicht, wenn eine andere Seite des Umschalters sichtbar ist (Karte). Fokus gehört an den Rahmen, nicht an eine Seite.
- Im Editor-Play beendet Esc das Play, solange kein Fenster den Fokus hat. Esc-Fälle ohne Fenster bleiben Handtest.
- Händler und andere Halte-Interaktionen (0,5 s) gehen mit einem Tastendruck nicht; das Skript löst sie direkt aus.
- Eine Überschneidungsprüfung der Testkarte (Grenzen aller `AshT_`-Teile) fand das verdeckte Lagerfeuer sofort; vorher war es nur mit E unauffällig „kaputt“.

**Offen**
- Handtest 1–29 durch S7even.
- Waffenanzeige am Bogen (0/10, B SEMI, T Upgrade, Reload required) bleibt bis zum HUD-Umbau C8 (S7even 07.11.).
- K (Sprechfunk, Selbstmord), H, L und Gamepad-Steuerkreuz unten sind belegt, ohne Wirkung (zu U4b mit O/K/T).
- Gamepad: Taste rechts schließt bei offenem Rechtsklick-Menü Menü und Inventar zugleich (Paket-Verhalten, nicht geändert).

## Aus STAND übernommen (09.11.2026)

- **QA-Prüfung 07.11. (Prüf-Leitung, drei Prüfer, H:\ASH bis f4b0453, gepusht), [Bericht](analysis/2026-11-07-qa-pruefung.md), [Handtest](https://claude.ai/artifact/T754u6UYmdt8epmpcLthxJ) ([Liste](tests/2026-11-07-qa-handtest.md), 42 Punkte) **bestanden 08.11.**, [Entscheidungen](https://claude.ai/artifact/P9hn1nj9UcU4xN6QeDSfvT), Testkarte `L_AshTests` Platz 12 „QA“ (ed3e50e).** Handtest bestanden, offen: die Punkte unten.
