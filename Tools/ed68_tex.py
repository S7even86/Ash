import unreal
for n in ["BaseColor"]:
    t=unreal.load_asset("/Game/Vendor/CGTrader/medieval_clothes/16_DefaultMaterial_"+n)
    ta=unreal.AssetExportTask(); ta.object=t; ta.filename="H:/ASH/Saved/qa/ui68/tex_%s.png"%n; ta.automated=True; ta.prompt=False; ta.replace_identical=True
    print(unreal.Exporter.run_asset_export_task(ta))
