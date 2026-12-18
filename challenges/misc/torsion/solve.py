import sys
M = 251
PAD = int(sys.argv[2]) if len(sys.argv) > 2 else 32
rows = open(sys.argv[1] if len(sys.argv) > 1 else "torsion.bf", encoding="latin-1").read().replace("\r", "").split("\n")
def code(x, y):
    if 0 <= y < len(rows) and 0 <= x < len(rows[y]): return ord(rows[y][x])
    return PAD

t2, t3 = rows[2][1:33], rows[3][1:33]
assert len(t2) == 32 and all('A' <= c <= 'P' for c in t2 + t3), "rows 2/3 not where expected"
B = [(ord(a) - 65) * 16 + (ord(b) - 65) for a, b in zip(t2, t3)]

# acc chain (independent of the input)
acc, a = 137, []
for i in range(128):
    j, r = i % 32, i // 32
    mm = acc % 3; mm += mm // 2
    c1 = code((acc + 3 * j + r) % 79, 6 + mm)
    acc = (7 * acc + c1) % M
    a.append(acc)

def ms(P): return 1 + P % 9, (1 if P % 2 == 0 else -1)
inv = lambda v: pow(v, -1, M)

# run backwards: W[i] is the value written at step i; final array = W[96..127]
W = [None] * 128
W[96:] = B
for i in range(127, 31, -1):
    P, N = W[i - 1], W[i - 31]
    m, s = ms(P)
    W[i - 32] = (W[i] - s * P * N - a[i]) * inv(m) % M

x = [None] * 32
P, N = W[30], W[0]
m, s = ms(P)
x[31] = (W[31] - s * P * N - a[31]) * inv(m) % M
for i in range(30, 0, -1):
    P, N = W[i - 1], x[i + 1]
    m, s = ms(P)
    x[i] = (W[i] - s * P * N - a[i]) * inv(m) % M
x[0] = (W[0] - x[31] * x[1] - a[0]) * inv(3) % M

def forward(x):
    A, acc, m, s = list(x), 137, 3, 1
    for i in range(128):
        j, r = i % 32, i // 32
        mm = acc % 3; mm += mm // 2
        acc = (7 * acc + code((acc + 3 * j + r) % 79, 6 + mm)) % M
        w = (m * A[j] + s * A[(j - 1) % 32] * A[(j + 1) % 32] + acc) % M
        A[j] = w
        m, s = ms(w)
    return A

print("self-check:", forward(x) == B)
print(bytes(x))