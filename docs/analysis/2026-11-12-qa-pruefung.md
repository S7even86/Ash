# Prüf-Team 12.11.2026: Figur, Aussehen, Inventar-Vorschau, Kleidung, Lager

Umfang auf S7evens Wunsch ohne Gleichgewicht und Wirtschaft. Zwei Prüfer, nur lesend:
- **A (Fehler und Ausnutzen):** Agent ue-replication-specialist.
- **C (Bedienung):** Agent ue-umg-specialist nach ux-review.

Danach eine Beratungsrunde und die Behebung durch je einen Bauer im Editor. Grundlage waren die Graph-Auszüge `H:/ASH/Saved/qa/hm/ed27_*.txt` und die Bilder vom 12.11.

## Gebaut
Alle H:\ASH-Commits sind im Play geprüft. Die Fenster-Prüfung stand nach jedem Schritt bei 52/52.

| Befund | Stufe | Behebung | H:\ASH | Beleg |
|---|---|---|---|---|
| A6 Fremde Figuren im Spiel ohne Aussehen | Kritisch | **Teil:** FigurLaden/FigurVerbinden für alle Figuren; Gast sieht Host echt, Host sieht Gast nur nachgestellt (Code per Python), Gast-Code erreicht den Server nicht | a481f01 | ed28_nachher3_gast_sieht_host |
| A5 index -1 BindGroomAsset, altes Binding hängt | Mittel | Index abgesichert, bei -1 Binding leer | a481f01 | Log ohne neue Warnung |
| A12 FigurAnwenden lief doppelt | Optimierung | InonRep um SetwithNotify | a481f01 | nur am Graph |
| A13 Erstes Aussehen ging ohne Spielstand verloren | Mittel | FigurSpeichern legt SAVE_Customization an | a481f01 | ED28-SPEICHERN PASSED |
| A1 Lager verliert Mitspieler-Codes (Delay 1.5) | Kritisch | Delay raus, Vormerkung FigurWartend | 26001fd | ed29_drei.sh 33/33, 3 Spieler |
| A4 Freier Platz behält altes Aussehen | Mittel | RemovePod → FigurStandard, leerer Code sendet [0] | 26001fd | ed29_lauf_final.txt |
| A15 Aussehen-Änderung im Lager kam nicht an | Mittel | Fenster schließen → FigurAktualisieren | 26001fd | ed29_a15_* (per Timer ausgelöst, Klick ungespielt) |
| A2 SERVERFigurCode ohne Prüfung | Mittel | Länge ≤ 18, Werte ≥ 0, höchstens alle 0,5 s | 26001fd | 3 Verstöße verworfen (direkt gerufen, ohne Netzweg) |
| A3 Vergleich gegen self statt Owner | Optimierung | GetOwner | 26001fd | nur am Graph |
| A10 nur ein ungültiger Pod je Aufruf entfernt | Mittel | Schleife über alle | 26001fd | beide Gäste weg, beide Plätze frei |
| C4 NECK/RING-Plätze trotz Fassung 3 | Mittel | ausgeblendet (Hidden, Lage bleibt) | 0a116fb | ed31_nach_inventar |
| C5 Meldung „Rucksack“ deutsch und unlesbar | Mittel | ST_AshUI frame.backpack, dunkler Grund | 0a116fb | ed31_nach_spiel_zoom |
| C2 Lager-Hilfstexte 8 px | Mittel | 14 px | 0a116fb | ed31_nach_lager |
| C8 „Nearby“ ohne Leerhinweis | Optimierung | „Nothing nearby“, Take all gedimmt | 0a116fb | ed31_nach_inventar |
| Neu: Figuren ab 6 m kahl (Groom-LOD ohne Cards) | Kritisch | AC_AshFigur.FigurHaarLod, LODBias -6 | 4d52d40 | ed32_vergleich_abstand, 0,6 ms je Figur |

