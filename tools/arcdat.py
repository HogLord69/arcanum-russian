"""Arcanum .dat reader: list(path) -> {name: (flags, size, packed, offset)}, read(path, name)."""
import struct, zlib
def table(path):
    with open(path, 'rb') as f:
        f.seek(0, 2); n = f.tell()
        f.seek(n - 28); foot = f.read(28)
        magic = foot[16:20]; names_size, tree_off = struct.unpack('<II', foot[20:28])
        f.seek(n - tree_off); t = f.read(tree_off - 28)
    cnt = struct.unpack_from('<I', t, 0)[0]; p = 4; out = {}
    for _ in range(cnt):
        ln = struct.unpack_from('<I', t, p)[0]; p += 4
        name = t[p:p+ln].split(b'\0')[0].decode('cp1252'); p += ln
        unk, flags, size, packed, off = struct.unpack_from('<IIIII', t, p); p += 20
        out[name] = (flags, size, packed, off)
    return magic, out
def read(path, ent):
    flags, size, packed, off = ent
    with open(path, 'rb') as f:
        f.seek(off); b = f.read(packed)
    return zlib.decompress(b) if flags & 2 else b
if __name__ == '__main__':
    import sys, collections, os
    for p in sys.argv[1:]:
        magic, t = table(p)
        c = collections.Counter()
        for k, v in t.items():
            if v[0] & 0x400: continue
            c[(os.path.dirname(k).lower(), os.path.splitext(k)[1].lower())] += 1
        print('==', p, magic, len(t))
        for k in sorted(c):
            if k[1] in ('.dlg', '.mes', '.txt', '.tig') or c[k] > 0 and k[1] not in ('.art','.sec','.mob','.prp','.pro','.scr','.wav','.jmp','.tdf','.dif','.tmf','.des','.dat','.bmp'): print('  ', k, c[k])
