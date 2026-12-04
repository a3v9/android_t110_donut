import sys, zlib, lzma, re
d = open(sys.argv[1],'rb').read()
for magic, name in [(b'\x1f\x8b\x08', 'gzip'), (b'\x89LZO', 'lzo'), (b'\xfd7zXZ', 'xz'), (b'\x5d\x00\x00', 'lzma')]:
    i = d.find(magic)
    if i < 0: continue
    print("found", name, "at", i)
    if name == 'gzip':
        k = zlib.decompressobj(31).decompress(d[i:])
        open(sys.argv[2],'wb').write(k); print("Image", len(k)); break
    if name in ('xz','lzma'):
        try:
            k = lzma.LZMADecompressor().decompress(d[i:]); open(sys.argv[2],'wb').write(k); print("Image", len(k)); break
        except Exception as e: print(e)
