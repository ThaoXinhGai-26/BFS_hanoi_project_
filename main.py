
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from pathlib import Path
from collections import deque
import json, random, csv

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data"; STATIC=ROOT/"static"
def load(p):
    with open(p,encoding="utf-8") as f: return json.load(f)
def neighbors(cell,grid):
    r,c=cell
    for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        nr,nc=r+dr,c+dc
        if 0<=nr<len(grid) and 0<=nc<len(grid[0]) and grid[nr][nc]==0: yield (nr,nc)
def bfs_maze(grid,start,goal):
    s,g=tuple(start),tuple(goal); q=deque([s]); parent={s:None}; visited=[]
    while q:
        u=q.popleft(); visited.append(list(u))
        if u==g: break
        for v in neighbors(u,grid):
            if v not in parent: parent[v]=u; q.append(v)
    path=[]
    if g in parent:
        cur=g
        while cur is not None: path.append(list(cur)); cur=parent[cur]
        path.reverse()
    return {"found":bool(path),"path":path,"visited":visited,"path_length":max(0,len(path)-1),"visited_count":len(visited)}
def bfs_graph(graph,start,goal):
    adj={n["id"]:[] for n in graph["nodes"]}; lights={}
    for e in graph["edges"]:
        adj[e["from"]].append(e["to"]); adj[e["to"]].append(e["from"])
        lights[frozenset((e["from"],e["to"]))]=e.get("traffic_light",False)
    q=deque([start]); parent={start:None}; visited=[]
    while q:
        u=q.popleft(); visited.append(u)
        if u==goal: break
        for v in adj.get(u,[]):
            if v not in parent: parent[v]=u; q.append(v)
    path=[]
    if goal in parent:
        cur=goal
        while cur is not None: path.append(cur); cur=parent[cur]
        path.reverse()
    red=[ [a,b] for a,b in zip(path,path[1:]) if lights.get(frozenset((a,b)),False)]
    return {"found":bool(path),"path":path,"visited":visited,"path_length":max(0,len(path)-1),"visited_count":len(visited),"traffic_light_edges":red}
def random_maze(grid,start,goal,seed=None,limit=1000):
    rng=random.Random(seed); cur=tuple(start); prev=None; seen={cur}; path=[list(cur)]
    for _ in range(limit):
        if cur==tuple(goal): break
        opts=[v for v in neighbors(cur,grid) if v!=prev and v not in seen]
        if not opts: break
        nxt=rng.choice(opts); prev,cur=cur,nxt; seen.add(cur); path.append(list(cur))
    return {"found":cur==tuple(goal),"path":path,"steps":len(path)-1}
def random_graph(graph,start,goal,seed=None,limit=100):
    rng=random.Random(seed); adj={n["id"]:[] for n in graph["nodes"]}
    for e in graph["edges"]: adj[e["from"]].append(e["to"]); adj[e["to"]].append(e["from"])
    cur=start; prev=None; seen={cur}; path=[cur]
    for _ in range(limit):
        if cur==goal: break
        opts=[v for v in adj[cur] if v!=prev and v not in seen]
        if not opts: break
        nxt=rng.choice(opts); prev,cur=cur,nxt; seen.add(cur); path.append(cur)
    return {"found":cur==goal,"path":path,"steps":len(path)-1}
def save_csv(row):
    p=ROOT/"results.csv"; exists=p.exists()
    with open(p,"a",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(row))
        if not exists: w.writeheader()
        w.writerow(row)
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(STATIC),**kw)
    def send_json(self,obj):
        raw=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        p=urlparse(self.path).path
        if p=="/api/mazes": self.send_json(load(DATA/"mazes_100.json"))
        elif p=="/api/hanoi": self.send_json(load(DATA/"hanoi_graph.json"))
        else: super().do_GET()
    def do_POST(self):
        p=urlparse(self.path).path; n=int(self.headers.get("Content-Length",0)); d=json.loads(self.rfile.read(n) or b"{}")
        if p=="/api/solve/maze": out=bfs_maze(d["grid"],d["start"],d["goal"])
        elif p=="/api/solve/hanoi": out=bfs_graph(load(DATA/"hanoi_graph.json"),d["start"],d["goal"])
        elif p=="/api/random/maze": out=random_maze(d["grid"],d["start"],d["goal"],d.get("seed"))
        elif p=="/api/random/hanoi": out=random_graph(load(DATA/"hanoi_graph.json"),d["start"],d["goal"],d.get("seed"))
        elif p=="/api/log": save_csv(d); out={"saved":True}
        else: self.send_error(404); return
        self.send_json(out)
if __name__=="__main__":
    print("Truy cap http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1",8000),Handler).serve_forever()