Vor dem Prüf-Team am selben Tag behoben, im Bild abgenommen:
- Haar und Material (134415f)
- Vorschau-Haar (b06ed63, 64951ff, a8e4fe5)
- Haar-Aussetzer im Inventar (0174be1)
- Leinenschuhe (b37beb3)
- 33 Kleidungszeilen mit MetaHuman-Modell (da7e198)
- Lager eigenes Aussehen (96fe031)
- Mitspieler im Lager (95cb488)

## Entscheidungen
- **C3 orange Brauen:** kein Fehler. Es ist die Farbe „Haarfarbe_Rot“ (`ash_figur_farben.csv`, p2 0.9). Die Brauen nehmen die Haarfarbe. Frage an S7even, ob das zu grell ist.
- **A7, A8, A9 (Kleidung asynchron, Vorschau veraltet, Komponenten-Leck):** im Play nicht nachweisbar. Komponenten werden wiederverwendet, Mesh und Maske kommen im selben Bild. Nichts geändert.
- **C1 Lager-Kamera zu nah:** Das war die Prüf-Nahaufnahme, nicht die Spielkamera.
- **C12 halb geschlossene Augen:** Blinzeln in der Aufnahme.
- **A10 Teil 1:** PlayersIDs ist eine lokale Variable, kein Fehler.

## Gelernt
- Die MetaHuman-Grooms (BrushCut, Curly, FlatThick, Lashes) haben ab LOD2 keine Cards. Ohne LOD-Zwang verschwinden sie ab etwa 6 m und in jeder Szenenaufnahme.
- `SetBindingAsset` oder `SetGroomAsset` mit demselben Wert baut das Haar neu auf, für ein Bild ist es dann weg. Nur bei echter Änderung setzen.
- Python im Play löst Gast-Server-RPCs lokal aus. Gast-Wege prüft man über echten Wiedereintritt oder Timer im Spiel.
- Replikations-Flags an Custom Events und Struct-Felder lassen sich per Werkzeug nicht setzen. Solche Ereignisse legt S7even von Hand an (Anleitungen 63, 65, 66).

## Fehler (im Ablauf)
- Ein Bauer las je Knoten den ganzen Graph und blockierte den Editor etwa 25 Minuten. Er hat danach mit `nachtwache_editor.ps1` neu gestartet, verloren ging nichts.

## Offen
- **A6 Gegenrichtung:** Der Code des Gasts erreicht im Spiel den Server nicht. Dafür fehlt das Hand-Ereignis `SERVERFigurCode` auf AC_AshFigur (Anleitung 66), danach verdrahten.
- **A11:** SERVERApplyArmor ohne Prüfung. Ob das Ereignis Run on Server ist, ist nicht auslesbar. Gehört vor den Tester-Build.
- **A3 Rest:** Paket-Struktur mit Soft-Pfaden vom Client ungeprüft. Vor dem Tester-Build.
- **A14:** Tick-Last durch KoerperSichern, Accessed-None-Meldungen in AshHeadForOwner, blockierendes Laden in Pod-ApplyArmor. Optimierung.
- **C6 Licht der Vorschau:** dunkle Sätze kaum sichtbar, Haarsträhne vor der Lederkapuze, oranger Fleck auf der Schurkenkapuze.
- **C7 und C13:** Rasterzahl 11 bzw. ungleiche Panel-Höhen. Entscheidung bei S7even.
- **C9:** Reiter Berufe und Zauberbuch, nicht als Entscheidung festgehalten.
- **C10:** Unterhose reinweiß.
- **C14:** Lager-Code ohne Kopier-Rückmeldung.
- **C11:** Füße am Hang ohne Ausgleich. Entscheidung bei S7even.
- **Lager:** Kästchen „Invite a friend“ von Pod 3 und 4 überlappen wegen der Pod-Lage auf L_AshLobby. S7even verschiebt sie (Anleitung 64).
- **Texte:** DE-Texte noch nicht in locres (`Tools/sprache/lokalisierung.sh`). „Rucksack voll …“ steht noch fest deutsch im Blueprint.
- **Prüfsummen:** `speicher_umbau/SaveGames_vorher.md5` ist veraltet, die Play-Skripte melden deshalb FAILED.
- **Log:** Seit 09:38 UTC Flut „TRASH_BPC_PlayerComponent“, vermutlich Kompilieren während Play. Verschwindet wohl nach einem Editor-Neustart.

