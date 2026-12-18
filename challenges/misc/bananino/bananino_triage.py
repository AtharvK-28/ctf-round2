from elftools.elf.elffile import ELFFile
import re

f = open("bananino", "rb")
elf = ELFFile(f)

print("class:", elf.elfclass, "machine:", elf["e_machine"])
print("type:", elf["e_type"])  # EXEC = static-ish/no PIE, DYN = PIE
print("interpreter present (dynamic):", elf.get_section_by_name(".interp") is not None)

symtab = elf.get_section_by_name(".symtab")
print("stripped:", symtab is None)

if symtab:
    funcs = [(s["st_value"], s.name, s["st_size"]) for s in symtab.iter_symbols()
             if s["st_info"]["type"] == "STT_FUNC" and s["st_value"]]
    funcs.sort()
    print("=== functions ===")
    for addr, name, size in funcs:
        print(hex(addr), name, "size", size)

data = open("bananino", "rb").read()
print("\n=== interesting strings ===")
seen = set()
for m in re.finditer(rb"[\x20-\x7e]{5,}", data):
    s = m.group()
    if s not in seen:
        seen.add(s)
        print(s.decode(errors="replace"))