"""Stellt Play-In-Editor auf 2 Spieler mit Listen Server.
Hinweis: ULevelEditorPlaySettings ist nicht in Python verfügbar; die Einstellung wird deshalb über das
MCP-Werkzeug ConfigSettingsToolset gesetzt (Editor / LevelEditor / PlayIn). Dieses Skript prüft nur den
gespeicherten Zustand in der Editor-Konfigurationsdatei und meldet ihn."""
import configparser, os, unreal
ini = os.path.join(unreal.Paths.project_saved_dir(), "Config", "WindowsEditor", "EditorPerProjectUserSettings.ini")
cfg = configparser.ConfigParser(strict=False, interpolation=None)
cfg.read(ini)
sec = "/Script/UnrealEd.LevelEditorPlaySettings"
if cfg.has_section(sec):
    print("ASH-PIE clients=", cfg.get(sec, "PlayNumberOfClients", fallback="?"),
          "netmode=", cfg.get(sec, "PlayNetMode", fallback="?"),
          "one_process=", cfg.get(sec, "RunUnderOneProcess", fallback="?"))
else:
    print("ASH-PIE Abschnitt fehlt in", ini)
