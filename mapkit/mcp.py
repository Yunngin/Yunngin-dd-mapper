# drives the MCP server over stdio
import subprocess,json,sys,os
from lib import PCK,BIN,T
class S:
    def __init__(s,lib,out):
        s.p=subprocess.Popen([BIN+'/dd-mcp','--library',lib,'--packs',PCK,'--output',out],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(T+'/mcp.err','w'),text=True); s.n=0
        s.call('initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'t','version':'1'}}); s.send({'jsonrpc':'2.0','method':'notifications/initialized'})
    def send(s,m): s.p.stdin.write(json.dumps(m)+'\n'); s.p.stdin.flush()
    def call(s,m,p):
        s.n+=1; s.send({'jsonrpc':'2.0','id':s.n,'method':m,'params':p})
        while 1:
            r=json.loads(s.p.stdout.readline())
            if r.get('id')==s.n: return r
    def t(s,name,**a):
        r=s.call('tools/call',{'name':name,'arguments':a}); r=r.get('result',r)
        return ('ERR ' if r.get('isError') else '')+' '.join(c.get('text','<img>') for c in r.get('content',[{'text':str(r)}]))
