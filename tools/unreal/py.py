"""Run a Python file inside the open editor: py.py FILE"""
import sys, json
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ue
ue.connect()
r=ue.tool("call_tool",{"toolset_name":"editor_toolset.toolsets.python_scripting.PythonScriptingTools","tool_name":"execute_python","arguments":{"script":{"content":open(sys.argv[1]).read(),"language":"Python"}}})
for c in r.get("result",{}).get("content",[]) or [r]: print(str(c.get("text",c)).replace("\\n","\n"))
