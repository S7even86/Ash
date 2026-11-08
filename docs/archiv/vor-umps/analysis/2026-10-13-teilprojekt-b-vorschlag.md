# Teilprojekt B „Überlebens-Handlungen“ – Bestand und Vorschlag (13.10. nachts)

Quelle: Simple Survival Animation Pack (`/Game/Vendor/SimpleSurvivalAnimationPack/Animation/Sequence`), Ziel wie in Teilprojekt A:
Paket-Animationen auf die MetaHuman-Figur (`Bewegung/MH`), abgespielt als ESRPG-Zeilen in `DT_AshAnimations_Player`.
Noch nichts gebaut. Erst die Fragen unten klären, dann Entwurf → Plan.

## Was das Paket hat (nur bloße Hand „BH“, wenn nicht anders genannt)

| Handlung im Spiel | ESRPG-Zeile heute | Paket-Animationen | Bemerkung |
|---|---|---|---|
| Holz hacken | `Tool_Hatchet`, `Tool_Hatchet_Hit` | `Wood-Chopping_Start / _Loop / _End` | Paket: Beginn → Schleife → Ende (Haltung zweihändig am Stiel) |
| Abbauen (Stein/Erz) | `Tool_Pickaxe`, `_Hit` | `Mining_Idle`, `Mining_Loop` | Schleife + Ruhepose |
| Häuten | (ESRPG: Ernten am Tier) | `Skinning`, `Crouch_Skinning` | geduckt + stehend |
| Essen | `Use_Food` | `Eat`, `Crouch_Eat` – auch **1H** und **2H** | Waffe darf in der Hand bleiben |
| Trinken | `Use_Drink` | **keine eigene** – Vorschlag `Heal_Potion` (Flasche an den Mund) | 1H-Fassung gibt es auch |
| Heilen | (Verband/Trank) | `Heal_Injection`, `Heal_Potion` (+ geduckt, auch 1H) | |
| Schlafen | Schlafrolle | `Sleep_Start / _Loop / _End`, `Crouch_Sleep_Start` | wie Sitzen gebaut (Phasen) |
| Aufheben | Aufheben-Interaktion | `PickUp_01/02` (+ geduckt, auch 1H) | 2 Varianten |
| Bedienen (Tür, Truhe, Hebel) | Interaktion | `Interaction_01/02` (auch 1H) | |
| Werfen | `Throw_Aiming_Stone/Torch` | `Throw`, `Crouch_Throw` (auch 1H) | |

Fehlt im Paket: Schaufeln, Hacken (Feld), Angeln, Gießen, Hämmern am Bau. Die bleiben vorerst bei ESRPG.

## Vorschlag Reihenfolge

1. Essen, Trinken, Heilen (einfach: eine Animation je Zeile, 1H-Fassung mit Waffe in der Hand).
2. Aufheben + Bedienen (häufig, sofort sichtbar).
3. Holz hacken + Abbauen (Schleifen, Treffer-Moment wie beim Schwung-Moment).
4. Häuten, Schlafen (Phasen wie Sitzen).
5. Werfen.

## Fragen an S7even (einzeln stellen)

1. **Holz hacken:** jeder Klick ein Hieb (wie heute) **oder** Taste halten = Beginn → Schleife → Ende?
2. **Trinken:** passt die Trank-Bewegung (Flasche an den Mund) für Wasserschlauch/Flasche/Krug?
3. **Aufheben:** immer die Bück-Bewegung, oder nur bei Dingen am Boden (nicht bei Truhen)?
4. **Schlafen:** an der Schlafrolle hinlegen wie beim Sitzen (Hinlegen → Schlaf-Schleife → Aufstehen mit W/A/S/D)?
5. **Waffe bei Handlungen:** beim Hacken/Abbauen das Werkzeug ziehen (Halterung) – beim Essen/Trinken die Waffe in der Hand lassen (1H/2H-Fassung) oder kurz wegstecken?
