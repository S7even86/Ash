# Zieh- und Wegsteck-Animationen: Quellen (13.10., Chat Animationen)

Anlass: Bildserie `check_gasp_bewegung.py zieh_serie_bew` zeigte, dass `AS_Equip_BH-To-1H` (Simple Survival) hinter den rechten Rücken
greift statt quer zur linken Hüfte. Vermessung im Lager: `Tools/archiv-altes-ash/lager_zieh_vermessen.py` (Ergebnis `Ash/Saved/lager_zieh.txt`).
Bögen ausgenommen (eigener Satz aus Bow_MocapAnimPack am Kapitelende).

## Gemessen im Lager (rechte Hand, Mitte der Bewegung)

| Animation | Lizenz | Ziel der Hand |
|---|---|---|
| Simple Survival `Equip_BH-To-1H` (+ Ducken) | Fab, gekauft | rechts hinter dem Rücken (seitlich −21 cm) |
| Simple Survival `Equip_BH-To-2H` (+ Ducken) | Fab, gekauft | Rücken unten rechts – einzige geduckte Variante |
| Flexible Combat System `AxeAndShield_DrawWeapon/SheatheWeapon` | Fab, gekauft | **rechte Hüfte** (gleiche Seite), 1,53 s, UE4-Skelett |
| Flexible Combat System `2H_DrawWeapon/SheatheWeapon` | Fab, gekauft | Rücken über die linke Schulter, UE4-Skelett |
| Flexible Combat System `DualWield_*` | Fab, gekauft | Rücken |
| Open World Locomotion `Sword_PullOut/PutAway` | **kein Nachweis** | quer zur linken Hüfte (24 cm, +22 cm links) |

## Außerhalb (Netzsuche)

- **Mixamo (kostenlos, Adobe: lizenzfrei auch für kommerzielle Spiele, nur rohe FBX nicht weitergeben,
  https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html):** Hüfte quer: „Draw Sword 1/2“, „Sheath Sword 1/2“,
  „Withdrawing Sword“, „Sheathing Sword“ (Sword and Shield Pack); Rücken: „Draw/Sheath A Great Sword 1/2“, „Unarmed Equip Over
  Shoulder“/„Standing Disarm Over Shoulder“ (Melee Axe Pack); Seite/Hüfte rechts vermutlich „Unarmed Equip Underarm“/„Standing Disarm
  Underarm“; lange Gegenstände: „Grab Rifle From Back“, „Put Back Rifle Behind Shoulder“. Nur Stehen.
- Epic Slay/Game Animation Sample/Lyra: keine Zieh-Bewegungen. Freie Fab-Pakete (Motifect, Free Anims Mix, …): keine.
- Kaufoptionen (nicht im Fab-Bestand 06.10.): Gem Games „Weapon Animations“ (~9 $, 37 Clips), JustMaks „Sword animations“ (~27 $),
  Kubold „Sword Animset Pro“ (~58 $), GameDevHero Axe/One Handed Sword (~18 $), RIB „Spear MocapAnimPack“ (~45 $, TakeHide-Satz;
  gleicher Ersteller wie Bow_MocapAnimPack – Patreon prüfen).
- Ohne Kaufnachweis auf F:/I: (nicht einbauen): Essential Sword & Shield (Hüfte+Rücken), Kubold, Modern RPG (auch additiv), SGK.

Laufen/Ducken: nirgends frei vorhanden → stehende Bewegung nur auf den Oberkörper legen (wie heute die Montage im Slot UpperBody).
