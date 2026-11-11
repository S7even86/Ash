> **Ersetzt durch [docs/STAND.md](../STAND.md) (17.10.2026).** Nur noch Verlauf, hier nichts mehr eintragen.

# Offene Punkte – Stand 1. Oktober 2026, abends

Gesammelt vor dem PC-Neustart. Reihenfolge: zuerst, was du entscheiden oder testen musst, dann bekannte Lücken.

## A. Wartet auf dich

0. **Neu 02.10. nachmittags – Himmel aus DVS:** Nach deinem Testlauf (Nacht zu hell/„wie Tag“, Mond wie Sonne, bei Regen zu wenig Wolken) kommt der Himmel im Tal und auf der Testkarte jetzt aus Dynamic Volumetric Sky: Sterne, Mond, Wolken im Mondlicht, nachts dunkel, aber Umrisse sichtbar; bei Regen/Nebel dichtere Wolken, grauer Himmel, dunkleres Licht. **Bitte ansehen** (Play neu starten): u2, w1, w2, n1–n5 und x1–x8. Werkzeuge: `Tools/archiv-altes-ash/setup_dvs.py`, `setup_dvs_driver.py`, `add_dvs_driver.mjs`, `setup_maps_dvs.py`. **Noch offen aus deinem Testlauf:** t7 Kiste mit Kleidung, s5 Schlafen bis zum Morgen mit Übergang/Hinweis, v4 Anleitung Speichern/Laden, x7 (Regennacht) nicht getestet.
0b. **Neu 02.10. abends (während du weg warst):**
   - **Lumen ist an** (dein Auftrag: „wenn es gut aussieht, lass es so“). Vergleich `Ash/Saved/Screenshots/Ash_Vergleich/lumen_vergleich.jpg`: am Tag mehr Tiefe und weichere Schatten, nachts Sternenhimmel und Landschaft im Mondlicht (`lumen_nacht_ev5.jpg`); im Editor ca. 10–15 % weniger Bilder pro Sekunde (Dorf 46 → 41). Dafür in den Projekteinstellungen „Generate Mesh Distancefields“ an (Editor einmal neu gestartet).
   - **Grafik-Einstellung „Lumen aus“ – erledigt (02.10. abends):** Esc → Settings → Graphic settings, unterste Zeile „Lumen-Beleuchtung: Aus/An“. Gilt sofort (ohne „Apply“) und wird je Rechner gemerkt (eigener Slot „AshSettings“), auch nach Neustart. Aus = Engine-Lumen gesperrt, dann Himmelslicht wie vorher ohne Lumen. Bild `Ash/Saved/Screenshots/Ash_Vergleich/lumen_menue.png`. Prüfung `check_lumen_option.py` PASSED.
   - **Schlafen bis zum Morgen** mit Übergang: Bild wird schwarz, „Die Nacht vergeht …“, nach ca. 5 Sekunden ist Morgen (Bild `schlaf_uebergang.png`).
   - **Kiste mit Kleidung** auf der Testkarte.
   - Hinweis: Play stand auf 1 Spieler (Speicher-Test); für die Prüfungen wieder auf **2 Spieler** gestellt.
   - **Alle Prüfungen** mit DVS + Lumen erneut PASSED. Die rote ESRPG-Meldung „Accessed None … GetInstancedFoliageActor“ beim Start auf der Testkarte ist weg (leerer Foliage-Actor dort, Befund 17).
1. **Handtest Woche 6 (Paket 6)** auf der Seite „Ash Testlauf Woche 6“: Bisher sind 13 von 33 Punkten erledigt. Neu sind **x1–x8** (Wetter sichtbar). Danach exportiere ich die Tabellen, committe und setze den Tag `week-06`.
   Seite: https://claude.ai/artifact/Mdb9JPySvGgoQkXc6Apzdf
   Wichtig: Play neu starten. Der Regen-Fix (Befund 9: „klar, aber es regnet“) wirkt erst in einem neuen Play.
