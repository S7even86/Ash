import sys, time
sys.path.insert(0, r"G:\Unreal Engine\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex
s = rex.RemoteExecution(); s.start(); time.sleep(3)
for n in s.remote_nodes: print(n)
s.stop()
