import struct, sys, os
p, out = sys.argv[1], sys.argv[2]
d = open(p,'rb').read()
assert d[:8] == b'ANDROID!', d[:8]
ks, ka, rs, ra, ss, sa, ta, ps = struct.unpack('<8I', d[8:40])
name = d[48:64].rstrip(b'\0'); cmd = d[64:576].rstrip(b'\0')
print(f"kernel {ks} @0x{ka:08x}\nramdisk {rs} @0x{ra:08x}\nsecond {ss} @0x{sa:08x}\ntags @0x{ta:08x}\npagesize {ps}\nname {name}\ncmdline {cmd.decode()}")
os.makedirs(out, exist_ok=True)
pg = lambda n: (n + ps - 1)//ps*ps
off = ps
open(f'{out}/zImage','wb').write(d[off:off+ks]); off += pg(ks)
open(f'{out}/ramdisk.gz','wb').write(d[off:off+rs]); off += pg(rs)
if ss: open(f'{out}/second','wb').write(d[off:off+ss]); off += pg(ss)
print("consumed", off, "of", len(d), "tail:", d[off:off+32].hex())
