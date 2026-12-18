import socket, sys
sys.setrecursionlimit(100000)
H, P = "34.100.195.217", 5002
OPP = {'w':'s','s':'w','a':'d','d':'a'}
DIR = {'w':(0,-1),'s':(0,1),'a':(-1,0),'d':(1,0)}
log = open("maze.log", "a")
k = None

def rd(sock):
    out = b""; sock.settimeout(3)
    try:
        while not out.endswith(b"Move> "):
            d = sock.recv(4096)
            if not d: return (out + b"<CLOSED>").decode(errors="replace")
            out += d
    except socket.timeout:
        out += b"<TIMEOUT>"
    return out.decode(errors="replace")

def mv(c):
    try:
        k.sendall(c.encode() + b"\n"); r = rd(k)
    except OSError:
        r = "<CLOSED>"
    log.write(f"{c} -> {r!r}\n"); log.flush()
    if "Shaastra{" in r:
        print("FLAG:", r); sys.exit()
    return r

def reset(path):
    global k
    if k: k.close()
    k = socket.create_connection((H, P)); rd(k)
    for c in path:
        if "Moved" not in mv(c):
            print("replay broke at", path); sys.exit()

visited, bad = set(), set()

def dfs(pos, path):
    visited.add(pos)
    for m in "dwas":
        n = (pos[0] + DIR[m][0], pos[1] + DIR[m][1])
        if n in visited or (pos, m) in bad: continue
        r = mv(m)
        if "Blocked" in r:
            bad.add((pos, m)); continue
        if "Moved" in r:
            print(path + m, r.strip().splitlines()[0])
            dfs(n, path + m)
            if "Moved" not in mv(OPP[m]):
                reset(path)
        else:
            print("ODD/DEATH at", path + m, "->", repr(r))
            bad.add((pos, m)); reset(path)

reset("")
dfs((0, 0), "")
print("explored everything, no flag; see maze.log")