2. ~~Ich-Sicht: Haltung und Blickfeld wählen~~ **Entschieden 02.10.:** keine Halte-Pose, schlichtes True First Person (echte Animation, wie Bild 1 der Auswahl), Blickfeld 90. Beim Blick nach unten bleibt die Kamera höchstens 30 cm vor der Körpermitte (`EyeMaxForward`), damit Füße und Hand im Bild sind (erst 22 – damit sah man ab −70° ins Hemd, Befund S7even 02.10.; Prüfung `check_fp_holdpose.py` misst jetzt den Abstand zur Brust). Blickfeld zum Ausprobieren im Play: Konsole `ke * AshSetFOV 95` (60–130, gilt bis Play-Ende). Prüfungen `check_fp_holdpose.py` und `check_first_person.py` PASSED. Die Halte-Pose bleibt eingebaut, aber aus (`bHoldPose`).
3. ~~Nebel morgens schwächer?~~ **Erledigt anders (02.10.):** S7even sah gar keinen Nebel – das Nebel-Wetter machte nur den Fern-Dunst etwas dichter. Neu (`Tools/archiv-altes-ash/add_fog.mjs`, `setup_fog.py`, Prüfung `check_fog.py` PASSED): Bodennebel am Boden unter der Kamera, 10 ziehende Nebelschwaden (Engine Local Fog Volumes), Morgennebel an manchen Tagen auch bei klarem Wetter, Volumennebel überall an, Bewölkung bei Nebel 0,8. **Bitte ansehen:** Seite „Ash Nebel-Vergleich“ https://claude.ai/artifact/Btqnfs1Yf4D8SmGpVVHGhw – und im Spiel `ke * SetWeatherIndex 1`. **S7even 02.10.: „passt so“** – Dichte bleibt. Bekannt: Das MGE-Morgenlicht färbt Nebel vor 11 Uhr stark orange.
4. **Heute Abend: Karte bauen** – Banditenlager im Tal (läuft über die Session „Fragen“; TargetPoints `Bandit_Nah_1..3`, `Bandit_Bogen_1..2`, `Bandit_Anfuehrer`).

## B. Paket 6 – bekannte Lücken (dir schon gesagt)

- Die Figur legt sich dort hin, wo sie steht, nicht ins Bett.
- Körpertemperatur und Müdigkeit je Spieler werden nicht gespeichert (→ Paket 8).
- Ein Bett gibt man nur durch Abbauen wieder frei.
- Die Symbole „Unterkühlt“, „Frierend“ und „Erschöpft“ sind ESRPG-Platzhalter.
- Die Anzeige oben rechts bleibt sichtbar, wenn ESRPG-Menüs offen sind.

## C. Wetter – bekannte Lücken / Optionen

- ~~**Keine Aufprall-Spritzer**~~ **Erledigt 03.10. (mit S7even eingestellt, „passt so“):** Jeder GPU-Regenstrich wird beim Aufprall (Tiefenpuffer-Kollision) für 0,15 s zur kleinen Wasserkrone (DVS-Bild `T_Rain_Splash`, Material `M_AshRainSplash`, zweite Darstellung in `NS_AshRain`; `Tools/archiv-altes-ash/setup_rain_splash.py`, `Tools/archiv-altes-ash/add_rain_splash.mjs`). Die alten CPU-Emitter bleiben aus. Früherer Stand: **Versuch 02.10. abends ohne Ergebnis, zurückgebaut:** Die zwei abgeschalteten CPU-Emitter des DVS-Regens (Tropfen mit Strahl-Kollision → Ereignis → Spritzer) eingeschaltet und repariert (Tempo war ×100 = 1 500 m/s, dadurch flogen die Tropfen durch den Boden; Spritzer-Material reine Brechung → eigenes), aber auf keinem Bild waren Spritzer am Boden zu sehen. Den Ereignis-Teil des Spritzer-Emitters erreichen meine Werkzeuge nicht – das müsste man einmal im Niagara-Editor ansehen (mit dir oder später). Regen sieht aus wie vorher (Prüfungen PASSED). Nebenbei gelernt: Renderer per Werkzeug an/aus schalten bringt das System durcheinander (Regen verschwand bis zum nächsten Kompilieren).
- **Gewitter/Blitz** aus UMSP (gekauft) – „später“ vereinbart.
- **Weit entfernte Fichten** bleiben im Winter grün (Fernansicht `MA_Imposter` passt technisch nicht zur Schnee-Funktion).
- **Kisten, Fässer, Schubkarre** (Megascans-Modelle an `M_StandardMaster`) bekommen keinen Schnee, Zäune am selben Material schon. Ursache sehr wahrscheinlich: kräftige Normal-Maps (`NORMAL_Strength` 2–4); die Schnee-Funktion des Pakets erkennt „oben“ über diese Normalen. Lösung später: eigene Schnee-Maske über die Modell-Normale (Umbau der Funktion) – lohnt erst, wenn es stört.
- **Später beitretende Spieler** sehen zuerst trockenen Boden, der dann nass wird (Nässe rechnet jeder Rechner selbst).
- **Testkarte nachts** heller als das Tal (dort Auto-Belichtung, im Tal MGE-Belichtung) – nur Testkarte.
- **Hersteller-Materialien** (MGE-Grundmaterialien, Gras, Stroh, Fichten) sind per Skript verändert und nicht in git. Nach einer Neuinstallation eines Pakets: `Tools/archiv-altes-ash/setup_weather_ground.py` erneut ausführen. Sicherungen: `Ash/Saved/VendorBackup/2026-10-01/`, Originale auf `I:\MedievalGameEnvironment\Content`.

