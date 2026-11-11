# Testgelände: Schwert-Tisch (S7even 24.10.) im Ausrüstungsraum von L_AshTests – Holz-, Eisen-, Stahlschwert und Ahnenklinge nebeneinander,
# je ein Schild. Nutzt Aufbau und Schilder aus place_waffen_tisch.py, fasst aber nur die eigenen Teile (Ash_Test_Tisch_Schwerter*) an –
# die beiden Waffen-Tische wurden von Hand verschoben und bleiben, wo sie sind. Wiederholbar (ersetzt nur den Schwert-Tisch).
# Aufruf: ue_remote.py G:/Game/Tools/place_schwert_tisch.py --timeout 120   (Editor offen, L_AshTests geladen, kein Play)
import unreal

MITTE = unreal.Vector(0, 2350, 0)   # Stellknopf: Raummitte, gegenüber der Metall-Kiste
src = open("G:/Game/Tools/place_waffen_tisch.py", encoding="utf-8").read()
src = src.replace('LABEL = "Ash_Test_Tisch_Waffen"', 'LABEL = "Ash_Test_Tisch_Schwerter"')
a, b = src.index("TISCHE = ["), src.index("GAP, GROUP_GAP, RAND")
src = src[:a] + """TISCHE = [("Schwerter", MITTE, [("Ahnenklinge", ["Weapon_Sword_Legend"]), ("Stahl", ["Weapon_Sword_Steel"]), ("Eisen", ["Weapon_Sword"]),
                                 ("Holz", ["Weapon_Sword_Wood"])])]   # von −X nach +X; von vorn (−Y) gelesen: Holz links, Ahnenklinge rechts
""" + src[b:]
exec(src.replace('TAG = "ASH-WAFFENTISCH"', 'TAG = "ASH-SCHWERTTISCH"'))
# Kontrollbild 24.10.: Schwerter lagen auf der Kante (Parierstange senkrecht) -> um die Längsachse (Welt-Y) flach legen, wieder auf die Platte
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(f"{LABEL}_Weapon"):
        o, e = masse(a)
        if e.z > e.x:
            a.add_actor_world_rotation(unreal.Rotator(roll=0, pitch=90, yaw=0), False, False)   # Pitch = um Welt-Y (Roll wäre um X)
            o, e = masse(a)
        a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, MITTE.z + top + e.z - o.z), False, False)
print(f"{TAG} flach gelegt, Karte gespeichert {les.save_current_level()}")
