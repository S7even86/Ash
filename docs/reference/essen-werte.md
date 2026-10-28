# Essen: Nährwerte und Verderben

Stand 28.10.2026 (Essen-Umzug, Fortsetzung B6/B7). Alle Werte sind ESRPG-Werte, wenn nicht anders vermerkt. Die Vorschläge zu Nährwerten
und Verderben hat S7even am 28.10. bestätigt.

## Wie ESRPG Essen wirken lässt

- **Fleisch, Fisch, Ei, Paprika, Beeren, Pilze, Getränke:** Spalte `UseAbilityClass` in `DT_Items` zeigt auf einen Blueprint
  `BP_Ability_ChangeState_<Art>`. Er ändert Leben, Ausdauer, Hunger und Durst sofort und über eine kurze Zeit. Die Zahlen stehen in den
  Standardwerten des Blueprints. Der Text `AbilityText` im selben Blueprint ist nur die Anzeige im Spiel.
- **Mais, Rübe, Kürbis, Kohl:** Die Spalte `Handles` zeigt auf `DT_Abilities` (`Ability_<Pflanze>`), von dort auf `DT_StatusEffects`
  (`Effect_<Pflanze>`). Die Werte stehen dort als `EffectAttributes` („Max%PerSecond“ mal Dauer = Prozent vom Höchstwert). Dazu kommen
  Zusatzwirkungen über `CharacterAttributes`.
- **Verderben:** In `DT_Items` stehen `CanDecay`, `DecayTime` (Sekunden) und `DecayItem`. Ändern mit `Tools/ash_tables/apply_verderben.py`.

## Nährwerte heute

„Sofort“ = beim Essen. „Über Zeit“ = verteilt auf die genannte Dauer. Prozent = Anteil vom Höchstwert, ohne Prozent = feste Punkte.

| Essen (Zeile in `DT_Items`) | Wirkung über | Sofort | Über Zeit |
|---|---|---|---|
| Rohes Fleisch (`Usable_RawMeat`), Forelle und Barsch roh (`Usable_Fish_1/2`) | `ChangeState_RawMeat` | −10 Leben, +10 Hunger | 15 s: −25 % Durst |
| Gebratenes Fleisch (`Usable_CookedMeat`), gebratene Forelle und gebratener Barsch (`Usable_CookedFish_1/2`), gekochtes Ei (`Ash_Egg_Cooked`) | `ChangeState_CookedMeat` | +10 Ausdauer, +10 Hunger | 10 s: +5 % Leben, +15 % Hunger |
| Verbranntes Fleisch (`Usable_BurnedMeat`) | `ChangeState_BurnedMeat` | −5 Leben, +10 Hunger | 15 s: −25 % Durst |
| Verdorbenes Fleisch (`Usable_SpoiledMeat`) | `ChangeState_SpoiledMeat` | −25 Leben | 15 s: −25 % Hunger, −50 % Durst |
| Rohes Ei (`Usable_Egg`) | – | nicht essbar (zum Ausbrüten) | – |
| Paprika (`Usable_Pepper`) | `ChangeState_Pepper` | +35 % Ausdauer | 10 s: +5 % Leben, +5 % Hunger, −25 % Durst |
| Mais (`Component_Corn`) | `Effect_Corn` | – | 10 s: +5 % Leben, +15 % Hunger; bis 3-mal stapelbar |
| Rübe (`Component_Beet`) | `Effect_Beet` | – | 30 s: +10 % Leben, +10 % Hunger; +15 Nahkampfschaden |
| Kürbis (`Component_Pumpkin`) | `Effect_Pumpkin` | – | 60 s: +30 % Leben, +30 % Hunger; +30 % Nahkampf-Widerstand |
| Kohl (`Component_Cabbage`) | `Effect_Cabbage` | – | 60 s: +10 % Leben, +10 % Hunger; +25 höchstes Leben |
| Beeren, Steinpilz, Hallimasch (`Ash_Berries*`, `Ash_Mushroom_*`) | `ChangeState_Banana` | – | 5 s: +5 % Leben, +5 % Ausdauer, +10 % Hunger, +5 % Durst |
| Verdorbene Beeren und Pilze (`Ash_*_Spoiled`) | `ChangeState_SpoiledBanana` | −10 Leben, −15 % Hunger, −15 % Durst | – |

Die Fleisch-, Paprika- und Beeren-Zeilen sind aus den Wirkungstexten der Blueprints abgelesen. Gegen die Standardwerte der Blueprints ist das
noch nicht geprüft; `Tools/check_essen.py` prüft von diesen Werten nur das Verderben der sieben Fleisch- und Fischzeilen, keine Nährwerte.