- **Wetter Schritt 1 gebaut (Nacht 03.10.):** Zustand „bewölkt“ (Platz 3), Abfolgen je Jahreszeit + Tageszeit (`WeatherTransitions`, `WeatherTimeFactors`, Werte in `Tools/archiv-altes-ash/setup_weather_control.py`), Regenstärke 0,2–1,0 mit „Nieselregen/Starkregen“, Temperatur nach Stärke, gespeichert; Spieltag 60 Minuten; nach dem Durchschlafen neues Wetter. Bau `Tools/archiv-altes-ash/add_weather_control.mjs`, Prüfung `Tools/archiv-altes-ash/check_weather_control.py`. Handtest: Seite „Ash Testlauf Nachtrag“, Gruppe „Wetter Schritt 1“ (ws1–ws7). Rest des Wetters (Sturm, Wind, Nässe, Geräusche …) nach Paket 7.

## D. Paket 7 (Kampf) – 7a gebaut (04.10.), 7b–7e offen

- **7a Bewegung gebaut (04.10.):** Rolle (Alt), Block nur vorn + Ausdauer, Parieren, Ausdauer (Angriff 15, 1 s Pause, Erholung 15/s), Lock-on (Mausrad-Klick) + Lebensbalken nur am Ziel, Treffer-Reaktion nach Richtung, Schadenszahlen standardmäßig aus. Animationen über das Lager: Rolle aus dem Flexible Combat System, Treffer aus dem Close Combat Animset. Handtest: Seite „Ash Testlauf Kampf 7a“, `docs/tests/week-08-checkliste.md`. Offen danach: Entscheidung Ich-Sicht im Kampf (A5), dann 7b Banditen.

- **Fragerunde Kampf 03.10. abends** (`docs/archiv/vor-umps/analysis/2026-10-03-fragenkatalog-kampf.md`): fordernd-fair, Lock-on per Taste, Treffer-Reaktion nach Richtung, Block nur nach vorn, Ich-Sicht erlaubt (sonst automatisch Schulter-Sicht), Banditen aus dem Fantasy Characters Pack, kämpfen als Gruppe, Anführer mit Spezialangriff, Wölfe 2–3 nachts und fliehen verletzt, Lager nach einigen Tagen neu besetzt, Grab-Regel bleibt, Respawn am Bett/Schlafrolle, Wiederbeleben im Koop (~30 s), kein Eigenbeschuss, Haltbarkeit + Reparatur, Fertigkeiten erst Teil 2, Schadenszahlen aus (einschaltbar), Lebensbalken nur beim anvisierten Gegner. Reihenfolge (F1, 04.10.): Bewegung zuerst (Ausweichen/Parieren/Ausdauer/Block/Lock-on), dann Banditen, Waffen, Wolf, Tod/Grab/Wiederbeleben. **Nächster Schritt:** Spec v2 §Kampf und Plan Task 7 an die Antworten anpassen.

