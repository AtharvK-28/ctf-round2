k=b"R3V3RS3M4NGO"
t=bytes.fromhex("015c39473d046b1d771a327b590f07347d4979a38bae8283c9c384bfece298e9")
print(bytes((t[i]^k[i%12]^(7*i))&255 for i in range(32)))