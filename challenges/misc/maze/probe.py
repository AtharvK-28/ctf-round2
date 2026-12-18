import socket, sys
H, P = "34.100.195.217", 5002
prefix = sys.argv[1] if len(sys.argv) > 1 else ""

def rd(s):
    out = b""
    s.settimeout(1.5)
    try:
        while True:
            d = s.recv(4096)
            if not d: return out + b"<CLOSED>"
            out += d
    except socket.timeout:
        return out

for m in "wasd":
    s = socket.create_connection((H, P))
    b = rd(s)
    if m == "w": print("BANNER:", repr(b))
    for c in prefix + m:
        s.sendall(c.encode() + b"\n")
        r = rd(s)
    print(repr(prefix + m), "->", repr(r))
    s.close()