- Ich-Sicht: True First Person ohne Halte-Pose (02.10. entschieden). Offen: im Kampf (Paket 7) prüfen, ob Schlag-Animationen in der Ich-Sicht gut aussehen; Blickfeld nach deinem Ausprobieren festlegen (`FirstPersonFOV` in `Tools/archiv-altes-ash/setup_fp_holdpose.py`).
- Weiter offen aus Paket 3: Körper-Ausrichtung für Mitspieler in der Ich-Sicht auf dem Server, Blickgrenzen ±80°.
- Ideen aus dem Hyper-Bericht (`docs/reference/hyper-pakete.md`): Lock-on, Trefferreaktion nach Richtung, Block nur von vorn.

## E. Session „Fragen“ (Lager, Konzept, Käufe) – zugeliefert 01.10. abends

**Erledigt (02.10.):**
- **AshLager, erster Durchlauf mit dem Wolf:** Plan `docs/archiv/vor-umps/superpowers/plans/2026-09-30-ash-lager.md` komplett. Wolf in Ash (`Vendor/AnimalVarietyPack/Wolf/`, 45 Assets, Prüfung PASSED, S7even: „Wolf ok“). Regel in Spec v2 §3.1: neue Fab-Pakete nur über das Lager. Liste: `docs/reference/vendor-migrationen.md`.

**Als Nächstes gemeinsam:**
- **Banditenlager** in `L_AshValley` bauen (TargetPoints `Bandit_Nah_1..3`, `Bandit_Bogen_1..2`, `Bandit_Anfuehrer`) und dafür im Lager Assets aussuchen (Kandidaten: `docs/reference/lager-lizenzen.md`, Abschnitt „Banditenlager“). Platzvorschläge aus `Tools/archiv-altes-ash/find_camp_spots.py`: ⭐ x 356 / y 76 m (flach, Waldrand, verdeckt) und ⭐ x 136 / y 256 m (Anhöhe, gut für Bogenschützen). Die Karte ist nur etwa 1 × 1 km groß, nicht 1,5 km wie in Spec v2 §4.4.

**Entschieden (02.10., mit S7even):**
- **Flaggen-Blueprint (Paket 8):** neuer Ordner `Content/Ash/Systems/Building/`.
- **Käufe für den Slice:** vorerst nichts kaufen.
- **`Burlap_Sacks`:** CC-BY 4.0 (Fab-Export 02.10.) → nutzbar mit Namensnennung.
- **4 Lager-Pakete ohne Lizenz** (`Animal_pack_ultra`, `DG_medieval_VK`, `ScavengersLootPack_CompletePack`, `Survival_Items_Pack`): aus dem Lager entfernen – **S7even löscht sie selbst**, danach prüfe ich das Lager und trage es in `docs/reference/lager-lizenzen.md` ein. Stand 02.10. mittags: alle vier noch da (`Content/Content/Animal_pack_ultra`, `Content/Content/DG_medieval_VK`, `Content/ScavengersLootPack_CompletePack`, `Content/Survival_Items_Pack`). **Erledigt: Stand 06.10. sind alle vier nicht mehr im Lager.**
- **Konzept v1** (Lore-Zeilen) und **`.codex/` + `LORE/`:** committet (`699fc6db`, `f946d4ca`).
- **Kartengröße** (Tal ca. 1 × 1 km statt 1,5 km laut Spec v2 §4.4): später entscheiden.
- **Ich-Sicht:** siehe A2.

**Noch offen:** Nebel morgens schwächer? (A3)

**Entschieden, kommt später (zur Info):**
- Schild und Beidhändigkeit erst in P1, auf einem Offhand-Slot. Animationsquelle zuerst Mixamo „Sword And Shield Pack“, dann Remocapp, sonst ein Kauf (Spec v2 §4.2/§8). Für Paket 7 heißt die Waffe jetzt `BP_AshWeapon_Sword` (Plan Task 7 Schritt 5 ist schon angepasst).
- Hyper-Pakete (z. B. „Hyper Choppable Trees V2 5.1“ auf F:) sind nicht lizenziert und dienen nur zum Anschauen.

