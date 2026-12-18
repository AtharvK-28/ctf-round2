from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

f = open("bananino", "rb")
elf = ELFFile(f)
text = elf.get_section_by_name(".text")
base = text["sh_addr"]
code = text.data()

def read_cstring(vaddr):
    for sec in elf.iter_sections():
        addr = sec["sh_addr"]; size = sec["sh_size"]
        if addr <= vaddr < addr + size and sec["sh_type"] != "SHT_NOBITS":
            data = sec.data(); off = vaddr - addr
            end = data.index(b"\x00", off)
            return data[off:end].decode(errors="replace")
    return None

md = Cs(CS_ARCH_X86, CS_MODE_64)
insns = list(md.disasm(code, base))

# find all rip-relative lea/references and resolve them
targets = {}
for i in insns:
    if "rip" in i.op_str and ("lea" in i.mnemonic or "mov" in i.mnemonic or "cmp" in i.mnemonic):
        try:
            disp = int(i.op_str.split("0x" if "0x" in i.op_str.split("rip")[1] else "-0x")[-1].rstrip("]"), 16)
            sign = -1 if "- 0x" in i.op_str.split("rip")[1] else 1
            target = i.address + i.size + sign * disp
            s = read_cstring(target)
            if s and len(s) > 2:
                targets.setdefault(i.address, (target, s))
        except Exception:
            pass

for addr, (target, s) in targets.items():
    if any(k in s for k in ["Invalid", "License", "Enter", "reward"]):
        print(hex(addr), "->", hex(target), repr(s))

# dump a window of instructions around each hit's function
def endbr64_before(idx):
    for j in range(idx, max(0, idx-500), -1):
        if insns[j].mnemonic == "endbr64":
            return j
    return max(0, idx-500)

addr_to_idx = {i.address: n for n, i in enumerate(insns)}
for addr in list(targets.keys()):
    idx = addr_to_idx[addr]
    start = endbr64_before(idx)
    print(f"\n=== function containing {hex(addr)} (from {hex(insns[start].address)}) ===")
    for i in insns[start:start+120]:
        print(f"  {hex(i.address)}: {i.mnemonic} {i.op_str}")
        if i.mnemonic == "ret" and i.address > addr:
            break