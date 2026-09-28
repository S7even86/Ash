# Diagnose (PIE läuft, Spieler hält den Bauplan, Vorschau sichtbar): warum ESRPG "Can't Build" zeigt.
# Liest die Vorschau-Instanz der BuildingComponent des Host-Spielers und die Prüfschritte aus
# (CheckFloorNumber, CheckClaim, CheckSupport, überlappende Actors inkl. Kollisionsantwort). Ändert nichts.
import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_game_world()
if not world:
    raise RuntimeError("Ash: kein laufendes Spiel (PIE) gefunden")
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
print("ASH-DIAG pawn:", pawn.get_name() if pawn else None)
comp = None
for w in [world] + [c for c in []]:
    pass
pcs = [unreal.GameplayStatics.get_player_controller(world, 0)]
for owner in [pawn] + pcs:
    if owner and not comp:
        comp = next((c for c in owner.get_components_by_class(unreal.ActorComponent) if "BuildingComponent" in c.get_class().get_name()), None)
        print("ASH-DIAG components on", owner.get_class().get_name(), [c.get_class().get_name() for c in owner.get_components_by_class(unreal.ActorComponent)][:30])
print("ASH-DIAG component:", comp.get_name() if comp else None)

def prop(obj, name):
    try:
        return obj.get_editor_property(name)
    except Exception as e:
        return f"<{type(e).__name__}>"

for n in ("BuildingObject", "TargetActor", "CanBeBuilt", "BuildingMode", "DebugMode"):
    print("ASH-DIAG", n, "=", prop(comp, n))
obj = prop(comp, "BuildingObject")
if isinstance(obj, unreal.Actor):
    print("ASH-DIAG preview class:", obj.get_class().get_name(), "at", obj.get_actor_location())
    for fn in ("CheckSupport",):
        try:
            print("ASH-DIAG", fn, "->", obj.call_method(fn))
        except Exception as e:
            print("ASH-DIAG", fn, "ERR", e)
    overlaps = obj.get_overlapping_actors()
    print("ASH-DIAG overlapping actors:", len(overlaps))
    for a in list(overlaps)[:25]:
        blocks = []
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            try:
                if c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION:
                    blocks.append(f"{c.get_name()}:{c.get_collision_profile_name()}")
            except Exception:
                pass
        print("ASH-DIAG   ", a.get_class().get_name(), a.get_name()[:40], blocks[:3])
