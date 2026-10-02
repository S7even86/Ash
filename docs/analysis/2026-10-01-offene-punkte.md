# Offene Punkte – Stand 1. Oktober 2026, abends

Gesammelt vor dem PC-Neustart. Reihenfolge: zuerst, was du entscheiden oder testen musst, dann bekannte Lücken.

## A. Wartet auf dich

1. **Handtest Woche 6 (Paket 6)** auf der Seite „Ash Testlauf Woche 6“: Bisher sind 13 von 33 Punkten erledigt. Neu sind **x1–x8** (Wetter sichtbar). Danach exportiere ich die Tabellen, committe und setze den Tag `week-06`.
   Seite: https://claude.ai/artifact/Mdb9JPySvGgoQkXc6Apzdf
   Wichtig: Play neu starten. Der Regen-Fix (Befund 9: „klar, aber es regnet“) wirkt erst in einem neuen Play.
2. **Ich-Sicht: Haltung und Blickfeld wählen** (Paket 7). Antwort z. B. „3 und 100“. **Schon eingebaut** (01.10. Nachmittag): Hand und Werkzeug stehen in der Ich-Sicht jetzt unten rechts (vorbelegt Haltung 3, Blickfeld 100); beim Schwung (Montage) wird die Hand losgelassen. Deine Wahl ist nur noch ein Wert in `Tools/setup_fp_holdpose.py`. Prüfung `check_fp_holdpose.py` PASSED.
   Seite: https://claude.ai/artifact/FSMcvYL2PKecxkfsVZE2Cm
3. **Wetter-Optik beurteilen** (Seite „Ash Wetter-Vergleich“): Nebel morgens ist eher kräftig – soll er schwächer werden?
   Seite: https://claude.ai/artifact/VgnqKZVp83PkrdhLEBP659
4. **Heute Abend: Karte bauen** – Banditenlager im Tal (läuft über die Session „Fragen“; TargetPoints `Bandit_Nah_1..3`, `Bandit_Bogen_1..2`, `Bandit_Anfuehrer`).

## B. Paket 6 – bekannte Lücken (dir schon gesagt)

- Die Figur legt sich dort hin, wo sie steht, nicht ins Bett.
- Körpertemperatur und Müdigkeit je Spieler werden nicht gespeichert (→ Paket 8).
- Ein Bett gibt man nur durch Abbauen wieder frei.
- Die Symbole „Unterkühlt“, „Frierend“ und „Erschöpft“ sind ESRPG-Platzhalter.
- Die Anzeige oben rechts bleibt sichtbar, wenn ESRPG-Menüs offen sind.

## C. Wetter – bekannte Lücken / Optionen

- **Keine Aufprall-Spritzer** als Partikel (Pfützen haben Regenringe). Machbar, aber ein eigenes, größeres System.
- **Gewitter/Blitz** aus UMSP (gekauft) – „später“ vereinbart.
- **Weit entfernte Fichten** bleiben im Winter grün (Fernansicht `MA_Imposter` passt technisch nicht zur Schnee-Funktion).
- **Kisten, Fässer, Schubkarre** (Megascans-Modelle an `M_StandardMaster`) bekommen keinen Schnee, Zäune am selben Material schon. Ursache sehr wahrscheinlich: kräftige Normal-Maps (`NORMAL_Strength` 2–4); die Schnee-Funktion des Pakets erkennt „oben“ über diese Normalen. Lösung später: eigene Schnee-Maske über die Modell-Normale (Umbau der Funktion) – lohnt erst, wenn es stört.
- **Später beitretende Spieler** sehen zuerst trockenen Boden, der dann nass wird (Nässe rechnet jeder Rechner selbst).
- **Testkarte nachts** heller als das Tal (dort Auto-Belichtung, im Tal MGE-Belichtung) – nur Testkarte.
- **Hersteller-Materialien** (MGE-Grundmaterialien, Gras, Stroh, Fichten) sind per Skript verändert und nicht in git. Nach einer Neuinstallation eines Pakets: `Tools/setup_weather_ground.py` erneut ausführen. Sicherungen: `Ash/Saved/VendorBackup/2026-10-01/`, Originale auf `I:\MedievalGameEnvironment\Content`.

## D. Paket 7 (Kampf) – vorbereitet, nicht begonnen

- Ich-Sicht-Halte-Pose: eingebaut (`Tools/add_fp_holdpose.mjs`, `setup_fp_holdpose.py`, Prüfung `check_fp_holdpose.py`). Offen: deine Wahl eintragen, Hand-Position je Blickfeld feinstellen, im Kampf (Paket 7) prüfen, ob das Loslassen bei jeder Schlag-Montage greift.
- Weiter offen aus Paket 3: Körper-Ausrichtung für Mitspieler in der Ich-Sicht auf dem Server, Blickgrenzen ±80°.
- Ideen aus dem Hyper-Bericht (`docs/reference/hyper-pakete.md`): Lock-on, Trefferreaktion nach Richtung, Block nur von vorn.

