import unreal
t=unreal.load_asset("/Game/Vendor/CGTrader/medieval_clothes/16_DefaultMaterial_BaseColor")
task=unreal.AssetExportTask(); task.object=t; task.filename="H:/ASH/Saved/qa/ui67/cg_basecolor.png"; task.automated=True; task.prompt=False; task.replace_identical=True
unreal.Exporter.run_asset_export_task(task)
m=unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/SK_AshLinen_Pants_MH")
o="bounds %s\n"%m.get_bounds()
# KleidZeilen lesen
lib=unreal.load_object(None,"/Game/Ash/Core/Libraries/BFL_Ash.BFL_Ash") 
open(OUT,"w",encoding="utf-8").write(o)