## G. Banditenlager (02.10.)

- **Stand:** Grundgerüst auf Platz 3 (Anhöhe, x 136 / y 256 m) per `Tools/archiv-altes-ash/build_bandit_camp.py`, danach von S7even angepasst (Lager und Gelände). Commits `fc29dbe2`, `9d91faae`. 6 Banditen-Markierungen (`Bandit_Nah_1–3`, `Bandit_Bogen_1–2`, `Bandit_Anfuehrer`) → Paket 7 Task 7 macht daraus `BP_AshSpawnPoint`.
- ~~**Lagerfeuer hat keine Funktion**~~ **Erledigt 02.10. abends:** Im Lager steht jetzt ein echtes ESRPG-Lagerfeuer (`Lager_Lagerfeuer`, gleiches Modell): brennt von selbst und dauerhaft (verbraucht kein Holz, Regen löscht es nicht), wärmt wie jedes Lagerfeuer, E öffnet Kochen/Craften, Hineinlaufen kostet 10 Leben pro Sekunde (nur Spieler). **03.10.:** Radius war 3 m (behoben); jetzt hat **jedes** Lagerfeuer den Feuerschaden: `BP_AshCampfire` (Kind des ESRPG-Lagerfeuers), die Bautabelle baut es, die gesetzten Lagerfeuer auf Testkarte und Tal sind getauscht (`Tools/archiv-altes-ash/setup_ash_campfire.py`, `add_ash_campfire.mjs`, `swap_campfires.py`, Prüfung `check_campfire_damage.py`). Im Feuer liegen 3 Holz (ESRPG-Startfüllung) – die kann man herausnehmen. Wer es per Knopf ausmacht, muss es selbst wieder anzünden; der Schaden bleibt dann trotzdem an (Kleinigkeit, Paket 7). Werkzeuge `Tools/archiv-altes-ash/place_camp_fire.py`, `Tools/archiv-altes-ash/add_camp_fire.mjs`, Prüfung `check_camp_fire.py` PASSED. Altes Modell + Flammen-Effekt entfernt.

## H. Ressourcen als Foliage (02.10. abends)

- **Erledigt:** Jede Ressource gibt es jetzt auf zwei Wegen, im Spiel gleich: **einzeln** den Blueprint aus
  `Content/Ash/Items/Resources/` in die Karte ziehen, **viele** mit dem Foliage-Pinsel den passenden Foliage-Typ malen:
  `FT_AshTree_Spruce` (Fichte), `FT_AshTree_Oak` (Eiche), `FT_AshCollectable_Berry` (Beeren), `_Moss` (Moos), `_Nettle`
  (Brennnessel), `_Yarrow` (Schafgarbe). Kupfer bleibt Einzel-Blueprint (ESRPG-Minen haben keinen Foliage-Weg).
  Ablauf im Spiel: Axthieb auf eine gemalte Fichte/Eiche bzw. Annäherung an Kräuter/Beeren tauscht genau diese eine Pflanze
  gegen den Ernte-Blueprint; nicht geerntet → nach 60 s wieder gemalt; gefällt → Stumpf, wächst nach (15 Min.).
- **ESRPG-Fehler behoben:** Der Foliage-Manager kannte nur einen von 924 Foliage-Speichern des Tals → beim Mitspieler stand
  der Baum doppelt, nicht gefällte Bäume verschwanden für immer. Prüfung `Tools/archiv-altes-ash/check_foliage_resources.py` PASSED.
