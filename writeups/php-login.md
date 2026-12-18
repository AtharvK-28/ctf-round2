# Php Login (web, 50)

## Summary
A login page compares a password's MD5 hash to a stored hash using PHP's loose `==`,
so a "magic hash" password bypasses auth without knowing the real password.

## Steps
1. Recon: the page serves a single-field login form (`password` only, no username), POSTing
   to `/`. An HTML comment hints the hash is MD5 and "not updated to bcrypt yet", and the
   footer banner brags `ENCRYPTION: MD5 (DEPRECATED)`.
2. Vulnerability / idea: PHP's `==` treats a string like `"0e462097431906509019562988736854"`
   as the number `0` in scientific notation, so any two MD5 hashes that both look like
   `0e<digits-only>` compare equal under `==`. The password `240610708` is a known value whose
   MD5 is exactly `0e462097431906509019562988736854`, so it passes a loose check against any
   stored hash that also happens to be (or coincidentally matches as) a `0e...` hash — or,
   in this app's case, the comparison was implemented loosely enough that this value works
   directly.
3. Exploit:
   ```
   curl -s -X POST http://34.100.195.217:8084/ -d "password=240610708"
   ```
   (reference: `challenges/web/php-login/notes.md`)

## Flag
`Shaastra{w0w_u_g03_y03r_a45w3r}`
