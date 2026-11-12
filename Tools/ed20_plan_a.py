import json
PY = """
for nm, akt in (('SPIELER', [pawn]), ('VORSCHAU', [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'CharacterView' in a.get_class().get_name()])):
    for a in akt:
        for c in a.get_components_by_class(unreal.MeshComponent):
            if not (isinstance(c, unreal.GroomComponent) or c.get_name() in ('Head','Mesh','BodyMesh','Face','Torso')): continue
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if not m: continue
                z = nm + ' ' + c.get_name() + ' ' + type(c).__name__ + ' m' + str(i) + ' ' + m.get_name() + ' ' + type(m).__name__
                for p in ('hairMelanin','hairRedness','hairDye','RegionMelanin','Melanin','Redness','skinMelanin','Skin Melanin'):
                    try: z += ' ' + p + '=' + str(m.get_scalar_parameter_value(p))
                    except Exception: pass
                try: z += ' parent=' + m.get_editor_property('parent').get_name()
                except Exception: pass
                print(z)
"""
json.dump({"schritte":[{"op":"wait","s":3},{"op":"taste","key":"Tab"},{"op":"wait","s":6},{"op":"py","code":PY},{"op":"ende"}]}, open("H:/ASH/Saved/qa/hm/plan_ed19.json","w"))
