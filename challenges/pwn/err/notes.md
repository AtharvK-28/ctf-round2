# ERROR 404 auth gate (pwn/web?, binary "err") — EXPLOIT SENT, FLAG NOT CONFIRMED IN THIS SESSION

- Static ELF, not PIE. `vuln()` has a local `access_level` (int, init 0) and a separate
  `scanf("%s", buf)` into a buffer 76 bytes before it on the stack — classic adjacent-variable
  overflow, no bounds check.
- `cmp dword [rbp-4], 0x539` (1337) gates a `fopen("flag.txt","r")` + print.
- Exploit: 76 bytes filler + `\x39\x05\x00\x00` (1337 little-endian) sets access_level=1337.
- `exploit.py` connects to `nc 34.100.195.217 5001`, sends that payload, and was supposed to
  print the server's response (expected: `y0u'v3 g0t 1t ! Fl@g: Shaastra{...}`) — but the
  actual output was never pasted back in this session, so the live flag is unconfirmed.

Next step: rerun `python exploit.py` (adjust host/port inside if needed — double check it's
targeting port 5001, not reused from another challenge) and paste the final output.

No flag confirmed yet.
