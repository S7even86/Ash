# Fakten aus der Vorab-Prüfung Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md Task 1,
# Bericht docs/archiv/bogen/2026-10-17-bogen-vorabtest.md). Wird per exec von bogen_setup.py, check_bogen.py und add_bogen.mjs-Helfern gelesen.

# ---- Eingaben (BP_Character_Player, ESRPG)
ESRPG_LINKS = "ItemMainInteraction"     # (Release, Container, Slot); läuft auf dem Server (wie beim Faustkampf, add_kampf.mjs Kopf)
ESRPG_RECHTS = "ItemSubInteraction"     # (Release, Item) -> SetAimingMode(true/false), wenn ItemCanAiming; bleibt ESRPG (Ruling Task 1)
ZIELEN_VAR = "ShouldAiming"             # Zielen-Zustand + Zielkamera (ESRPG SetAimingMode/SetAimingCamera)

# ---- Munition, Haltbarkeit, Schaden (alle auf dem Server)
# Pfeil einer bestimmten Art finden: Schnellleiste, dann Inventar durchsuchen (GetHotbarContainer/GetInventoryContainer -> GetItems),
# Zeile vergleichen; ESRPG CheckAmmo(AmmoType) kennt nur die Munitionsart (alle Pfeilarten = Arrow) und nimmt den ersten Platz.
PFEIL_ABZUG = ("BPI_Player", "TryToConsumeItem_BPI", ("Controller", "Container", "Slot"))   # wie ESRPG ItemUsed_Server
HALTBARKEIT_FN = ("BP_Character_Player", "TryToChangeItemDurability", ("Container", "Slot", "Value"))   # Value -1 je Schuss
# Schaden: BP_Projectile_Base erledigt Krit/Kopftreffer (CriticalBoneNames -> CriticalDamageMultiplier, HeadshotNotification_BPI),
# ApplyAdvancedPointDamage mit Verursacher-Controller, Stoß (AddDamageImpulse_BPI), Baum-/Erzschaden, Treffer-Ton/-Partikel/-Abziehbild
# je Fläche (Grass/Sand/Rock/Wood/Flesh, PlayHitEffects Multicast), Schaden aus den Attributen des Schützen (UpdateBaseDamage).
SCHADEN_ELTERN = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Projectiles/Base/BP_Projectile_Base"
SKILL_XP_FN = None                      # Fertigkeiten-System (Paket 9) noch nicht gebaut: kein eigener XP-Aufruf
KOPF_KNOCHEN = {"Bandit": ["head"], "Wolf": ["head"]}   # CriticalBoneNames der Gegner-Klassen (Wolf-Skelett in Task 11 prüfen)
KRIT_ATTR = "EasyRPG.Attributes.Base.CriticalDamage"

# ---- Status-Effekte (Runde 4)
STATUS_KLASSE = "/Game/EasySurvivalRPG/Blueprints/Abilities/StatusEffects/Base/BP_StatusEffect_TickDamage"
TEMPO_KLASSE = "/Game/EasySurvivalRPG/Blueprints/Abilities/StatusEffects/Base/BP_StatusEffect_OverrideSpeed"

# ---- Beute beim Tod
BEUTE_WEG = {"Bandit": "Tools/ash_tables/ash_loot_slice.csv -> ESRPG BP_LootContainer (Sack)", "Wolf": "BP_AshCarcass (häuten)"}

# ---- Tasten
TASTE_R = "Action Reload (ESRPG Nachladen; mit Bogen ohne Wirkung)"
MAUSRAD = "MouseWheelAxis: BuildingInput (Bauen), MapNavigationZoom (Karte) – beim Zielen mit Bogen frei"
SCHUSSART_TASTE = "R"                   # Ruling Task 1: R bleibt, Weiche nur mit Bogen in Zustand >= 2

# ---- Kampf (AC_AshKampf)
KAMPF_ROLLEN = "AC_AshKampf.Starte(Rolle): Arrays Ausdauer/Faktor/Abbruch/Zeilen je Rolle 1..10; Rückstoß RueckstossStarten(Ziel, Weite)"

# ---- Wurzelweg der Runde-2-Originale (Vendor/Bow_MocapAnimPack, gemessen 17.10.)
WURZEL = {
    "Melee": "Wurzel bewegt sich mit (Melee01 bis 43 cm, Melee03 20 cm) – Wurzelweg vorhanden",
    "Dodge": "kein Wurzelweg; Becken geht 31–42 cm raus und zurück (Ausweichen auf der Stelle) – Weg muss der Code liefern",
    "Hit_Light": "auf der Stelle",
    "Hit_Hard": "Wurzelweg 106–159 cm (rückwärts/seitwärts gestoßen)",
    "Cr_Hit": "auf der Stelle",
    "Death": "Wurzel 0, Becken fällt 87–159 cm weg (Körper fällt aus der Kapsel)",
    "Stun": "Start/End: Wurzel ±104–136 cm hin und zurück, Loop auf der Stelle",
    "Turn": "St_Turn90L dreht die Wurzel −90°, die anderen nur das Becken (90R, 180); geduckt verschiebt das Becken 48–68 cm",
}

# ---- Entscheidungen, die S7even sonst trifft (Nacht 17.10., S7even: „zur Not können wir Animationen nochmal ändern“)
BEINE = "b"                             # Ruling Task 4 (Messung 17.10.): Kampfhaltungs-Beine rutschen 51/36 % (normal 68/63, Bogen-Satz 75/77)
