# 404 vault / triage challenge (web) — IN PROGRESS, NOT SOLVED

- URL: http://34.100.195.217:8082/ (a fake 404 page with a hidden "report broken link" ticket form)
- Client JS stores a `nf_tok` (rCTF team token) and `nf_vault` token in localStorage,
  sent as `X-Team-Token` / `X-Vault` headers to `/api/report`.
- Got as far as: escalating an "internal" ticket to get a staff vault token, and reading
  `/static/triage.js` (the staff triage queue UI — calls `/api/vault/me`, `/api/vault/snapshot`,
  `/api/vault/unhide`, `/api/vault/ruin`).
- `cookies.txt` here is a leftover curl cookie jar from that session (likely stale/expired now).
- IMPORTANT: `ruin` is a real mechanic that lowers *other real teams'* scores — it's clearly
  the challenge's intended mechanic (not a bug), but be aware before using it again.
- Next step: call `/api/vault/me` fresh (need a current team token + vault token) to see
  `min_ruins`/`max_ruins`/`can_unhide`, then decide whether `ruin` + `unhide` is required
  to reveal `own_flag`, or whether there's a less destructive path.

No flag yet.
