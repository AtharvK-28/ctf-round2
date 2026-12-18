import random

W, H = 80, 25

def load(src):
    g = [[32]*W for _ in range(H)]
    for y, line in enumerate(src.split('\n')[:H]):
        for x, c in enumerate(line[:W]):
            g[y][x] = ord(c)
    return g

def run(src, inp, maxsteps=2_000_000):
    g = load(src); st = []; x = y = 0; dx, dy = 1, 0; sm = False
    inp = list(inp.encode()); out = []
    consumed = 0
    pop = lambda: st.pop() if st else 0
    steps = 0
    for _ in range(maxsteps):
        steps += 1
        c = g[y][x]
        if sm:
            if c == 34: sm = False
            else: st.append(c)
        else:
            ch = chr(c) if 0 <= c < 0x110000 else ' '
            if ch.isdigit(): st.append(c-48)
            elif ch == '+': b,a=pop(),pop(); st.append(a+b)
            elif ch == '-': b,a=pop(),pop(); st.append(a-b)
            elif ch == '*': b,a=pop(),pop(); st.append(a*b)
            elif ch == '/': b,a=pop(),pop(); st.append(int(a/b) if b else 0)
            elif ch == '%': b,a=pop(),pop(); st.append(int(__import__('math').fmod(a,b)) if b else 0)
            elif ch == '!': st.append(int(pop()==0))
            elif ch == '`': b,a=pop(),pop(); st.append(int(a>b))
            elif ch in '><^v?':
                if ch == '?': ch = random.choice('><^v')
                dx,dy = {'>':(1,0),'<':(-1,0),'^':(0,-1),'v':(0,1)}[ch]
            elif ch == '_': dx,dy = ((1,0) if pop()==0 else (-1,0))
            elif ch == '|': dx,dy = ((0,1) if pop()==0 else (0,-1))
            elif ch == '"': sm = True
            elif ch == ':': v=pop(); st += [v,v]
            elif ch == '\\': b,a=pop(),pop(); st += [b,a]
            elif ch == '$': pop()
            elif ch == '.': out.append(str(pop())+' ')
            elif ch == ',': out.append(chr(pop()%0x110000))
            elif ch == '#': x,y=(x+dx)%W,(y+dy)%H
            elif ch == 'g':
                yy,xx=pop(),pop(); st.append(g[yy][xx] if 0<=xx<W and 0<=yy<H else 0)
            elif ch == 'p':
                yy,xx,v=pop(),pop(),pop()
                if 0<=xx<W and 0<=yy<H: g[yy][xx]=v
            elif ch == '&':
                s=''
                while inp and chr(inp[0]).isspace(): inp.pop(0)
                while inp and chr(inp[0]).isdigit(): s+=chr(inp.pop(0))
                st.append(int(s) if s else -1)
            elif ch == '~':
                if inp:
                    consumed += 1
                    st.append(inp.pop(0))
                else:
                    st.append(-1)
            elif ch == '@':
                return ''.join(out), steps, consumed
        x,y=(x+dx)%W,(y+dy)%H
    return ''.join(out), steps, consumed

import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "torsion.bf")).read()

known = ""
charset = [chr(c) for c in range(32, 127)]

for pos in range(60):  # generous upper bound on flag length
    best = None
    for ch in charset:
        guess = known + ch
        out, steps, consumed = run(src, guess)
        if "Correct" in out:
            print("FLAG FOUND:", guess)
            raise SystemExit
        key = (consumed, steps)
        if best is None or key > best[0]:
            best = (key, ch)
    known += best[1]
    print(f"pos {pos}: best so far = {known!r} (score {best[0]})")