# Warnungen beim Play-Start (01.11., Liste Bugs): Zwei Listen werden gelesen, bevor sie gefüllt sind. Passende Startwerte, das Verhalten bleibt gleich,
# weil ein Lesen außerhalb der Liste bisher dieselben Werte lieferte.
#   AC_AshFigur.LetzteKodierung: Abgleich vergleicht alle 0,5 s mit vier Einträgen -> vier Nullen.
#   AC_AshHolster.ZeigeSock: TeilZeigen liest den Eintrag des Platzes (select wertet beide Seiten aus) -> vier leere Texte, einer je Teil.
# Wiederholbar. Aufruf: ue_remote.py "G:/Game/Tools/fix_warnungen_start.py" --project Ash --timeout 120   (Editor offen, kein Play)
import unreal

TAG = "ASH-WARNSTART"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
for pfad, var, wert in (("/Game/Ash/Characters/Player/Figur/AC_AshFigur", "LetzteKodierung", [0, 0, 0, 0]),
                        ("/Game/Ash/Systems/Combat/AC_AshHolster", "ZeigeSock", ["", "", "", ""])):
    bp = unreal.load_asset(pfad)
    unreal.get_default_object(bp.generated_class()).set_editor_property(var, wert)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    ok = unreal.EditorAssetLibrary.save_asset(pfad, only_if_is_dirty=False)
    print(f"{TAG} {pfad.split('/')[-1]}.{var} = {list(unreal.get_default_object(bp.generated_class()).get_editor_property(var))}, gespeichert {ok}")
    if not ok:
        raise RuntimeError(f"{TAG}: {pfad} nicht gespeichert")
print(f"{TAG} FERTIG")