**Entschieden (S7even 28.10.): Die Werte bleiben, wie sie sind.** Sie erfüllen die Regel aus dem Plan schon: Roh schadet, gebraten ist am besten,
verbrannt schadet etwas, verdorben macht krank. Gemüse gibt weniger Hunger, dafür einen kleinen Vorteil im Kampf. Verbranntes Fleisch bleibt
essbar, weil ESRPG es so gebaut hat. Der Text „Nicht essbar“ ist dafür zu streng. Er wird „Verkohlt. Stillt kaum den Hunger und schadet
dem Magen.“

## Verderben

| Essen | ESRPG | **Seit 28.10. (von S7even bestätigt)** | Verdirbt zu |
|---|---|---|---|
| Rohes Fleisch, Forelle und Barsch roh | 5 min | 20 min | Verdorbenes Fleisch |
| Gebratenes Fleisch, gebratene Forelle und gebratener Barsch, verbranntes Fleisch | 5 min | 40 min | Verdorbenes Fleisch |
| Gekochtes Ei | verdirbt nicht | verdirbt nicht | – |
| Mais, Rübe, Kürbis, Kohl, Paprika | verdirbt nicht | verdirbt nicht | – |
| Beeren (Ash) | 8–10 min | unverändert | Verdorbene Beeren |
| Steinpilz, Hallimasch (Ash) | 15 min | unverändert | Verdorbener Pilz |

Eingespielt am 28.10. (`apply_verderben.py`, Sicherungen `backup/DT_Items_Verderben_*`). Ei und Gemüse verderben nicht. Es gibt keinen passenden verdorbenen Gegenstand für sie, und „verdorbenes Fleisch“ passt nicht (Regel im Plan).
Ein verdorbenes Gemüse wäre ein neuer Gegenstand mit eigenem Modell. Den gibt es erst, wenn S7even ihn will.

Kisten und Keller können das Verderben bremsen: Spalte `DecayFactor` je Behälter (ESRPG-Doku 3.2).

## Tränke (seit 28.10.2026, S7even: drei Stufen in drei Farben)

Rot heilt, Blau gibt Ausdauer, Grün (Kräuter) heilt, stärkt und stillt den Durst. Stufe 2 wirkt doppelt, Stufe 3 dreifach so stark wie Stufe 1.
Modelle aus „Medieval Alchemist“ (`Ash/Items/Potions/<Trank>/`), gebaut mit `Tools/traenke_bauen.py`; Wirkungen mit `Tools/traenke_wirkung.py`.

| Stufe, Modell | Rot (Leben) | Blau (Ausdauer) | Grün (Kräuter) |
|---|---|---|---|
| 1 Phiole, 12 cm | Roter Trank `Usable_RedDrink`: sofort +25 % Leben (ESRPG) | Blauer Trank `Usable_BlueDrink`: sofort +25 % Ausdauer (ESRPG) | Kräutertrank `Usable_HerbalDrink`: 10 s je +15 % Leben, Ausdauer, Durst (ESRPG) |
| 2 Kugel mit Hals, 18 cm | Starker Heiltrank `Ash_HealthPotion_2`: sofort +50 % Leben | Starker Ausdauertrank `Ash_StaminaPotion_2`: sofort +50 % Ausdauer | Starker Kräutertrank `Usable_FortifiedHerbalDrink`: 10 s je +30 % (vorher ESRPG +20 % Leben/Ausdauer, −20 % Durst über 15 s) |
| 3 runde Flasche, 22 cm | Großer Heiltrank `Ash_HealthPotion_3`: sofort +75 % Leben | Großer Ausdauertrank `Ash_StaminaPotion_3`: sofort +75 % Ausdauer | Großer Kräutertrank `Ash_HerbalPotion_3`: 10 s je +45 % |

Außerhalb der Stufen: Destillierte Essenz `Usable_DistilledEssence` (eckige Flasche, fast klare Flüssigkeit, Wirkung ESRPG: 10 s −25 % Leben,
+10 % Ausdauer, −10 % Hunger, −10 % Durst) und die leere Glasflasche `Usable_WaterJar` (Kugel mit Hals ohne Flüssigkeit, fasst 8 Schlucke).

**Noch offen:** Rezepte. Die ESRPG-Alchemie (Kessel, Blüten zerreiben, Roter und Blauer Trank, Essenz) ist seit der Crafting-Stufe 1 (5.10.)
aus den Listen, bis der Beruf Alchemie gebaut wird; herstellbar ist heute nur der Kräutertrank am Mörser. Rezepte für Stufe 2 und 3
(mehr Zutaten plus Essenz) gehören zum Kapitel 16 Crafting-Stationen bzw. zum Beruf Alchemie. Handelswert der neuen Tränke wie Stufe 1.
