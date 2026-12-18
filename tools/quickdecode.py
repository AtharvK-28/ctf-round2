#!/usr/bin/env python3
"""Try common decodings on a string: python tools/quickdecode.py '<text>'"""
import sys, base64, binascii, codecs, urllib.parse, re
s = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read().strip()
def t(name, f):
    try:
        r = f()
        if isinstance(r, bytes): r = r.decode('utf-8', 'replace')
        print(f"[{name}] {r}")
    except Exception: pass
t('base64', lambda: base64.b64decode(s + '=' * (-len(s) % 4)))
t('base32', lambda: base64.b32decode(s + '=' * (-len(s) % 8)))
t('base85', lambda: base64.b85decode(s))
t('hex', lambda: bytes.fromhex(re.sub(r'[^0-9a-fA-F]', '', s)))
t('url', lambda: urllib.parse.unquote(s))
t('rot13', lambda: codecs.decode(s, 'rot13'))
t('binary', lambda: bytes(int(b, 2) for b in s.split()))
for k in range(1, 26):
    t(f'caesar{k}', lambda k=k: ''.join(
        chr((ord(c) - (65 if c.isupper() else 97) + k) % 26 + (65 if c.isupper() else 97)) if c.isalpha() else c for c in s))
