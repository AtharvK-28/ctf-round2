from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64, CS_OPT_DETAIL

f = open("err", "rb")
elf = ELFFile(f)

def read_cstring(vaddr):
    for sec in elf.iter_sections():
        addr = sec["sh_addr"]
        size = sec["sh_size"]
        if addr <= vaddr < addr + size and sec["sh_type"] != "SHT_NOBITS":
            data = sec.data()
            off = vaddr - addr
            end = data.index(b"\x00", off)
            return data[off:end].decode(errors="replace")
    return None

text = elf.get_section_by_name(".text")
base = text["sh_addr"]
code = text.data()
vuln_off = 0x40120a - base
vuln_code = code[vuln_off:vuln_off+232]

md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True

for i in md.disasm(vuln_code, 0x40120a):
    if i.mnemonic == "lea" and "rip" in i.op_str:
        target = i.address + i.size + i.disp
        s = read_cstring(target)
        print(f"{hex(i.address)}: lea -> {hex(target)}: {s!r}")