## E. Session „Fragen“ (Lager, Konzept, Käufe) – zugeliefert 01.10. abends

**Erledigt (02.10.):**
- **AshLager, erster Durchlauf mit dem Wolf:** Plan `docs/superpowers/plans/2026-09-30-ash-lager.md` komplett. Wolf in Ash (`Vendor/AnimalVarietyPack/Wolf/`, 45 Assets, Prüfung PASSED, S7even: „Wolf ok“). Regel in Spec v2 §3.1: neue Fab-Pakete nur über das Lager. Liste: `docs/reference/vendor-migrationen.md`.

**Als Nächstes gemeinsam:**
- **Banditenlager** in `L_AshValley` bauen (TargetPoints `Bandit_Nah_1..3`, `Bandit_Bogen_1..2`, `Bandit_Anfuehrer`) und dafür im Lager Assets aussuchen (Kandidaten: `docs/reference/lager-lizenzen.md`, Abschnitt „Banditenlager“). Platzvorschläge aus `Tools/find_camp_spots.py`: ⭐ x 356 / y 76 m (flach, Waldrand, verdeckt) und ⭐ x 136 / y 256 m (Anhöhe, gut für Bogenschützen). Die Karte ist nur etwa 1 × 1 km groß, nicht 1,5 km wie in Spec v2 §4.4.

**Du musst entscheiden:**
- **Flagge statt Claim-Totem (Paket 8):** In welchen Content-Ordner kommt das Flaggen-Blueprint? Die Struktur hat bisher kein `Systems/Building/` (Spec v2 §3.1, Konzept §18).
- **Käufe für den Slice:** Köcher/Bogen 15–30 $ und Medieval War Camp Kit ca. 30 $ (Zelte und Palisade fehlen im Lager). Später Forest Animals 30–60 $ (`docs/reference/mesh-quellen.md` §3). Humble-Bundles: Empfehlung nein.
- **`Burlap_Sacks` im Lager:** Lizenz unklar → Fab-Bibliothek neu exportieren (`docs/reference/lager-lizenzen.md`).
- **4 Lager-Pakete ohne Lizenz** (`Animal_pack_ultra`, `DG_medieval_VK`, `ScavengersLootPack_CompletePack`, `Survival_Items_Pack`): löschen oder liegen lassen? Migriert werden sie nie.
- **Konzept v1** (`docs/konzept/2026-09-28-ash-konzept-v1.md`): etwa 190 nicht committete Lore-Zeilen aus einem anderen Tab (Siegel, Magie, Story) – committen oder nicht?
- **Unversionierte Ordner `.codex/` und `LORE/`** im Repo: ins Git aufnehmen oder ignorieren?

**Entschieden, kommt später (zur Info):**
- Schild und Beidhändigkeit erst in P1, auf einem Offhand-Slot. Animationsquelle zuerst Mixamo „Sword And Shield Pack“, dann Remocapp, sonst ein Kauf (Spec v2 §4.2/§8). Für Paket 7 heißt die Waffe jetzt `BP_AshWeapon_Sword` (Plan Task 7 Schritt 5 ist schon angepasst).
- Hyper-Pakete (z. B. „Hyper Choppable Trees V2 5.1“ auf F:) sind nicht lizenziert und dienen nur zum Anschauen.

## G. Banditenlager (02.10.)

- **Stand:** Grundgerüst auf Platz 3 (Anhöhe, x 136 / y 256 m) per `Tools/build_bandit_camp.py`, danach von S7even angepasst (Lager und Gelände). Commits `fc29dbe2`, `9d91faae`. 6 Banditen-Markierungen (`Bandit_Nah_1–3`, `Bandit_Bogen_1–2`, `Bandit_Anfuehrer`) → Paket 7 Task 7 macht daraus `BP_AshSpawnPoint`.
- **Lagerfeuer hat keine Funktion** (S7even 02.10.): Im Lager stehen nur ein Modell (`SM_Campfire_001`) und ein Flammen-Effekt (`NS_Fire`). Es macht keinen Schaden, wärmt nicht (die Wärme aus Paket 6 zählt nur brennende ESRPG-Lagerfeuer) und man kann daran nicht craften. **Ziel:** ein echtes ESRPG-Lagerfeuer (`BP_Building_Campfire`), das dauerhaft brennt, an dem man craften/kochen kann, das wärmt und das Schaden macht, wenn man hineinläuft. Später (Paket 7/8), „muss jetzt noch nicht sein“.

## F. Editor-Hinweis

- `ABP_Jess_MH` erscheint im Editor manchmal als ungespeichert, das kommt nur von Lese-Zugriffen. Immer **„Don't Save“** wählen.
