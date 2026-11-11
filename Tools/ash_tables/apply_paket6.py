# Spielt die Ash-Zeilen für Paket 6 in ESRPG-Tabellen ein: Status-Effekte "Unterkühlt", "Frierend", "Erschöpft";
# das Bett (DT_BuildingObjects, Zeile Building_Bed) bekommt die Klasse BP_AshBed (Schlafen überspringt die Nacht).
# Aufruf im laufenden Editor: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_paket6.py
# Vorher Tools/archiv-altes-ash/setup_paket6.py (legt die Effekt-Klasse BP_AshStatusEffect_Cold an).
#
# Über CSV, nicht über die MCP-DataTableTools (die überschreiben bei Tabellen mit Spalte "Name" alle Anzeigenamen).
# Vor dem Speichern wird geprüft, dass jede bestehende Zeile unverändert ist; sonst wird die Tabelle von der Platte neu
# geladen und abgebrochen. Wiederholbar: vorhandene Ash-Zeilen werden ersetzt. Änderungen -> docs/esrpg-changes.md.
#
# Wie ESRPG die Spalten liest (docs/reference/esrpg-intern.md §2): Duration 0 = bis zum Entfernen; Handle muss auf die
# eigene Zeile zeigen; Tempo kommt aus der Effekt-Klasse, Schaden aus EffectAttributesMapped, Kennwerte der Figur aus
# CharacterAttributes (nur absolute Werte).
import csv
import io
import unreal

P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
LIB = unreal.DataTableFunctionLibrary
EFFECTS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StatusEffects.DT_StatusEffects'"
COLD_CLASS = "/Script/Engine.BlueprintGeneratedClass'/Game/Ash/Systems/Survival/BP_AshStatusEffect_Cold.BP_AshStatusEffect_Cold_C'"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-P6: Play-Sitzung läuft – erst beenden")
BED_CLASS = "/Script/Engine.BlueprintGeneratedClass'/Game/Ash/Items/BP_AshBed.BP_AshBed_C'"
for needed in ("/Game/Ash/Systems/Survival/BP_AshStatusEffect_Cold", "/Game/Ash/Items/BP_AshBed"):
    if not unreal.EditorAssetLibrary.does_asset_exist(needed):
        raise RuntimeError(f"ASH-P6: {needed} fehlt – erst Tools/archiv-altes-ash/setup_paket6.py")


def text(key, value):
    value = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'NSLOCTEXT("AshEffects", "{key}", "{value}")'


def icon(name):
    return f"/Script/Engine.Texture2D'/Game/EasySurvivalRPG/Textures/Icons/{name}.{name}'"


class Table:
    def __init__(self, name):
        self.name = name
        self.dt = unreal.load_asset(P + name)
        src = LIB.export_data_table_to_csv_string(self.dt)
        self.header = next(csv.reader(io.StringIO(src)))
        self.before = {r["---"]: r for r in csv.DictReader(io.StringIO(src))}
        self.rows = {k: dict(v) for k, v in self.before.items()}
        self.touched = set()

    def upsert(self, row_name, values):
        base = self.rows.get(row_name) or {h: "" for h in self.header}
        base.update(values)
        base["---"] = row_name
        self.rows[row_name] = base
        self.touched.add(row_name)

    def commit(self):
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=self.header, lineterminator="\n")
        w.writeheader()
        w.writerows(self.rows.values())
        if not LIB.fill_data_table_from_csv_string(self.dt, buf.getvalue()):
            self.revert("Import fehlgeschlagen")
        after = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(self.dt)))}
        changed = [k for k, v in self.before.items() if k not in self.touched and after.get(k) != v]
        missing = [k for k in self.touched if k not in after]
        if changed or missing or len(after) != len(self.rows):
            self.revert(f"Prüfung fehlgeschlagen: veränderte Altzeilen {changed[:5]}, fehlend {missing}")
        self.dt.modify()
        unreal.EditorAssetLibrary.save_loaded_asset(self.dt, only_if_is_dirty=False)
        new = len([k for k in self.touched if k not in self.before])
        print(f"ASH {self.name}: {len(self.before)} -> {len(after)} Zeilen ({new} neu, {len(self.touched) - new} ersetzt), "
              f"alle {len(self.before) - len(self.touched & set(self.before))} übrigen Zeilen unverändert, gespeichert")
        return after

    def revert(self, why):
        unreal.EditorLoadingAndSavingUtils.reload_packages([self.dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
        raise RuntimeError(f"ASH {self.name}: {why} – Tabelle von der Platte neu geladen, nichts gespeichert")


def effect(tpl, row, name_de, desc_de, icon_name, **columns):
    """Neue Effekt-Zeile als Kopie einer ESRPG-Vorlagezeile; Dauer 0 = bis AC_AshTemperature/AC_AshFatigue sie entfernt."""
    values = dict(effects.before[tpl])
    values.update({
        "Handle": f'(DataTable="{EFFECTS_REF}",RowName="{row}")', "EffectID": "None",
        "Name": text(f"{row}.Name", name_de), "Description": text(f"{row}.Desc", desc_de), "Icon": icon(icon_name),
        "IsPositiveEffect": "False", "Duration": "0.000000", "MaxStack": "1",
        "EffectAttributes": "", "EffectAttributesMapped": "()", "CharacterAttributes": "", "CharacterAttributesMapped": "()",
    })
    values.update(columns)
    effects.upsert(row, values)


effects = Table("DT_StatusEffects")
# Symbole sind Platzhalter aus ESRPG (eigene Symbole: offene Liste Paket 5)
effect("Effect_Trapped", "Ash_Cold", "Unterkühlt",
       "Dir ist kalt: Du kommst nur noch langsam voran. Wärme dich am Feuer, zieh dich wärmer an oder geh unter ein Dach.",
       "T_Icon_Water", EffectClass=COLD_CLASS)
effect("Effect_Bleeding", "Ash_Freezing", "Frierend",
       "Du erfrierst: Du verlierst 1 Leben pro Sekunde, bis dir wieder wärmer ist.",
       "T_Icon_Hotbar_Health",
       EffectAttributesMapped='(("DamagePerSecond", (GameplayTag=(TagName="EasyRPG.Attributes.StatusEffect.Damage.ValuePerSecond"),Value=1.000000)))')
effect("Effect_Cabbage", "Ash_Exhausted", "Erschöpft",
       "Du bist übermüdet: 30 Ausdauer weniger, bis du geschlafen hast.",
       "T_Icon_Bed",
       CharacterAttributes='((GameplayTag=(TagName="EasyRPG.Attributes.Base.MaxEnergy"),Value=-30.000000))')
after = effects.commit()
for row in ("Ash_Cold", "Ash_Freezing", "Ash_Exhausted"):
    r = after[row]
    print(f"ASH   {row}: Klasse {r['EffectClass'].split('.')[-1]} Dauer {r['Duration']} Effekt {r['EffectAttributesMapped'][:70]} Figur {r['CharacterAttributes'][:70]}")

# Bett: nur die Klasse tauschen (BP_AshBed ist ein Kind von BP_Building_Bed; alles andere bleibt)
buildings = Table("DT_BuildingObjects")
bed = dict(buildings.before["Building_Bed"])
print("ASH   Building_Bed Klasse vorher:", bed["Class"].split(".")[-1])
bed["Class"] = BED_CLASS
buildings.upsert("Building_Bed", bed)
print("ASH   Building_Bed Klasse jetzt:", buildings.commit()["Building_Bed"]["Class"].split(".")[-1])