- **Test-Pflanzen** östlich vom Brunnen (3 Fichten, 1 Eiche, Beeren, Moos) – zum Ausprobieren; löschen, wenn nicht mehr nötig.
- **Erledigt (Nacht 03.10., dein Ja):** alle 4 625 großen Fichten (`spruce_full_01–03`) und 658 „Moos“-Pflanzen (MattedPratia) im Tal sind jetzt erntbar, an denselben Stellen, mit derselben Sichtweite. Je Fichtenmodell eine eigene Ernte-Fichte (`BP_AshTree_Spruce_02/_03`), damit eine angeschlagene Fichte nicht ihr Aussehen wechselt. **Neu: Die Fichten haben jetzt Kollision** (vorher lief man durch sie hindurch). Halbhohe und kleine Fichten (ca. 31 000) und die über 100 000 Moos-Büschel am Boden bleiben Deko. Skripte `Tools/archiv-altes-ash/setup_valley_foliage.py`, `Tools/archiv-altes-ash/convert_valley_foliage.py`, Prüfung `Tools/archiv-altes-ash/check_valley_foliage.py` PASSED. Bildrate im Tal bitte beim Handtest beachten.
- **Vorher offen:** Im Tal sind schon ca. 4 600 große Fichten (`spruce_full_01–03`) und 658 Moospflanzen
  als MGE-Foliage gemalt (nur Deko). Man kann sie auf unsere Foliage-Typen umstellen, dann ist jede davon erntbar.
  Kosten: alle 924 Foliage-Speicher des Tals werden neu gespeichert (große Dateien), Kollision jeder Fichte prüfen.
- **Noch nicht geprüft:** Speichern/Laden mit gefällten Foliage-Bäumen (ESRPG speichert den Stumpf-Actor; beim Laden muss die
  Zelle schon geladen sein), Handtest mit Axt und echter Annäherung.

## G. Wasser (Stand 04.10.)

- **Gebaut und automatisch geprüft:** schwimmen, tauchen, trinken, Krug füllen, Nässe, Kälte im Wasser, Schwimm-Ausdauer, Tod. Handtest: `docs/tests/week-07-wasser-checkliste.md`.
- **Angeln zurückgestellt** (Vorgabe S7even 04.10.): erst ein Spike auf dem Testbecken (Schwimmer ist ein Projektil mit eigener Wasser-Erkennung, siehe `docs/reference/esrpg-lehren.md` „Angeln“), dann 2 Plätze am Fluss + 2 am Teich.
- **Nässe speichern** → Paket 8 (Speichern). **Regen macht nass** → Wetter Schritt 4.
- **Teich ist nur 0,5 m tief** (Waten). Soll man dort schwimmen, muss Mapbau die Mulde tiefer graben, danach `Tools/archiv-altes-ash/build_water_volumes.py` neu.
- **Nachbesserung 05.10. (Wünsche S7even):** Unterwasser-Bild an der Kamera (Material `M_AshUnderwater` + Sammlung `MPC_AshUnderwater` unter `Ash/Systems/Water`, Ton `SC_Underwater_Loop`), Farbe/Sichtweite/Abdunkeln je Wasserfläche (`UnderwaterTint`, `UnderwaterVisibility`, `UnderwaterDarkPerMeter`; Vorgaben je Wassertyp in `Tools/archiv-altes-ash/water_presets.py`), Sprung ins Wasser bremst auf 1,5 m/s (`EntryMaxSinkSpeed`), Schwimmlage 20 cm tiefer (`SWIM_SINK` in den Bau-Werkzeugen), 45 s Luft. Das Unterwasser-Material des Water-Plugins wurde geprüft und verworfen (läuft ohne Plugin-Gewässer nicht brauchbar).
- **Trink-Animation am Wasser → eigenes Animations-Kapitel** (S7even 05.10.): kurz eingebaut, sah „total komisch“ aus, wieder entfernt. Ursache gefunden: Ich hatte die ESRPG-Tabelle `DT_Animations_Player` (Jess-Skelett) angesprochen statt `DT_AshAnimations_Player` (MetaHuman, Zeile `Use_Drink` → `A_Jess_Drink_MH`). Außerdem ist `Use_Drink` eine Geste „Flasche an den Mund“ nur für den Oberkörper – fürs Trinken am Ufer bräuchte es eine Animation zum Hinknien/Schöpfen.
- **Unterwasser offen:** weicher Übergang an der Wasserlinie, Dämpfen der übrigen Geräusche, Lichtmuster (Kaustik). `L_AshValley_Alt` hat noch alte Schwimmlage und alte Nebel-Volumes.
- **Fehlt noch:** Trink-Animation am Wasser, eigenes Nässe-Symbol, Regenfass, eigenes Angel-Modell, Sinken bei leerer Ausdauer (jetzt nur Luftverlust).
- **Ändert Mapbau Fluss oder Teich:** `Tools/archiv-altes-ash/build_water_volumes.py` + `Tools/archiv-altes-ash/check_water_volumes.py` neu ausführen. Nach `Tools/archiv-altes-ash/add_paket6.mjs` immer `Tools/archiv-altes-ash/add_water.mjs`.

