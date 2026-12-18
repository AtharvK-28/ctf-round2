import re
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

elf = ELFFile(open("bananino", "rb"))
sec = elf.get_section_by_name

# PLT name map (assumes .plt.sec order matches .rela.plt)
dynsym = sec(".dynsym")
names = [dynsym.get_symbol(r["r_info_sym"]).name for r in sec(".rela.plt").iter_relocations()]
ps = sec(".plt.sec")
plt = {ps["sh_addr"] + 16 * i: n for i, n in enumerate(names)} if ps else {}

t = sec(".text"); code = t.data(); base = t["sh_addr"]
md = Cs(CS_ARCH_X86, CS_MODE_64)

def rip_target(i):
    m = re.search(r"rip ([+-]) (0x[0-9a-f]+)", i.op_str)
    if not m: return None
    d = int(m.group(2), 16)
    return i.address + i.size + (d if m.group(1) == "+" else -d)

# find main: first `lea rdi, [rip+X]` in _start
entry = elf["e_entry"]
main = None
for i in md.disasm(code[entry - base: entry - base + 0x40], entry):
    if i.mnemonic == "lea" and i.op_str.startswith("rdi"):
        main = rip_target(i); break
print("main =", hex(main))

for i in md.disasm(code[main - base: main - base + 0x600], main):
    a = ""
    if i.mnemonic == "call":
        try: a = " ; " + plt.get(int(i.op_str, 16), "")
        except ValueError: pass
    tg = rip_target(i)
    if tg: a += f" ; -> {tg:#x}"
    print(f"{i.address:#x}: {i.mnemonic} {i.op_str}{a}")

def hexdump(name):
    s = sec(name)
    if not s: return
    d = s.data(); b = s["sh_addr"]
    print(f"\n=== {name} @ {b:#x} ===")
    for k in range(0, len(d), 16):
        print(f"{b + k:#x}: {d[k:k+16].hex(' ')}")

hexdump(".rodata"); hexdump(".data")
