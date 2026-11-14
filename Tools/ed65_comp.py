import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for p in ARGS:
    bp = unreal.load_asset(p); BT.compile_blueprint(bp); o += "compiled %s\n" % p
open(OUT,"w").write(o); print(o)