## Unabhängige Gegenprüfung (12.11. abends)
Urteil: belastbar für Einzelspieler-Figur, Inventar-Vorschau und Lager im Editor-Play. Für Koop im Spiel nicht: Gäste erscheinen bei anderen mit Standard-Aussehen und ohne Haar-LOD.
Neue oder geschärfte Punkte:
1. Fremde Figuren ohne Code bekommen weder FigurStandard noch FigurHaarLod (ed34_ac 508, 411). Sie sind also ab etwa 6 m kahl.
2. Die Rate-Sperre verwirft ohne Nachsenden. FigurSendenAn hängt am angenommenen Zweig (ed34_lc 175–187).
3. FigurAnwenden setzt Groom und Bindung immer neu (ed34_ac 252–257). Das kann das Haar für ein Bild ausfallen lassen.
4. FigurWartendAnwenden löscht mitten in der Schleife (ed34_lc 203–214).
5. LODBias nur für Gruppe 0 gesetzt, Kosten nur im Lager gemessen. Der Bart wirkt nah voller als vorher.
6. Reliable-Häkchen der Hand-Ereignisse nicht auslesbar.
7. Die Test-Kiste in /Game/Ash/Dev/TestKit wurde ohne vorherige Frage angelegt. Die Frage steht jetzt in STAND.
8. A10-Mehrfachfall nicht geprüft.
9. Ablegen per Klick, Durchstechen in Bewegung und die zweite Schurken-Reihe sind ungeprüft.
10. Gesicht und Haar weg nach max_walk_speed beim Sprint, ungeprüft.

## Anhang: Einzelberichte
Die Einzelberichte von A (15 Befunde) und C (14 Befunde) und die Beratung sind in der Übergabe `2026-11-11-uebergabe-planer-pruefer.md` zusammengefasst. Die Befund-Nummern oben entsprechen den Prüferberichten.

## Aus STAND übernommen (15.11.2026)

- **Figur, Inventar, Kleidung, Lager mit Prüf-Team (12.11., Planer/Prüfer):** Einzelspieler-Figur: Haar sichtbar (auch ab 6 m und in der Vorschau), Vorschau scharf und farbecht, 33 Kleidungszeilen mit MetaHuman-Modell. Lager zeigt eigenes und Mitspieler-Aussehen (3 Spieler im Editor-Play). Prüf-Team 15 Befunde bearbeitet, davon 3 nicht nachweisbar ohne Änderung; Fensterprüfung 52/52. Koop im Spiel: Gast-Aussehen erreicht jetzt den Server (S7evens Hand-Ereignis, H:\ASH 5f24465), im Editor-Play mit zwei Spielern belegt; Test auf zwei Rechnern offen. Gegenprüfung 12.11. abends; Nacharbeit erledigt (fremde Figuren mit Standard-Aussehen und Haar bis 20 m, zu dicke Strähnen behoben, Frisur-Sprung behoben, H:\ASH 2c6ac56, 571a70d). Handtest Teil F Punkte 35–46 auf der [Seite](https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp) ([Liste](tests/2026-11-12-figur-handtest.md)). Von Hand: Pod 3/4 auf L_AshLobby auseinander (Anleitung 64). Entscheiden: Haar in der Inventar-Vorschau jetzt dünn und hell, Brauen schwach (ed36_kopf_vergleich) – so lassen? Haarfarbe Rot zu grell? Fuß-Ausgleich am Hang bauen? Wolle/Leder/Kette/Paladin/Schurke/Bürger ohne Quelle (Sinn-Regel) trotzdem in die Clothing chest? Neue Test-Kiste liegt in /Game/Ash/Dev/TestKit, ok? [Bericht](analysis/2026-11-12-qa-pruefung.md), [Übergabe](analysis/2026-11-11-uebergabe-planer-pruefer.md).
