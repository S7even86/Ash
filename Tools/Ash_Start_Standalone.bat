@echo off
rem Startet Ash wie das fertige Spiel: Standardkarte L_AshStart -> Startbild -> Hauptmenue (Doppelklick).
rem Der Editor-Knopf "Als Standalone Game starten" nimmt dagegen die im Editor offene Karte (z. B. L_AshTests) und springt direkt ins Spiel.
start "" "G:\Unreal Engine\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "H:\ASH\Ash.uproject" -game -windowed -ResX=1280 -ResY=720 -nosplash
