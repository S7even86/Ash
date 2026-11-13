# ED50: Klang-Abhaengigkeiten der Menueseiten (nur lesen)
import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
op = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)
for n in ["WBP_AshWorlds", "WBP_AshCharacters", "WBP_AshMainMenu", "WBP_AshCoop", "WBP_AshLager", "WBP_AshSaveRow", "WBP_AshMenuItem", "W_LobbyMenu"]:
    base = "/Game/Ash/UI/Lobby/W_LobbyMenu" if n == "W_LobbyMenu" else "/Game/Ash/UI/Menus/" + n
    d = [str(x).rsplit("/", 1)[1] for x in ar.get_dependencies(base, op) if any(k in str(x) for k in ("Sound", "Audio", "WAV", "CUE", "SC_", "SCM"))]
    print("ED50", n, d)
