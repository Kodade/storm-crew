"""Play the whole street in the open editor, mistakes included. Takes about three minutes. Exits with 1 if anything is wrong. Give it a folder to save pictures there."""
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
json.dumps(dict(pos=[round(L.x),round(L.y),round(L.z)],pitch=round(r.pitch,1),yaw=round(r.yaw,1),look=la.get_actor_label() if la else "",prompt=tx("PromptWidget","PromptText"),says=tx("SpeechWidget","SpeechText"),closed=s.get_editor_property("bClosed"),busy=s.get_editor_property("bBusy"),on=[a.get_actor_label() for a in o if a.get_editor_property("PowerLevel")>.5],all=len(o),job=str(p.get_editor_property("job")).split(".")[-1].split(":")[0],grounds=(lambda g:g.get_actor_label() if g else "")(find("BP_Grounds")[0].get_editor_property("on"))))'''
bad=[]
def want(what,ok,got=""): print("ok  " if ok else "FAIL",what,got,flush=True); bad.append(what) if not ok else None
def state(): return json.loads(ed(ST))
def aim(name,x,y): # stand at x, y and look straight at something, as a player would
    r=ed(f'''t=[a for a in GS.get_all_actors_of_class(W,unreal.GridPart) if a.get_actor_label()=="{name}"][0]; u=t.get_component_by_class(unreal.BoxComponent).get_world_location(); p.set_actor_location(unreal.Vector({x},{y},98),False,True); p.get_editor_property("character_movement").stop_movement_immediately()