- **Behälter mit Schlucken (06.10., Crafting Task 10):** Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke (der Wasserkrug heißt jetzt Glasflasche), E halten füllt alle, Trinkschlauch verliert alle 40 min einen Schluck, Knopf „Behälter füllen“ an Brunnen und Wasserspeicher. Handtest auf der Seite „Ash Testlauf Crafting“.
- **Rot seit 06.10. 16:15 (erster Lauf nach Task 10 – Ursache noch offen):** Prüfungen `becken` (Schwimmlage Kopf +3 statt +12..+27 cm) und `unterwasser` (Effekt-Schalter bleiben aus, Farbe der Fläche kommt an). Das Protokoll schreibt UTC-Zeiten; die frühere Angabe „14:15, vor Task 10“ war falsch. Seit dem letzten grünen Lauf (05.10.) liefen beide Teile nicht, Task 10 ist als Ursache also nicht ausgeschlossen. Wird untersucht.

## I. Crafting Stufe 1 (Stand 06.10. abends)

- **Gebaut und geprüft (Tasks 1–10):** Rezepte freischalten (Start, Beruf, Fund), drei Berufe mit 5 Stufen, Erfahrung an den Starter, Baupläne, Qualität gut/meisterhaft, Reparieren an der Werkbank (Knopf, Handtest bestanden), aufgeräumte Listen, Stoff = Leinen, Stroh statt Palmblatt, Knochenwaffen auf Knochen, Wasserbehälter. Prüfungen `Tools/archiv-altes-ash/check_crafting_all.sh`, `Tools/archiv-altes-ash/check_inhalte.py`.
- **Wartet auf dich:** Handtest-Seite „Ash Testlauf Crafting“ (29 Punkte, `docs/tests/week-09-crafting-checkliste.md`), darin neu: Berufe nach Speichern und Laden (cf27), Kosten beim Reparieren (cf28), nur Werkbank-Fach (cf29).
- **Task 11 gebaut (06.10. abends):** Berufs-Übersicht auf Taste B (rechts, Stufe, Erfahrung, Balken; jeder sieht seine eigenen Werte). Schlichter ESRPG-Stil, Aussehen folgt der Interface-Runde.
- **Abschluss-Durchsicht (Task 12, 06.10. nachts):** 5 Befunde behoben und geprüft: Nachlernen beim Erscheinen der Figur (heilt alte Spielstände nach Rezept-Änderungen, auch nach Tod und Laden), Sprung über mehrere Stufen lernt alle, Stations-Erfahrung im Koop bei gleichzeitigem Klick, Reparatur-Meldung mit Kosten, Setup-Skripte speichern geteilte Blueprints nur noch bei echter Änderung. Kleinere Punkte stehen im Crafting-Ledger.
- **Entschieden 06.10.:** Baupläne bleiben vorerst nur in der Test-Kiste; die Verteilung auf echte Beute kommt mit einer eigenen Beute-Runde.
- **Entschieden 06.10.:** Reparieren nur für das, was im Werkbank-Fach liegt (gebaut, Handtest cf29).
- **Platzhalter:** Strohdach-Modell (ESRPG-Holzdach), Stroh-Bild (Palmblatt), Symbole Trinkschlauch/Tonkrug (ESRPG), ungebrannter Krug = Lehmbrocken. Trinkschlauch-Modell SM_Pouch_01 hat nur Personal-Lizenz (Release-Liste).
- **Später (nicht in Stufe 1):** Kupfer/Bronze, Stahl, Endstufe (Name offen), Steinmetzbank, Gerbgestell, fehlende Eisenrüstung, Glas aus Sand (Glasflasche herstellen).

## F. Editor-Hinweis

- `ABP_Jess_MH` erscheint im Editor manchmal als ungespeichert, das kommt nur von Lese-Zugriffen. Immer **„Don't Save“** wählen.
