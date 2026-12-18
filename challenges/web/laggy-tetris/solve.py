import copy
import sys
import time

import requests
from z3 import BitVec, LShR, Solver, sat

BASE = "http://34.100.195.217:8081"
MASK = (1 << 64) - 1

PIECES = "IJLOSTZ"
BASE_CELLS = {
    0: [(0, 1), (1, 1), (2, 1), (3, 1)],  # I
    1: [(0, 0), (0, 1), (1, 1), (2, 1)],  # J
    2: [(2, 0), (0, 1), (1, 1), (2, 1)],  # L
    3: [(1, 0), (2, 0), (1, 1), (2, 1)],  # O
    4: [(1, 0), (2, 0), (0, 1), (1, 1)],  # S
    5: [(1, 0), (0, 1), (1, 1), (2, 1)],  # T
    6: [(0, 0), (1, 0), (1, 1), (2, 1)],  # Z
}
BASE_N = {0: 4, 1: 3, 2: 3, 3: 4, 4: 3, 5: 3, 6: 3}


def cells_for(kind, rot):
    n = BASE_N[kind]
    c = list(BASE_CELLS[kind])
    if kind == 3:
        return c
    for _ in range(rot):
        c = [(n - 1 - y, x) for (x, y) in c]
    return c


KICK_JLSTZ = [
    [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
    [(0, 0), (1, 0), (1, 1), (0, -2), (1, -2)],
    [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (1, 1), (0, -2), (1, -2)],
    [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
    [(0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)],
    [(0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)],
]
KICK_I = [
    [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
    [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)],
    [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)],
    [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
    [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
    [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)],
    [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)],
    [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
]

W, H = 10, 20
TARGET_LINES = 50
MAX_WINDOWS = 15
MAX_ACTIONS = 64
GARBAGE_EVERY = 2
WINDOW_MS = 2000


class RNG:
    def __init__(self, s0, s1):
        self.s0 = s0 & MASK
        self.s1 = s1 & MASK

    def nxt(self):
        s1 = self.s0
        s0 = self.s1
        self.s0 = s0
        s1 = (s1 ^ ((s1 << 23) & MASK)) & MASK
        new1 = (s1 ^ s0 ^ (s1 >> 18) ^ (s0 >> 5)) & MASK
        self.s1 = new1
        return (new1 + s0) & MASK

    def below(self, n):
        v = self.nxt() >> 11
        return (v * n) >> 53


def bag(rng):
    b = [0, 1, 2, 3, 4, 5, 6]
    for i in range(6, 0, -1):
        j = rng.below(i + 1)
        b[i], b[j] = b[j], b[i]
    return b


def recover_rng_state(scores):
    A = BitVec("A", 64)
    B = BitVec("B", 64)

    def znext(s0, s1):
        s1l = s0
        s0l = s1
        new0 = s1
        s1l = s1l ^ (s1l << 23)
        new1 = s1l ^ s0l ^ LShR(s1l, 18) ^ LShR(s0l, 5)
        out = new1 + s0l
        return out, new0, new1

    solver = Solver()
    cur0, cur1 = A, B
    for sc in scores:
        out, cur0, cur1 = znext(cur0, cur1)
        solver.add(LShR(out, 12) == sc)

    if solver.check() != sat:
        raise RuntimeError("z3 could not find a matching RNG state")
    m = solver.model()
    return m[A].as_long(), m[B].as_long()


class Game:
    def __init__(self, rng, opening_pieces):
        self.board = [[0] * W for _ in range(H)]
        self.rng = rng
        self.queue = list(opening_pieces)
        self.lines = 0
        self.windows = 0
        self.garbage = 0
        self.locked = 0
        self.status = "playing"
        self.reason = ""
        self.cur = None
        self.spawn()

    def spawn(self):
        if not self.queue:
            self.queue.extend(bag(self.rng))
        kind = self.queue.pop(0)
        self.cur = {"kind": kind, "rot": 0, "x": 3, "y": 0}
        if not self.fits(self.cur):
            self.status = "lost"
            self.reason = "top-out spawn"

    def fits(self, p):
        for (cx, cy) in cells_for(p["kind"], p["rot"]):
            x = p["x"] + cx
            y = p["y"] + cy
            if x < 0 or x >= W or y < 0 or y >= H:
                return False
            if self.board[y][x] != 0:
                return False
        return True

    def piece_cells(self, p):
        return [(p["x"] + cx, p["y"] + cy) for (cx, cy) in cells_for(p["kind"], p["rot"])]

    def try_move(self, dx, dy):
        p = dict(self.cur)
        p["x"] += dx
        p["y"] += dy
        if self.fits(p):
            self.cur = p
            return True
        return False

    def rotate(self, cw):
        if self.cur["kind"] == 3:
            return
        frm = self.cur["rot"]
        to = (frm + 1) % 4 if cw else (frm + 3) % 4
        idx = frm * 2 + (0 if cw else 1)
        table = KICK_I if self.cur["kind"] == 0 else KICK_JLSTZ
        for (kx, ky) in table[idx]:
            p = {"kind": self.cur["kind"], "rot": to, "x": self.cur["x"] + kx, "y": self.cur["y"] - ky}
            if self.fits(p):
                self.cur = p
                return

    def lock(self):
        self.locked += 1
        for (x, y) in self.piece_cells(self.cur):
            self.board[y][x] = self.cur["kind"] + 1
        cleared = 0
        y = H - 1
        while y >= 0:
            if all(c != 0 for c in self.board[y]):
                for r in range(y, 0, -1):
                    self.board[r] = self.board[r - 1]
                self.board[0] = [0] * W
                cleared += 1
            else:
                y -= 1
        self.lines += cleared
        if self.lines >= TARGET_LINES:
            self.status = "won"
            return
        self.spawn()

    def add_garbage(self):
        hole = self.rng.below(W)
        if any(c != 0 for c in self.board[0]):
            self.status = "lost"
            self.reason = "garbage topout"
            return
        for r in range(H - 1):
            self.board[r] = self.board[r + 1]
        row = [8] * W
        row[hole] = 0
        self.board[H - 1] = row
        self.garbage += 1
        if not self.fits(self.cur):
            p = dict(self.cur)
            p["y"] -= 1
            if self.fits(p):
                self.cur = p
            else:
                self.status = "lost"
                self.reason = "garbage crush"

    def act(self, ch):
        if self.status != "playing":
            return
        if ch == "L":
            self.try_move(-1, 0)
        elif ch == "R":
            self.try_move(1, 0)
        elif ch == "X":
            self.rotate(True)
        elif ch == "Z":
            self.rotate(False)
        elif ch == "D":
            self.try_move(0, 1)
        elif ch == "H":
            while self.try_move(0, 1):
                pass
            self.lock()

    def end_window(self):
        if self.status != "playing":
            return
        if not self.try_move(0, 1):
            self.lock()
            if self.status != "playing":
                return
        self.windows += 1
        if self.windows % GARBAGE_EVERY == 0:
            self.add_garbage()
            if self.status != "playing":
                return
        if self.windows >= MAX_WINDOWS:
            self.status = "lost"
            self.reason = "timeout"

    def apply_window(self, actions):
        for ch in actions:
            self.act(ch)
            if self.status != "playing":
                return
        self.end_window()


def evaluate(board):
    heights = [0] * W
    holes = 0
    for x in range(W):
        colfilled = False
        for y in range(H):
            if board[y][x] != 0:
                if not colfilled:
                    heights[x] = H - y
                    colfilled = True
            else:
                if colfilled:
                    holes += 1
    bump = sum(abs(heights[i] - heights[i + 1]) for i in range(W - 1))
    agg = sum(heights)
    return agg, bump, holes


def score(agg, bump, holes, cleared):
    return cleared * 760 - holes * 356 - bump * 184 - agg * 51


def plan_piece(g):
    best = None
    kind = g.cur["kind"]
    max_rot = 1 if kind == 3 else 4
    for r in range(max_rot):
        gg = copy.deepcopy(g)
        for _ in range(r):
            gg.act("X")
        for target_x in range(-3, 11):
            ggg = copy.deepcopy(gg)
            shift = target_x - ggg.cur["x"]
            ok = True
            step = 1 if shift > 0 else -1
            for _ in range(abs(shift)):
                if not ggg.try_move(step, 0):
                    ok = False
                    break
            if not ok:
                continue
            gggg = copy.deepcopy(ggg)
            prev_lines = gggg.lines
            gggg.act("H")
            cleared = gggg.lines - prev_lines
            agg, bump, holes = evaluate(gggg.board)
            if gggg.status == "lost":
                sc = -10**9  # never pick a placement that kills the game outright
            else:
                sc = score(agg, bump, holes, cleared)
            actions = "X" * r + (("R" if shift > 0 else "L") * abs(shift)) + "H"
            if best is None or sc > best[0]:
                best = (sc, actions, gggg)
    return best


def commit(g, newg):
    g.board = newg.board
    g.rng = newg.rng
    g.queue = newg.queue
    g.lines = newg.lines
    g.windows = newg.windows
    g.garbage = newg.garbage
    g.locked = newg.locked
    g.status = newg.status
    g.reason = newg.reason
    g.cur = newg.cur


def build_plan(g):
    windows = []
    snapshots = []
    for _window_idx in range(MAX_WINDOWS):
        cur_window = ""
        while g.status == "playing":
            best = plan_piece(g)
            if best is None:
                actions = "H"
                gg = copy.deepcopy(g)
                gg.act("H")
                best = (0, actions, gg)
            _, actions, newg = best
            if len(cur_window) + len(actions) > MAX_ACTIONS:
                break  # doesn't fit in this window; save piece's planning for next window
            cur_window += actions
            commit(g, newg)
            if g.status != "playing":
                break
        windows.append(cur_window)
        if g.status != "playing":
            snapshots.append(copy.deepcopy(g))
            break
        g.end_window()  # gravity nudge + garbage every GARBAGE_EVERY windows, matches server exactly
        print(f"  [after window {_window_idx+1} end_window] lines={g.lines} windows={g.windows} garbage={g.garbage} status={g.status}")
        snapshots.append(copy.deepcopy(g))
        if g.status != "playing":
            break
    return windows, g, snapshots


def clean_replay(A, B, windows):
    """Fresh, independent replay (mirrors engine::replay): new RNG, new Game, apply_window per window."""
    rng = RNG(A, B)
    for _ in range(4):
        rng.nxt()  # scores
    opening = []
    for _ in range(6):
        opening.extend(bag(rng))
    g2 = Game(rng, [k for k in opening])
    for w in windows:
        g2.apply_window(w)
    return g2


def main():
    r = requests.post(f"{BASE}/api/start", json={})
    r.raise_for_status()
    data = r.json()
    print("start response:", data)
    token = data["token"]
    deal = data["deal"]
    scores = data["scores"]
    issued_ms = int(token.split(".")[1])

    print("Recovering RNG state with Z3 ...")
    A, B = recover_rng_state(scores)
    print(f"Recovered state: A={A} B={B}")

    rng = RNG(A, B)
    for _ in range(len(scores)):
        rng.nxt()  # consume the 4 leaked draws

    # verify by reproducing the opening bags
    check_rng = RNG(rng.s0, rng.s1)
    produced = []
    for _ in range(6):
        for idx in bag(check_rng):
            produced.append(PIECES[idx])
    produced = "".join(produced)
    if produced != deal:
        print("MISMATCH! produced:", produced)
        print("expected deal:     ", deal)
        sys.exit(1)
    print("RNG recovery verified against deal. Future pieces are now fully predictable.")

    # advance the real rng used by Game past the opening bags (matches engine behavior)
    game_rng = RNG(check_rng.s0, check_rng.s1)
    opening = [PIECES.index(c) for c in deal]
    g = Game(game_rng, opening)

    print("Planning full game offline ...")
    windows, finalg, snapshots = build_plan(g)
    print(f"Planned {len(windows)} windows, simulated lines={finalg.lines}, status={finalg.status}")
    for i, w in enumerate(windows):
        print(f"  window {i+1}: {len(w)} actions: {w}")

    if finalg.status != "won":
        print("WARNING: local simulation did not reach 'won' - sending anyway to see real server result.")

    # Self-check: a totally independent fresh replay should agree with the incrementally-built g.
    g2 = clean_replay(A, B, windows)
    print(f"[self-check] clean_replay: lines={g2.lines} status={g2.status} reason={g2.reason} windows={g2.windows}")
    print(f"[self-check] build_plan g: lines={finalg.lines} status={finalg.status} reason={finalg.reason} windows={finalg.windows}")
    if g2.board != finalg.board or g2.lines != finalg.lines or g2.status != finalg.status:
        print("[self-check] MISMATCH between clean_replay and build_plan's incremental state! Bisecting to find first divergent window ...")
        for k in range(1, len(windows) + 1):
            gk = clean_replay(A, B, windows[:k])
            snap = snapshots[k - 1]
            same = (gk.board == snap.board and gk.lines == snap.lines and gk.status == snap.status)
            print(f"  prefix {k}: clean_replay lines={gk.lines} status={gk.status} reason={gk.reason} "
                  f"vs snapshot lines={snap.lines} status={snap.status} reason={snap.reason} -> {'OK' if same else 'DIVERGES HERE'}")
            if not same:
                print(f"  window {k} actions were: {windows[k-1]}")
                print(f"  clean_replay board: {gk.board}")
                print(f"  snapshot board:     {snap.board}")
                break
    else:
        print("[self-check] clean_replay agrees with build_plan. Engine port is internally consistent.")

    wait_ms = len(windows) * WINDOW_MS + 600
    elapsed = int(time.time() * 1000) - issued_ms
    sleep_s = max(0, (wait_ms - elapsed)) / 1000.0
    print(f"Sleeping {sleep_s:.1f}s to satisfy server pacing ...")
    time.sleep(sleep_s)

    resp = requests.post(f"{BASE}/api/play", json={"token": token, "windows": windows})
    print("HTTP status:", resp.status_code)
    print(resp.text)


if __name__ == "__main__":
    main()