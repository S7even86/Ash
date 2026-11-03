# Paket 7b Task 4 (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md): Werte der Banditen.
#   /Game/Ash/Characters/Enemies/DT_AshEnemyAttributes  eigene Attribut-Vorlagen (Struktur ESRPG STR_AttributesPreset, Werte wie
#     ESRPG Character_Base, aber Leben laut Plan Task 7: Bandit 120, Anführer 250) – ESRPG-Tabelle bleibt unverändert.
#   BP_AshEnemy_Bandit_Base: AshAttributesRow = Ash_Bandit, keine Zufalls-Rüstung/-Meshes (Jess ist unsichtbar; Rüstung würde
#     als Beute fallen), Rüstung fällt nicht und zählt nicht (UseEquipmentAttributes aus – Werte kommen nur aus der Tabelle).
# AC_AshBandit.ApplyStats setzt die Vorlage im Spiel (Tools/add_bandit.mjs). Mehrfach ausführbar.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_bandits.py --timeout 300   (kein Play)
import json
import re
import unreal

TAG = "ASH-BANDITSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
EN = "/Game/Ash/Characters/Enemies"
DT = f"{EN}/DT_AshEnemyAttributes"
ESRPG_DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_AttributesPresets")
# Schaden = Grundschaden der Zeile + Waffe (Schwert 18; Bogen schwankt mit der Spannzeit, gemessen 19–44), ESRPG-Streuung ±20 % (gemessen 03.10.)
# Handtest 04.10. („Stufe 1 ohne Rüstung zu hart“, „bekomme sie nicht tot“): Nahkämpfer 30 -> ca. 18 je Treffer (Spieler 100
# Leben = 6 Treffer), Anführer 40 -> ca. 25; Leben 120 -> 90 (4 Schwerthiebe des Spielers à ca. 23), Bogen 70, Anführer 250 -> 180
exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
# Kapitel 8: Leben und Grundschaden je Zeile stehen in ash_schaden.csv (Bereich gegner, Ziel Ash_*); Werte dort mit Begründung
ROWS = {z: {"MaxHealth": int(w["MaxHealth"]), "Damage": int(w["Damage"])} for z, w in schaden_bereich("gegner").items() if z.startswith("Ash_")}
# Übungs-Angreifer Ash_BanditTraining auf L_AshTests (Handtest 04.10.: b5/t1–t4 allein nicht testbar): Schwert 18 + Grundschaden -14 = ca. 4
# Ash_Wolf (Paket 7d, Plan 2026-10-10): Biss-Schaden kommt aus AC_AshWolf.BiteDamage, nicht von hier

dt = unreal.load_asset(DT)
if not dt:
    f = unreal.DataTableFactory()
    f.set_editor_property("struct", ESRPG_DT.get_editor_property("row_struct"))
    dt = unreal.AssetToolsHelpers.get_asset_tools().create_asset("DT_AshEnemyAttributes", EN, unreal.DataTable, f)
    print(TAG, "Tabelle angelegt", DT)
base_row = [r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(ESRPG_DT)) if r["Name"] == "Character_Base"][0]
rows = []
for name, vals in ROWS.items():
    r = json.loads(json.dumps(base_row))
    r["Name"] = name
    r["PresetHandle"] = {"DataTable": dt.get_path_name(), "RowName": name}
    for k, v in vals.items():
        r["InitialAttributesMapped"][k]["Value"] = v
    rows.append(r)
# Kapitel 8 (03.11.): Fill leert die Tabelle – übrige Zeilen (Tiere Ash_<Tier> aus create_tiere.py) unverändert mitschreiben
rows += [r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt)) if r["Name"] not in ROWS]
print(TAG, "Tabelle gefüllt", unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(rows)),
      unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))
dt.modify()
eal.save_loaded_asset(dt, only_if_is_dirty=False)

