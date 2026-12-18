from elftools.elf.elffile import ELFFile
import re

f = open("DYnasty", "rb")
elf = ELFFile(f)

print("class:", elf.elfclass, "machine:", elf["e_machine"])
print("type:", elf["e_type"], "(EXEC=no PIE, DYN=PIE)")
print("has .interp (dynamic):", elf.get_section_by_name(".interp") is not None)

symtab = elf.get_section_by_name(".symtab")
print("stripped:", symtab is None)
if symtab:
    funcs = [(s["st_value"], s.name, s["st_size"]) for s in symtab.iter_symbols()
             if s["st_info"]["type"] == "STT_FUNC" and s["st_value"]]
    funcs.sort()
    print("=== functions ===")
    for addr, name, size in funcs:
        print(hex(addr), name, "size", size)

# RELRO / canary hints
dynamic = elf.get_section_by_name(".dynamic")
print("has .dynamic (partial check for RELRO):", dynamic is not None)

data = open("DYnasty", "rb").read()
print("\n=== interesting strings ===")
keywords = [b"flag", b"name", b"word", b"vault", b"dynasty", b"%s", b"%n", b"%d", b"claim", b"admin", b"secret", b"stack_chk"]
seen = set()
for m in re.finditer(rb"[\x20-\x7e]{4,}", data):
    s = m.group()
    if s not in seen and any(k in s.lower() for k in keywords):
        seen.add(s)
        print(s.decode(errors="replace"))
        