"""Unterwasser-Aussehen je Wassertyp (05.10.): Farbe (0..1), Sichtweite in m, Abdunkeln je Meter Tauchtiefe.
Die Werkzeuge (setup_water_test.py, build_water_volumes.py) schreiben diese Werte beim Setzen in die Wasserfläche
(BP_AshWaterVolume: UnderwaterTint, UnderwaterVisibility, UnderwaterDarkPerMeter). Je Fläche im Editor überschreibbar."""
UNDERWATER = {
    "Fluss": ((0.30, 0.55, 0.45), 12.0, 0.06),     # klar, grünlich
    "Teich": ((0.25, 0.42, 0.22), 5.0, 0.12),      # trüb, grün
    "See": ((0.16, 0.40, 0.55), 15.0, 0.05),       # blau
    "Meer": ((0.05, 0.25, 0.50), 25.0, 0.04),      # tiefblau, weite Sicht
    "Sumpf": ((0.30, 0.24, 0.10), 2.5, 0.20),      # braun, fast blind
}
# Strömung (29.10.): Anteil der Schwimm-Eingabe flussabwärts (BP_AshWaterVolume.FlowInput); fehlt der Typ = stehendes Wasser
FLOW = {"Fluss": 0.35}


def apply(actor, water_type):
    """Setzt Wassertyp und das passende Unterwasser-Aussehen an einer BP_AshWaterVolume-Instanz."""
    import unreal
    tint, vis, dark = UNDERWATER.get(water_type, UNDERWATER["Fluss"])
    actor.set_editor_property("WaterType", water_type)
    actor.set_editor_property("UnderwaterTint", unreal.LinearColor(tint[0], tint[1], tint[2], 1.0))
    actor.set_editor_property("UnderwaterVisibility", vis)
    actor.set_editor_property("UnderwaterDarkPerMeter", dark)
    actor.set_editor_property("FlowInput", FLOW.get(water_type, 0.0))
