"""Play the street in the open editor: walk, look, throw the switch twice. Exits with 1 if anything is wrong."""
import sys,json,time,os,glob
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); import ue
ue.connect()
def call(ts,t,a=None):
    r=ue.tool("call_tool",{"toolset_name":ts,"tool_name":t,"arguments":a or {}}); c=r.get("result",{}).get("content",[{}])[0].get("text",str(r)); return c
def ed(code):
    c=call("editor_toolset.toolsets.python_scripting.PythonScriptingTools","execute_python",{"script":{"content":PRE+code,"language":"Python"}})
    try: return json.loads(c)["returnValue"]
    except Exception: return "ERR "+c[:900]
PRE='''import json
W=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); GS=unreal.GameplayStatics
def find(n): return [a for a in GS.get_all_actors_of_class(W,unreal.Actor) if n in a.get_class().get_name()] if W else []
p=GS.get_player_pawn(W,0) if W else None
'''
def key(k,d=0,v=1.0): return call("InputToolset.InputToolset","ApplyInput",{"request":{"entries":[{"key":{"keyName":k},"value":{"x":v,"y":0,"z":0}}],"durationSeconds":d}})
def start(): return call('EditorToolset.EditorAppToolset','StartPIE',{'options':{'playMode':'PlayMode_InEditorFloating','bSimulate':False,'warmupSeconds':2}})
def shot(n): ed(f'unreal.SystemLibrary.execute_console_command(W,"Shot showui filename={n}")\n"ok"'); time.sleep(1)
ST='''s=find("BP_PowerSwitch")[0]; o=list(s.get_editor_property("PowerOrder")); c=p.get_component_by_class(unreal.CameraComponent); L=p.get_actor_location(); r=p.get_control_rotation()
pr=p.get_editor_property("Prompt"); la=p.get_editor_property("LookedAt")
json.dumps(dict(t=round(GS.get_time_seconds(W),2),pos=[round(L.x),round(L.y),round(L.z)],pitch=round(r.pitch,1),yaw=round(r.yaw,1),look=bool(la),prompt=str(pr.get_visibility()) if pr else None,closed=s.get_editor_property("bClosed"),busy=s.get_editor_property("bBusy"),on=[round(a.get_editor_property("PowerLevel"),1) for a in o]))'''
bad=[]
def want(what,ok,got=""): print("ok  " if ok else "FAIL",what,got); bad.append(what) if not ok else None
def state(): return json.loads(ed(ST))
def stand(x,y,pitch,yaw): ed(f'p.set_actor_location(unreal.Vector({x},{y},95),False,True); GS.get_player_controller(W,0).set_control_rotation(unreal.Rotator(0,{pitch},{yaw}))\n"ok"'); time.sleep(.6)
if __name__=="__main__":
    ed(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"poff.py")).read()); start()
    try:
        a=state(); want("the street starts dark",not any(a["on"]) and not a["closed"]); key("W",2); b=state(); want("W walks forward",b["pos"][0]-a["pos"][0]>300,b["pos"])
        key("MouseY",.2,5.0); c=state(); want("mouse up looks up",c["pitch"]>b["pitch"],c["pitch"]); key("MouseX",.2,5.0); d=state(); want("mouse right turns right",d["yaw"]>c["yaw"],d["yaw"]); want("no prompt away from the switch",not d["look"])
        stand(250,150,-8,68); e=state(); want("prompt at the switch",e["look"] and "INVISIBLE" in e["prompt"]); key("E",.05); time.sleep(3); f=state(); n=sum(v>0 for v in f["on"]); want("lights are part way back after 3 s",f["closed"] and 0<n<len(f["on"]),n)
        key("E",.05); time.sleep(8); g=state(); want("pressing E while busy does nothing, and everything ends up lit",g["closed"] and all(v>=.99 for v in g["on"]) and not g["busy"],g["on"])
        key("E",.05); time.sleep(1.5); h=state(); want("second throw goes dark",not h["closed"] and not any(h["on"]))
        key("E",.05); time.sleep(12); i=state(); want("third throw lights it again",all(v>=.99 for v in i["on"]),i["on"])
        fps=ed("import asyncio,time\nt0=time.time(); n=0\nwhile time.time()-t0<4: await asyncio.sleep(0); n+=1\nstr(round(n/4,1))+' fps at '+str(GS.get_player_controller(W,0).get_viewport_size())"); print("    ",fps,"(editor)")
    finally: call("EditorToolset.EditorAppToolset","StopPIE")
    sys.exit(1 if bad else 0)
