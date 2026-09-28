# Verwirft ungespeicherte Änderungen an ESRPG-Assets, die nur durch Lesen (Blueprint-DSL) als "dirty" markiert wurden.
# Wirkung wie "Don't Save" beim Schließen, ohne Neustart. Nie nach echten ESRPG-Änderungen ausführen, die bleiben sollen.
import unreal
ELS = unreal.EditorLoadingAndSavingUtils
d = [p for p in ELS.get_dirty_content_packages() if p.get_name().startswith("/Game/EasySurvivalRPG/")]
print("ASH-DISCARD", [p.get_name() for p in d], ELS.reload_packages(d, unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE) if d else "none")
print("ASH-DISCARD dirty now:", [p.get_name() for p in list(ELS.get_dirty_content_packages()) + list(ELS.get_dirty_map_packages())])
