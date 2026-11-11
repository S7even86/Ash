# Nacharbeit Tod und Am Boden (Fassung 2) – Festlegungen S7even 08.10. (Nachmittag), abgenommen „passt“

Vorschau (verbindlich): `docs/archiv/vor-umps/tests/seiten/ash-tod-vorschau.html` (Artifact 2gLXiUPmPjgrXKJLibLaoJ; #tod, #boden), Bild
`docs/tests/bilder/interface/vorgabe/tod-v2-vorschau.png`. Basis: Task-5 `WBP_AshDeathMenu`/`WBP_AshDeathScreen`, `WBP_AshDowned`.

## Gefallen
- Welt: Entsättigung fast vollständig (0,05), Helligkeit ~0,35, leichte Unschärfe, Vignette; **als eigener PostProcessVolume-Actor**
  (unbegrenzt, beim Respawn zerstören – Review-Befund Task 5), nicht an fremde Komponenten hängen; Prüfung wertet das Bild aus.
- Band quer über die Mitte (schwarz 85 %, nach außen auslaufend): **GEFALLEN** (Oswald ~4,2 em, Sperrung 0,32 em, rotes Leuchten),
  darunter „<Ort> · Tag n, hh:mm · von <Ursache>“ (Ursache aus ESRPG-Schadensquelle, Soft: sonst weglassen), Goldlinie,
  „Du wachst an deiner **Bettrolle** auf · <Ort>“ (Aufwachpunkt über eigenen `BPI_RespawnPoint` des Spielers; ohne Bettrolle „im Dorf“,
  nie ein Platzhalter), Ring mit Sekundenzähler (10 s, Goldanteil läuft ab) + „Aufwachen in n Sekunden“ + Knopf **Jetzt aufwachen (Enter)**.
- Unten Mitte: „Dein Beutel mit allem, was du trugst, bleibt **n Minuten** an <Ort>. Das Grab steht auf Kompass und Karte.“ (n aus DestroyTime).
- Nach dem Aufwachen: ESRPG-Respawn wie bisher; Post-Process weg; Grab-Tag `AshGrave`/`AshGraveOf:<Name>` (auch Client).

## Am Boden (Paket 7e liefert `AC_AshDowned`; Widget schon jetzt bauen, Soft-Bindung)
- Welt bleibt farbig, Vignette dunkel am Rand. Band unten (bottom 12 %): **AM BODEN** (Oswald 3 em, warmes Orange #e0a46a),
  „Ein Mitspieler kann dich aufheben · halte dich still“, roter Ring mit Sekunden bis zum Verbluten + „Du verblutest in n Sekunden“ +
  Knopf **Aufgeben (Enter)** (→ sofort Gefallen).
- Oben rechts kleiner Kasten „Gruppe“: Mitspieler mit Entfernung, „kommt“ wenn er sich nähert (Distanz sinkt).
- Prüfung: Debug `AshTestDowned` (Widget zeigen, Ring läuft), echter Tod mit Auto-Respawn 13 s; Bilder `gefallen`, `am-boden`.
