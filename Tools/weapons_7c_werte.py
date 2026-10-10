# Messwerte und Aufrufe aus dem Vorab-Test Paket 7c (docs/analysis/waffen-7c-vorabtest.md, 10.10.2026). Wird per exec von
# setup_arrow.py, check_weapons.py und den Tabellen-Skripten gelesen. Griffwerte sind Startwerte (aus den Maßen gerechnet) –
# feinjustiert wird im BP (Task 2, Handtest).
import unreal

# Weapon_Pack SM_Sword: Klinge nach −Z (−118…+20 cm); ESRPG SM_Sword_003: Griff am Ursprung, Klinge nach +Z (−15…101) -> Roll 180,
# auf ESRPG-Länge (116 cm) 0,85
SWORD = dict(mesh="/Game/Vendor/Weapon_Pack/Mesh/Weapons/Weapons_Kit/SM_Sword", rot="180 0 0", offset="0 0 0", scale=0.85)
# Weapon_Pack SM_GreatAxe: Stiel nach +Z (−35…109), Kopf nach +X; ESRPG SM_Axe_001: +Z (−21…160), Kopf nach −X/−Y -> Gier 180.
# ESRPG-Zeile Weapon_Metal_Axe hat schon die Haltung Polearm (MetaHuman-Animationen Attack/Jump/Hit/Block_Polearm vorhanden)
AXE = dict(mesh="/Game/Vendor/Weapon_Pack/Mesh/Weapons/Weapons_Kit/SM_GreatAxe", rot="0 0 180", offset="0 0 0", scale=1.0, stance="Polearm")
# Brushify-Pfeil liegt längs Z (102 cm, Mitte am Ursprung); ESRPG SM_Arrow_Projectile längs X (79 cm, Spitze +X). Pitch −90 legt Z auf X;
# welches Ende die Spitze ist, prüft Task 4 mit einem Bild (sonst Pitch +90). 0,85 -> 87 cm
ARROW = dict(mesh="/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Arrow/S_Arrow_Arrow",
             broken=["/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Arrow/S_ArrowBroken_01",
                     "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Arrow/S_ArrowBroken_02"],
             rot=dict(roll=0.0, pitch=-90.0, yaw=0.0), length=87.0)
# Pfeil auf der Sehne: Bauteil „Arrow“ (ESRPG SM_Arrow) in BP_UsableItem_Bow, von BP_AshBow geerbt, im Ruhezustand unsichtbar,
# beim Spannen sichtbar -> bekommt das neue Modell (Regel: keine sichtbaren ESRPG-Modelle)
NOCK = dict(bp="/Game/Ash/Items/BP_AshBow", component="Arrow")
# Beutebehälter BP_LootContainer zeigt im Bauteil „Mesh“ ESRPG SM_InventorySack_001 -> Sack wie das Grab in 7e
SACK_MESH = "/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_BurlapBag_Dirty"
LOOT_COMPONENT = "Mesh"
# Übungsplatz (östlich, frei; Kampf-Raum hat wache Banditen): Spieler, Prüfwand 8 m in −Y, Prüfbaum 7 m in −X
SPOT_PLAYER = unreal.Vector(6000.0, 400.0, 120.0)
SPOT_WALL = unreal.Vector(6000.0, -400.0, 150.0)
SPOT_TREE = unreal.Vector(5300.0, 400.0, 1.0)
TREE_BP = "/Game/Ash/Items/Resources/BP_AshTree_Oak"
DUMMY_LABEL = "Kampf_Puppe_A"
DUR_PER_HIT = 1.0          # Metallbeil, Kampfaxt, Schwert: je Treffer −1 Haltbarkeit
DUR_PER_SHOT = 1.0         # Bogen: je Schuss −1
BASE_WOODCUTTING = 0.0     # nicht gemessen – seit S7evens Antwort (Kampfaxt mit Holzschaden) ohne Bedeutung
LANDING = "A"              # ESRPG erzeugt beim Aufprall einen BP_Item in eigener Funktion
LANDING_FN = "PlayHitEffects"   # BP_Projectile_Arrow überschreibt PlayHitEffects: BP_Item (SpawnItemHandle, Menge 1) an der
                                # Geschoss-Lage, Physik aus bei statischem Treffer (steckt), an bei beweglichem (fällt), unbegrenzt


def _hotbar(pawn):
    pc = pawn.get_controller()
    return [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0].get_editor_property("PlayerHotbar")


def main(pawn, release, slot):
    # wie die linke Maustaste (Server): ESRPG ItemMainInteraction(Release, Schnellleiste, Fach)
    pawn.call_method("ItemMainInteraction", (release, _hotbar(pawn), slot))


def face(pawn, target_location):
    # Figur und Blick aufs Ziel (Nahkampf-Spur geht in Blickrichtung der Figur)
    yaw = unreal.MathLibrary.find_look_at_rotation(pawn.get_actor_location(), target_location).yaw
    pawn.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    pawn.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)


def swing(pawn, slot):
    # Hieb drücken; loslassen 0,15 s später mit swing_release, Wirkung (Schaden, Holz-/Erzschaden, Haltbarkeit) ~2 s danach lesen
    main(pawn, False, slot)


def swing_release(pawn, slot):
    main(pawn, True, slot)


def health(actor):
    return float(actor.get_editor_property("Health"))       # Figuren (Kampf_Puppe_A: 129)


def tree_health(tree):
    return float(tree.get_editor_property("Durability"))    # BP_AshTree_Oak: 150, Metallbeil ~ −30, Kampfaxt ~ −26 je Hieb


def aim(pawn, slot, on=True):
    # Zielen (rechte Maustaste): ItemSubInteraction(Release, Item)
    pawn.call_method("ItemSubInteraction", (not on, _hotbar(pawn).call_method("GetItem", (slot,))))


def charge(pawn, slot):
    # Spannen: Zielen an, dann Maustaste drücken; gespannt nach ~2,1 s (Animation A_Jess_Combat_Bow_Shoot_Start_MH, Notify SetChargedState)
    aim(pawn, slot, True)
    main(pawn, False, slot)


def release(pawn, slot):
    # Loslassen frühestens 2,5 s nach charge: Schuss-Animation ruft Shoot (Notify) -> BP_Ability_Launch -> BP_Projectile_Arrow
    pawn.call_method("SetChargingMode", (False,))
    pawn.call_method("CheckChargeRelease")


def charge_client(pawn, slot):
    raise RuntimeError("Client-Weg misst Task 4 im Zwei-Spieler-Lauf (Ruling Task 1)")


def release_client(pawn, slot):
    raise RuntimeError("Client-Weg misst Task 4 im Zwei-Spieler-Lauf (Ruling Task 1)")


def pickup(pawn, item_actor):
    item_actor.call_method("TryInteract_BPI", (pawn,))   # Parameter laut BP_Item-Abzug in Task 4 bestätigen


def pickup_client(pawn, item_actor):
    raise RuntimeError("Client-Weg misst Task 4 im Zwei-Spieler-Lauf (Ruling Task 1)")


def take_all(pawn, container_actor):
    raise RuntimeError("Beutebehälter-Aufruf misst Task 6 (Banditen haben heute keine Beute, kein Behälter zum Messen)")
