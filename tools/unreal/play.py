"""Play the whole street in the open editor, mistakes included. Exits with 1 if anything is wrong. Give it a folder to save pictures there."""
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
ST='''s=find("BP_PowerSwitch")[0]; o=list(s.get_editor_property("power_order")); L=p.get_actor_location(); r=p.get_control_rotation(); la=p.get_editor_property("looked_at")
tx=lambda w,n: str(p.get_editor_property(w).get_editor_property(n).get_text())
json.dumps(dict(pos=[round(L.x),round(L.y),round(L.z)],pitch=round(r.pitch,1),yaw=round(r.yaw,1),look=la.get_actor_label() if la else "",prompt=tx("PromptWidget","PromptText"),says=tx("SpeechWidget","SpeechText"),closed=s.get_editor_property("bClosed"),busy=s.get_editor_property("bBusy"),on=[a.get_actor_label() for a in o if a.get_editor_property("PowerLevel")>.5],all=len(o)))'''
bad=[]
def want(what,ok,got=""): print("ok  " if ok else "FAIL",what,got,flush=True); bad.append(what) if not ok else None
def state(): return json.loads(ed(ST))
def aim(name,x,y): # stand at x, y and look straight at something, as a player would
    r=ed(f'''t=[a for a in GS.get_all_actors_of_class(W,unreal.GridPart) if a.get_actor_label()=="{name}"][0]; u=t.get_component_by_class(unreal.BoxComponent).get_world_location(); p.set_actor_location(unreal.Vector({x},{y},98),False,True); p.get_editor_property("character_movement").stop_movement_immediately()
await __import__("asyncio").sleep(.15)
e=p.get_component_by_class(unreal.CameraComponent).get_world_location(); GS.get_player_controller(W,0).set_control_rotation(unreal.MathLibrary.find_look_at_rotation(e,u)); await __import__("asyncio").sleep(.25)
"ok"'''); return state() if r=="ok" else {"look":r}
def use(name,x,y,wait=1.0):
    a=aim(name,x,y); want(f"can use: {name}",a["look"]==name,a.get("prompt") or a["look"]); key("E",.05); time.sleep(wait); return state()
def picture(n):
    if len(sys.argv)>1: ed(f'unreal.SystemLibrary.execute_console_command(W,"Shot showui filename={os.path.abspath(sys.argv[1])}/{n}.png")\n"ok"'); time.sleep(1.2)
def fps(what): print("    ",what,ed("import asyncio,time\nt0=time.time(); n=0\nwhile time.time()-t0<3: await asyncio.sleep(0); n+=1\nstr(round(n/3,1))+' fps at '+str(GS.get_player_controller(W,0).get_viewport_size())"),"(editor)")
SW,PALM,TRAMP,WIRE,GEN="THE SWITCH","Palm on the main line","Trampoline on the side line","House 2's wire","House 4's generator"; F3,F4="Fuse on pole 3","Fuse on pole 4"
if __name__=="__main__":
    if len(sys.argv)>1: os.makedirs(sys.argv[1],exist_ok=True)
    ed(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"poff.py")).read()); start()
    try:
        time.sleep(1); ed('unreal.SystemLibrary.execute_console_command(W,"DisableAllScreenMessages")'); a=state(); want("only the house with the generator is lit",len(a["on"])==1 and "House 04" in a["on"][0],a["on"]); want("no prompt at the start",a["prompt"]=="",a["prompt"])
        key("W",1); b=state(); want("W walks forward",b["pos"][0]-a["pos"][0]>150,b["pos"]); key("MouseY",.2,5.0); c=state(); want("mouse up looks up",c["pitch"]>b["pitch"],c["pitch"]); key("MouseX",.2,5.0); d=state(); want("mouse right turns right",d["yaw"]>c["yaw"],d["yaw"]); want("the dispatcher speaks",d["says"].startswith("Dispatch"),d["says"][:50])
        # throw it before fixing anything
        aim(SW,250,150); key("E",.05); time.sleep(.9); picture("trip"); time.sleep(2.2); e=state(); want("the palm trips the switch",not e["closed"] and not e["busy"] and len(e["on"])==1,e["on"])
        # touch a fuse while the generator feeds back
        f=use(F3,5150,150,.4); g=aim(F3,5150,150); want("the generator shocks you and the fuse stays blown",g["look"]==F3,f["pos"]); picture("fuse")
        h=use(GEN,5130,-960); want("shutting off the generator darkens its house",not h["on"],h["on"]); use(F3,5150,150); i=aim(F3,5150,150); want("the fuse is in",i["look"]=="",i["look"])
        i=aim(PALM,3560,650); picture("palm"); use(PALM,3560,650,3.6); i=aim(PALM,3560,650); want("the palm is down",i["look"]=="",i["look"])
        # new fuse on pole four with the trampoline still up there
        use(F4,7700,150); use(SW,250,150,8.5); j=aim(SW,250,150); want("the switch now offers to open",j["prompt"].endswith("Open the switch"),j["prompt"]); want("the side line blows its fuse again and the rest stays on",j["closed"] and not any(k in " ".join(j["on"]) for k in("House 06","House 07","House 08","House 09","House 10")) and "House 01 (Ranch)" in j["on"] and "House 05 (Cracker)" in j["on"],len(j["on"])); want("house 2 is still dark","House 02" not in " ".join(j["on"]))
        k=use(WIRE,2650,-150,.4); l=aim(WIRE,2650,-150); want("the live wire shocks you and stays broken",l["look"]==WIRE); picture("wire")
        # open the switch, then fix the rest
        use(SW,250,150,1.5); m=state(); want("opening the switch darkens the street",not m["on"] and not m["closed"],m["on"])
        use(WIRE,2650,-150,1.6); aim(TRAMP,8800,60); picture("trampoline"); use(TRAMP,8800,60,1.0); picture("trampoline-down"); time.sleep(2.6); use(F4,7700,150)
        use(SW,250,150,11); n=state(); want("everything is lit, the flamingo too",len(n["on"])==n["all"] and not n["busy"],f'{len(n["on"])} of {n["all"]}'); picture("lit"); fps("all lit")
        use(SW,250,150,1.6); q=state(); want("throwing it again goes dark",not q["on"]); use(SW,250,150,11); q=state(); want("and again lights it",len(q["on"])==q["all"])
    finally: call("EditorToolset.EditorAppToolset","StopPIE")
    print("all good" if not bad else f"{len(bad)} wrong"); sys.exit(1 if bad else 0)
