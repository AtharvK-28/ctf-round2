from pwn import *

e = ELF('DYnasty')
PF_OFFSET = e.symbols['_Z2pfv']
base = 0x57e1c89fa000
target = base + PF_OFFSET
print('PF_OFFSET:', hex(PF_OFFSET))
print('target addr:', hex(target))
print('bytes:', p64(target))
print()
print(e.disasm(PF_OFFSET, 80))