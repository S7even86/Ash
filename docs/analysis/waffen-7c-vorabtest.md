# Vorab-Test Paket 7c – Waffen und Pfeil (10.10.2026)

Plan `docs/superpowers/plans/2026-10-10-paket-7c-waffen-pfeil.md` Task 1. Nur gelesen und gemessen (Play mit 1 Spieler auf dem
Übungsplatz von `L_AshTests`, Prüfwand und Prüfbaum nur für die Dauer der Messung gesetzt), nichts gespeichert. Werte und Aufrufe für
die späteren Tasks: `Tools/archiv-altes-ash/weapons_7c_werte.py`.

## Ergebnisse

- **Pfeil-Landung (Weg A):** `BP_Projectile_Arrow` überschreibt `PlayHitEffects` und legt beim Aufprall einen `BP_Item`
  (`SpawnItemHandle` = `Ammo_Arrow`, Menge 1) an der Lage des Geschosses ab. Physik **aus**, wenn das Getroffene statisch ist (Pfeil
  bleibt in der Wand stecken: gemessen 2 cm vor der Wandfläche, Drehung = Flugrichtung), **an** bei beweglichen Dingen (fällt).
  Lebensdauer unbegrenzt. „Steckt und lässt sich aufsammeln“ ist also schon halb da; Task 4 hakt in `PlayHitEffects` ein (Bruch,
  Lebensdauer 10 min, neues Modell). Ein Schuss in den Himmel landet weit draußen (> 140 m).
- **Bogen im Test schießen:** zielen (`ItemSubInteraction(False, Item)`), Maustaste (`ItemMainInteraction(False, Schnellleiste, Fach)`),
  nach ≥ 2,5 s loslassen (`SetChargingMode(False)` + `CheckChargeRelease`). Gespannt nach ~2,1 s (MetaHuman-Animation, Notifies
  vollständig übertragen). Ergebnis: −1 Pfeil, `BP_Ability_Launch` + `BP_Projectile_Arrow`, Pfeil steckt in der Wand.
  Falle: `TryChargeInteraction` allein spannt, schießt aber nicht (`InteractionItemContainer` leer, „Accessed None“).
- **Nahkampf im Test:** `ItemMainInteraction` drücken, 0,15 s später loslassen; Figur muss zum Ziel gedreht sein (Actor-Drehung,
  nicht nur Blick). Messung: Metallbeil −30, Kampfaxt (ESRPG `Weapon_Metal_Axe`) −26 Haltbarkeit am Baum (`BP_AshTree_Oak.Durability` 150);
  Schwert −5 Leben an `Kampf_Puppe_A` (129).
- **Haltbarkeit:** je Hieb −1 (Metallbeil, Kampfaxt, Schwert), je Schuss −1 (Bogen).
- **Kampfaxt:** die ESRPG-Zeile hat schon die Haltung **Polearm** und macht schon Holzschaden – passt zu S7evens Antwort „Holzschaden ja“.
  MetaHuman-Animationen für Polearm (Angriff 1–3, Sprung, Treffer, Block) sind vorhanden.
- **Modelle (Maße):** Weapon_Pack `SM_Sword` 139 cm längs −Z, `SM_GreatAxe` 144 cm längs +Z, Brushify-Pfeil 102 cm längs Z mit
  Bruchstücken 55/47 cm; ESRPG `SM_Sword_003` 116 cm, `SM_Axe_001` 181 cm, `SM_Arrow_Projectile` 79 cm längs X. Startwerte für Griff und
  Drehung in `weapons_7c_werte.py`, Feinjustierung im BP.
- **Pfeil auf der Sehne:** Bauteil `Arrow` (ESRPG `SM_Arrow`) im `BP_AshBow` (geerbt), im Ruhezustand unsichtbar, beim Spannen sichtbar
  -> braucht das neue Modell.
- **Banditen-Beute heute:** keine (`LootHandle` leer bei allen vier Rollen, Ausrüstung fällt nicht) -> Task 6 legt sie an.
- **Beutebehälter:** `BP_LootContainer`, Modell-Bauteil `Mesh` = ESRPG `SM_InventorySack_001` -> Sack `SM_BurlapBag_Dirty` (wie Grab 7e).

## Entscheidungen

- Pfeil-Modell: Brushify (Annahme 1 bestätigt), Spitze-Richtung prüft Task 4 im Bild.
- Kampfaxt: Weapon_Pack `SM_GreatAxe`, Haltung Polearm (Annahme 3, mit Holzschaden laut S7even).
- Pfeil-Landung: Weg A, Einhaken in `BP_Projectile_Arrow.PlayHitEffects` (Kind-Klasse überschreibt).
- Beutebehälter: Sack nötig (Task 6 Step 4).
- `BASE_WOODCUTTING`: entfällt (Kampfaxt soll Holzschaden machen).

## Offen für spätere Tasks

- Client-Wege (Mitspieler spannt/schießt/hebt auf): misst Task 4 im Zwei-Spieler-Lauf.
- „Alles nehmen“ am Beutebehälter: misst Task 6 (heute kein Behälter zum Messen).