bp = unreal.load_asset(f"{EN}/BP_AshEnemy_Bandit_Base")
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("AshAttributesRow", unreal.DataTableRowHandle(data_table=dt, row_name="Ash_Bandit"))
cdo.set_editor_property("AlarmRadius", 3000.0)   # Task 6: Lager-Alarm 30 m (ESRPG 5 m)
cdo.set_editor_property("AshCanCharge", False)
cdo.set_editor_property("AshSpread", True)        # Task 4c: Nahkämpfer verteilen sich ums Ziel (Bogenschütze: aus)
cdo.set_editor_property("MeleeDistance", 260.0)   # Task 4c: ESRPG-Baum wartet innerhalb 2,6 m, Ring-Plätze (1,3 m) übernehmen dort allein (160 pendelte)
# DropWeaponItemOnDeath (Handtest S7even 10.10.): sonst fällt die Waffe aus der Hand UND kommt aus der Beuteliste -> doppelt;
# Waffen kommen nur (beschädigt) aus der Beuteliste je Rolle (Paket 7c)
for k in ("RandomizeEquipment", "DropEquipmentItemsOnDeath", "DropWeaponItemOnDeath", "RandomizeMeshes", "UseEquipmentAttributes"):
    cdo.set_editor_property(k, False)
# Handtest 04.10. („Ausweichen kaum möglich, Animation kommt zu schnell“): ESRPG-Schwertschlag trifft 0,28 s nach Beginn
# (A_Jess_Combat_OH_A1, Notify TraceDamage) -> eigene Zeile mit Tempo 0,55 (Treffer nach ca. 0,5 s, längeres Ausholen) und
# weicherem Einblenden. Tempo steht in der Zeile, die ESRPG per Multicast abspielt -> in allen Fenstern gleich.
ADT = f"{EN}/DT_AshAnimations_Bandit"
src_anims = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Animations_Player")
adt = unreal.load_asset(ADT)
if not adt:
    f = unreal.DataTableFactory()
    f.set_editor_property("struct", src_anims.get_editor_property("row_struct"))
    adt = unreal.AssetToolsHelpers.get_asset_tools().create_asset("DT_AshAnimations_Bandit", EN, unreal.DataTable, f)
arow = [r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(src_anims)) if r["Name"] == "Attack_Sword_A1"][0]
arow["Name"] = "Ash_Bandit_Attack_Sword"
arow["AnimationToPlay"]["InPlayRate"] = 0.55
arow["AnimationToPlay"]["BlendInTime"] = 0.3
print(TAG, "Schlag-Tabelle", unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(adt, json.dumps([arow])))
adt.modify()
eal.save_loaded_asset(adt, only_if_is_dirty=False)
def slow_attack(o):
    # Schwert-Eintrag (E_Stance SWORD) der Map auf die eigene Zeile; die Rollen-Kinder haben die Map als eigenen Wert
    # gespeichert und erben eine Änderung der Grundfigur nicht (04.10. gemessen) -> an jeder Klasse setzen
    fa = o.get_editor_property("FirstAttackAnims")
    for k in list(fa.keys()):
        if str(fa[k].row_name) in ("Attack_Sword_A1", "Ash_Bandit_Attack_Sword"):
            fa[k] = unreal.DataTableRowHandle(data_table=adt, row_name="Ash_Bandit_Attack_Sword")
    o.set_editor_property("FirstAttackAnims", fa)


