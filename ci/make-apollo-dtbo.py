#!/usr/bin/env python3
"""Build a single-entry apollo dtbo image from the full dtbo.img the kernel build produced.

The all-boards dtbo.img carries 14 overlays (~5.3 MB). Apollo's dtbo partition only needs
its own overlay, and a ~400 KB image cannot overflow a small partition. The apollo entry is
identified by the board name inside its payload: apollo's overlay names apollo, alioth's
names alioth, and every entry carries both panel definitions.

Written directly in the DTBO image format the tree's own mkdtboimg.py produces (32-byte
header, 32-byte entry, then the dtb, no name table), so no python2 dependency.

usage: ci/make-apollo-dtbo.py <dtbo.img> <out.img>
"""
import struct
import sys

MAGIC = 0xD7B7AB1E
HEADER_SIZE = 32
ENTRY_SIZE = 32
PAGE_SIZE = 4096

src, out = sys.argv[1], sys.argv[2]
d = open(src, "rb").read()
magic, total, hsize, esize, ecount, eoff, psize, ver = struct.unpack(">IIIIIIII", d[:32])
assert magic == MAGIC, "not a dtbo image: magic %#x" % magic
assert hsize == HEADER_SIZE and esize == ENTRY_SIZE, "unexpected dtbo geometry"

candidates = []
for i in range(ecount):
    o = eoff + i * esize
    sz, off, did, rev = struct.unpack(">IIII", d[o:o + 16])
    blob = d[off:off + sz]
    assert blob[:4] == b"\xd0\x0d\xfe\xed", "entry %d is not an fdt" % i
    if b"apollo" in blob and b"alioth" not in blob:
        candidates.append((i, sz, blob))

assert len(candidates) == 1, "expected exactly one apollo overlay, found %d" % len(candidates)
idx, sz, blob = candidates[0]
print("apollo overlay: entry %d, %d bytes" % (idx, sz))

dtb_offset = HEADER_SIZE + ENTRY_SIZE
image = struct.pack(">IIIIIIII", MAGIC, dtb_offset + sz, HEADER_SIZE, ENTRY_SIZE, 1, HEADER_SIZE, PAGE_SIZE, 0)
image += struct.pack(">IIII", sz, dtb_offset, 0, 0) + b"\x00" * 16
image += blob
open(out, "wb").write(image)
print("wrote %s, %d bytes" % (out, len(image)))