await __import__("asyncio").sleep(.15)
e=p.get_component_by_class(unreal.CameraComponent).get_world_location(); GS.get_player_controller(W,0).set_control_rotation(unreal.MathLibrary.find_look_at_rotation(e,u)); await __import__("asyncio").sleep(.25)
"ok"'''); return state() if r=="ok" else {"look":r}
def press(k,name,x,y,hold=.05,wait=1.0): # stand there, look at it, hold a key
    a=aim(name,x,y); want(f"{k} at {name}",a["look"]==name,(a.get("prompt") or a["look"]).replace("\n"," | ")); key(k,hold); time.sleep(wait); return state()
def use(name,x,y,wait=1.0,hold=.05): return press("E",name,x,y,hold,wait)
def test(name,x,y): # what the tester says, and what the dispatcher makes of it
    a=aim(name,x,y); key("T",.05); time.sleep(1.2); s=state(); return ("LIVE" if "LIVE" in s["prompt"] else "dead" if "DEAD" in s["prompt"] else "?"),s
def picture(n):
    if len(sys.argv)>1: ed(f'unreal.SystemLibrary.execute_console_command(W,"Shot showui filename={os.path.abspath(sys.argv[1])}/{n}.png")\n"ok"'); time.sleep(1.2)
def fps(what): print("    ",what,ed("import asyncio,time\nt0=time.time(); n=0\nwhile time.time()-t0<3: await asyncio.sleep(0); n+=1\nstr(round(n/3,1))+' fps at '+str(GS.get_player_controller(W,0).get_viewport_size())"),"(editor)")
SW,PALM,TRAMP,WIRE,GEN,GEN7,GR="THE SWITCH","Palm on the main line","Trampoline on the side line","House 2's wire","House 4's generator","House 7's generator","Your grounds"; F3,F4="Fuse on pole 3","Fuse on pole 4"
atSW,atF3,atF4,atPALM,atTRAMP,atWIRE=(250,150),(5150,150),(7700,150),(3560,680),(8800,60),(2650,-150); atPALMGR,atTRAMPGR=(3300,150),(8340,150)
def has(s,n): return f"House {n:02d}" in " ".join(s["on"])
def street(): # the whole job, mistakes included
    a=state(); want("only the house with the generator is lit",len(a["on"])==1 and has(a,4),a["on"]); want("the controls are on the screen","Walk" in a["prompt"],a["prompt"])
    key("W",1); b=state(); want("W walks forward",b["pos"][0]-a["pos"][0]>150,b["pos"]); key("MouseY",.2,5.0); c=state(); want("mouse up looks up",c["pitch"]>b["pitch"],c["pitch"]); key("MouseX",.2,5.0); d=state(); want("mouse right turns right",d["yaw"]>c["yaw"],d["yaw"]); want("the dispatcher speaks",d["says"].startswith("Dispatch"),d["says"][:50])
    # throw it before fixing anything
    aim(SW,*atSW); key("E",.05); time.sleep(3.1); e=state(); want("the palm trips the switch",not e["closed"] and not e["busy"] and len(e["on"])==1,e["on"]); want("the controls have gone","Walk" not in e["prompt"],e["prompt"])
    # a fuse that is live from below
    t,s=test(F3,*atF3); picture("test-live"); want("the tester says the fuse is live",t=="LIVE",s["prompt"]); time.sleep(1.2); s=state(); want("and the dispatcher suspects a generator","generator" in s["says"],s["says"][:60])
    use(F3,*atF3,.4,1.6); g=aim(F3,*atF3); want("the generator shocks you and the fuse stays blown","new fuse" in g["prompt"],g["pos"]); picture("shock")
    h=use(GEN,5130,-960); want("shutting off the generator darkens its house",not h["on"],h["on"]); t,s=test(F3,*atF3); picture("test-dead"); want("now it tests dead",t=="dead",s["prompt"])
    use(F3,*atF3,.6,1.6); i=aim(F3,*atF3); want("the fuse is in","new fuse" not in i["prompt"],i["prompt"])
    # ground the main line, cut the palm, and forget the grounds
    use(PALM,*atPALM,.3,1.0); i=aim(PALM,*atPALM); want("letting go early leaves the palm up",i["look"]==PALM)
    i=press("G",PALM,*atPALM,wait=1.6); want("the grounds are on",i["grounds"]==PALM,i["grounds"]); want("and cannot go on twice","Ground it" not in i["prompt"],i["prompt"])
    use(PALM,*atPALM,2.4,3.3); i=aim(PALM,*atPALM); want("the palm is down",i["look"]=="",i["look"])
    i=use(SW,*atSW,3.2); want("forgotten grounds trip the switch",not i["closed"] and "grounds" in i["says"],i["says"][:70]); aim(GR,*atPALMGR); picture("grounds")
    i=press("G",GR,*atPALMGR,wait=1.7); want("you have your grounds back",i["grounds"]=="",i["grounds"])
    # new fuse on pole four with the trampoline still up there
    use(F4,*atF4,.6,1.6); use(SW,*atSW,8.5); j=aim(SW,*atSW); want("the switch now offers to open",j["prompt"].endswith("Open the switch"),j["prompt"]); want("the side line blows its fuse again and the rest stays on",j["closed"] and not any(has(j,n) for n in(6,7,8,9,10)) and has(j,1) and has(j,5),len(j["on"])); want("house 2 is still dark",not has(j,2))
    t,s=test(WIRE,*atWIRE); want("the wire tests live",t=="LIVE" and "switch" in s["says"],s["says"][:60]); picture("test-wire")
    press("G",WIRE,*atWIRE,wait=1.6); l=aim(WIRE,*atWIRE); want("grounding a live wire shocks you",l["grounds"]=="" and l["look"]==WIRE); use(WIRE,*atWIRE,.4,2.6); l=aim(WIRE,*atWIRE); want("so does splicing it, and it stays broken",l["look"]==WIRE)
    # open the switch, then fix the rest
    m=use(SW,*atSW,1.5); want("opening the switch darkens the street",not m["on"] and not m["closed"],m["on"])
    use(WIRE,*atWIRE,.6,2.5); m=aim(WIRE,*atWIRE); want("the wire is mended",m["look"]=="",m["look"])
    m=press("G",TRAMP,*atTRAMP,wait=1.6); time.sleep(4.6); m=state(); want("the grounds stall the neighbor's generator","quit" in m["says"] and not has(m,7),m["says"][:60])
    use(TRAMP,*atTRAMP,3.6,2.1); press("G",GR,*atTRAMPGR,wait=1.7); use(F4,*atF4,.6,1.6)
    n=use(SW,*atSW,11); want("everything is lit, the flamingo too",len(n["on"])==n["all"] and not n["busy"],f'{len(n["on"])} of {n["all"]}'); picture("lit"); fps("all lit")
    q=use(SW,*atSW,1.6); want("throwing it again goes dark",not q["on"])
def late(): # skip the grounds, and the neighbor starts a generator while you are still working
    t,s=test(TRAMP,*atTRAMP); want("the side line tests dead",t=="dead",s["prompt"]); time.sleep(4.6); m=state(); want("then house 7 starts its generator",has(m,7) and "generator" in m["says"],m["says"][:60])
    t,s=test(TRAMP,*atTRAMP); want("and the same line is live",t=="LIVE",s["prompt"]); use(TRAMP,*atTRAMP,.4,2.1); m=aim(TRAMP,*atTRAMP); want("it shocks you and the trampoline stays up",m["look"]==TRAMP)
    m=use(GEN7,8470,960); want("you can shut that one off too",not has(m,7),m["on"]); use(TRAMP,*atTRAMP,1.2,2.1); picture("trampoline"); time.sleep(2.4); m=aim(TRAMP,*atTRAMP); want("the trampoline is down",m["look"]=="",m["look"])
if __name__=="__main__":
    if len(sys.argv)>1: os.makedirs(sys.argv[1],exist_ok=True)
    ed(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"poff.py")).read())
    for part in(street,late):
        start()
        try: time.sleep(1); ed('unreal.SystemLibrary.execute_console_command(W,"DisableAllScreenMessages")'); part()
        finally: call("EditorToolset.EditorAppToolset","StopPIE")
        time.sleep(1.5)
    print("all good" if not bad else f"{len(bad)} wrong"); sys.exit(1 if bad else 0)
