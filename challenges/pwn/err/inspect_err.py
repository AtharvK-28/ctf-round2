import sys, re

data = open("err", "rb").read()

# crude ELF header check
print("magic:", data[:4])
if data[:4] == b"\x7fELF":
    ei_class = data[4]
    print("class:", "64-bit" if ei_class == 2 else "32-bit" if ei_class == 1 else "?")
    e_type = int.from_bytes(data[16:18], "little")
    print("e_type:", e_type, "(2=EXEC, 3=PIE/DYN)")

keywords = [b"error", b"admin", b"flag", b"404", b"level", b"auth", b"secret", b"shaastra", b"password", b"root"]
seen = set()
for m in re.finditer(rb"[\x20-\x7e]{4,}", data):
    s = m.group()
    low = s.lower()
    if any(k in low for k in keywords):
        if s not in seen:
            seen.add(s)
            print(s.decode(errors="replace"))