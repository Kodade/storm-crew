"""Small client for the Unreal MCP server: ue.py describe TOOLSET... | call TOOLSET TOOL JSON"""
import json, sys, urllib.request
U="http://127.0.0.1:8000/mcp"; H={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}; N=[0]
def rpc(m,p=None,notify=False,timeout=300):
    b={"jsonrpc":"2.0","method":m,"params":p or {}}
    if not notify: N[0]+=1; b["id"]=N[0]
    r=urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),H),timeout=timeout)
    s=r.headers.get("Mcp-Session-Id")
    if s: H["Mcp-Session-Id"]=s
    if notify: return
    if "event-stream" in (r.headers.get("Content-Type") or ""):
        for l in r:
            l=l.decode()
            if l.startswith("data:"):
                d=json.loads(l[5:])
                if d.get("id")==N[0]: return d
    return json.loads(r.read())
def connect():
    i=rpc("initialize",{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"claude","version":"1"}})
    H["MCP-Protocol-Version"]=i["result"]["protocolVersion"]; rpc("notifications/initialized",notify=True)
def tool(name,args): return rpc("tools/call",{"name":name,"arguments":args})
if __name__=="__main__":
    connect()
    if sys.argv[1]=="describe": r=tool("describe_toolsets",{"toolset_names":sys.argv[2:],"include_schemas":False})
    elif sys.argv[1]=="schema": r=tool("describe_tools",{"tool_names":sys.argv[2:]})
    else: r=tool("call_tool",{"toolset_name":sys.argv[2],"tool_name":sys.argv[3],"arguments":json.loads(sys.argv[4] if len(sys.argv)>4 else "{}")})
    for c in r.get("result",{}).get("content",[]) or [r]: print(c.get("text") if c.get("type")=="text" else str(c)[:300])