slow_attack(cdo)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print(TAG, "Grundfigur gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
cdo = unreal.get_default_object(bp.generated_class())
print(TAG, "Werte", cdo.get_editor_property("AshAttributesRow").row_name, {k: cdo.get_editor_property(k) for k in ("RandomizeEquipment", "DropEquipmentItemsOnDeath", "RandomizeMeshes", "UseEquipmentAttributes")})
# Rollen (Task 4b): Modell (Bildvergleich an S7even, Vorgabe bis zur Antwort), feste Waffe statt Zufall, Werte-Zeile.
# Bogenschütze: hält 10–20 m (ESRPG-Bogenbaum: weicht unter ThreatDistance + 100 zurück, rennt über RangeDistance heran).
FP = "/Game/Vendor/Fantasy_Pack/Characters"
ITEMS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
ROLES = {
    "Melee": {"mesh": f"{FP}/Warrior/Mesh/SK_Warrior", "weapon": "Weapon_Sword", "row": "Ash_Bandit", "loot": "Ash_Bandit_Melee"},
    "Archer": {"mesh": f"{FP}/Fantasy_Barbarian/Mesh/SK_Fantasy_Barbarian_Full", "weapon": "Weapon_Bow", "row": "Ash_BanditArcher", "loot": "Ash_Bandit_Archer", "AshAimArrows": True,
               "RangeDistance": 2000.0, "ThreatDistance": 900.0, "AshSpread": False},
    "Leader": {"mesh": f"{FP}/RPG_Knight/Mesh/SK_Knight_Full", "weapon": "Weapon_Sword", "row": "Ash_BanditLeader", "loot": "Ash_Bandit_Leader", "AshCanCharge": True},   # Axt: ca. 65 je Treffer (03.10.) – Schwert + Grundschaden 20 = ca. 40
}
for role, v in ROLES.items():
    rbp = unreal.load_asset(f"{EN}/BP_AshEnemy_Bandit_{role}")
    rc = unreal.get_default_object(rbp.generated_class())
    rc.set_editor_property("AshBanditMeshAsset", unreal.load_asset(v["mesh"]))
    rc.set_editor_property("AshAttributesRow", unreal.DataTableRowHandle(data_table=dt, row_name=v["row"]))
    rc.set_editor_property("RandomizeWeapon", False)
    # Paket 7c Task 6: Beute je Rolle (DT_LootLists aus ash_loot_slice.csv: Münzen, beschädigte Waffen, Pfeile)
    rc.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"), row_name=v["loot"]))
    slow_attack(rc)
    w = rc.get_editor_property("WeaponItem")
    w.import_text(re.sub(r'RowName="[^"]*"', f'RowName="{v["weapon"]}"', w.export_text(), count=1))
    rc.set_editor_property("WeaponItem", w)
    for k in ("RangeDistance", "ThreatDistance", "AshCanCharge", "AshSpread", "AshAimArrows"):
        if k in v:
            rc.set_editor_property(k, v[k])
    unreal.BlueprintEditorLibrary.compile_blueprint(rbp)
    rbp.modify()
    eal.save_loaded_asset(rbp, only_if_is_dirty=False)
    rc = unreal.get_default_object(rbp.generated_class())
    print(TAG, role, rc.get_editor_property("AshBanditMeshAsset").get_name(), rc.get_editor_property("AshAttributesRow").row_name,
          "Waffe", rc.get_editor_property("WeaponItem").export_text().split("RowName=")[1].split(")")[0],
          "Schlag", [str(v.row_name) for v in rc.get_editor_property("FirstAttackAnims").values() if "Sword" in str(v.row_name)],
          "Abstände", rc.get_editor_property("RangeDistance"), rc.get_editor_property("ThreatDistance"))
# Bauteil-Standardwerte (Task 4d): Treffer-Reaktion höchstens alle 2,5 s wie beim Spieler (Tutorial-Abgleich, Stunlock)
ab = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshBandit")
acdo = unreal.get_default_object(ab.generated_class())
acdo.set_editor_property("HitReactCooldown", 2.5)
acdo.set_editor_property("LastHitReact", -100.0)
acdo.set_editor_property("RepoEnd", -100.0)
acdo.set_editor_property("FleeBelowHealth", schaden("AC_AshBandit", "FleeBelowHealth"))   # Plan Task 7: FleeBelowHealth 0.25
acdo.set_editor_property("FleeDistance", 2500.0)    # Plan 7b Task 5: Fluchtweite 25 m
acdo.set_editor_property("AttackPause", 3.0)        # Handtest 04.10.: nach jedem Schlagbeginn 3 s kein neuer Schlag (Schlag dauert ca. 2,9 s, keine Kombo)
# Ansturm (Task 6, Anführer): 6–12 m, alle 8 s, 0,6 s Ausholen (Ausweich-Fenster), Tempo 1100, Schaden 40 (Plan Task 7 LeaderDamage)
for k, v in {"ChargeMinDist": 600.0, "ChargeMaxDist": 1200.0, "ChargeCooldown": 8.0, "ChargeWindup": 0.6, "ChargeSpeed": 1100.0,
             "ChargeDamage": schaden("AC_AshBandit", "ChargeDamage"), "LastCharge": -100.0}.items():   # Handtest 04.10.: Ansturm 40 -> 30
    acdo.set_editor_property(k, v)
unreal.BlueprintEditorLibrary.compile_blueprint(ab)
print(TAG, "AC_AshBandit Abklingzeit", unreal.get_default_object(ab.generated_class()).get_editor_property("HitReactCooldown"))
for p in ["/Game/Ash/Systems/Combat/AC_AshBandit", "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base"]:   # Spielerfigur nicht: das Skript ändert sie nicht (Review 7e – sonst würden fremde Änderungen mitgespeichert)
    a = unreal.load_asset(p)
    a.modify()
    print(TAG, "gespeichert", p.split("/")[-1], eal.save_loaded_asset(a, only_if_is_dirty=False))
