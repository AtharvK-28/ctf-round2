# Php Login (web, 50 pts) — SOLVED

- URL: http://34.100.195.217:8084
- Login form: single `password` field, POSTs to `/`.
- Dev comment in HTML: "system hash is currently set to figure it out" + "ENCRYPTION: MD5 (DEPRECATED)".
- PHP magic-hash bypass: password `240610708` -> md5 starts with `0e462097431906509019562988736854`,
  which PHP's loose `==` treats as numeric 0, matching another `0e...`-style hash.

Repro:
```
curl -s -X POST http://34.100.195.217:8084/ -d "password=240610708"
```

Flag: `Shaastra{w0w_u_g03_y03r_a45w3r}`
