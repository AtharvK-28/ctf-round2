# Maze (category unclear — port 5002, WASD text maze) — NOT SOLVED

- `nc`-style text service on 34.100.195.217:5002, moves via w/a/s/d, replies like
  "Moved. (exits: 2)" / "Blocked by a wall.".
- `probe.py`: quick protocol prober (sends a prefix + one move, prints the response).
- `maze_dfs.py`: recursive DFS crawler — explores the maze, logs every move+response to
  `maze.log`, watches for "Shaastra{" in any response.
- Last known state: DFS exploration ran and logged moves (see `maze.log`), but no flag was
  found before the exploration ended ("explored everything, no flag" per the script's own
  message — check the tail of `maze.log` / rerun to confirm whether it actually finished
  or timed out).

No flag yet. No challenge description/name was captured in this session — fill that in
if you still have it.
