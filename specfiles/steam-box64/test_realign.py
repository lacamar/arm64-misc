import os
import random
import struct
import subprocess
import sys
import tempfile
import unittest

PAGE = 0x4000
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "realign.py")
PT_LOAD, PT_NOTE, PT_PHDR, PT_GNU_STACK = 1, 4, 6, 0x6474E551
SHT_PROGBITS, SHT_STRTAB, SHT_NOTE, SHT_NOBITS = 1, 3, 7, 8
EHDR, PHENT, SHENT = 64, 56, 64

LOADS = [
    (0x0000, 0x0000, 0x1000, 0x1000, 4),
    (0x1000, 0x6000, 0x1800, 0x1800, 5),
    (0x3000, 0xD000, 0x0900, 0x2000, 6),
]


def build_fixture():
    rng = random.Random(1)
    phdrs = [(PT_PHDR, 4, EHDR, EHDR, EHDR, 6 * PHENT, 6 * PHENT, 8)]
    phdrs += [(PT_LOAD, flags, off, va, va, fsz, msz, 0x1000) for off, va, fsz, msz, flags in LOADS]
    phdrs += [
        (PT_NOTE, 4, 0x1100, 0x6100, 0x6100, 0x20, 0x20, 4),
        (PT_GNU_STACK, 6, 0, 0, 0, 0, 0, 16),
    ]
    data_end = LOADS[-1][0] + LOADS[-1][2]
    names = b"\0.text\0.note\0.data\0.bss\0.shstrtab\0"
    shstr_off = data_end
    shoff = (shstr_off + len(names) + 7) & ~7
    sections = [
        (0, 0, 0, 0, 0, 0),
        (1, SHT_PROGBITS, 6, 0x6000, 0x1000, 0x100),
        (7, SHT_NOTE, 2, 0x6100, 0x1100, 0x20),
        (13, SHT_PROGBITS, 3, 0xD000, 0x3000, 0x900),
        (19, SHT_NOBITS, 3, 0xD900, data_end, 0x1700),
        (24, SHT_STRTAB, 0, 0, shstr_off, len(names)),
    ]
    b = bytearray(rng.randbytes(shoff + len(sections) * SHENT))
    b[:16] = b"\x7fELF\x02\x01\x01" + bytes(9)
    struct.pack_into("<HHIQQQIHHHHHH", b, 16, 3, 183, 1, 0x6000, EHDR, shoff, 0,
                     EHDR, PHENT, len(phdrs), SHENT, len(sections), len(sections) - 1)
    for i, p in enumerate(phdrs):
        struct.pack_into("<IIQQQQQQ", b, EHDR + i * PHENT, *p)
    b[shstr_off:shstr_off + len(names)] = names
    for i, (name, typ, flags, addr, off, size) in enumerate(sections):
        struct.pack_into("<IIQQQQIIQQ", b, shoff + i * SHENT, name, typ, flags, addr, off, size, 0, 0, 1, 0)
    return bytes(b)


def parse(b):
    phoff, shoff = struct.unpack_from("<QQ", b, 0x20)
    phnum, _, shnum = struct.unpack_from("<HHH", b, 0x38)
    ph = [struct.unpack_from("<IIQQQQQQ", b, phoff + i * PHENT) for i in range(phnum)]
    sh = [struct.unpack_from("<IIQQQQIIQQ", b, shoff + i * SHENT) for i in range(shnum)]
    return phoff, phnum, shoff, ph, sh


def realign(data):
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "in.so"), os.path.join(d, "out.so")
        with open(src, "wb") as f:
            f.write(data)
        r = subprocess.run([sys.executable, "-I", SCRIPT, src, dst], capture_output=True)
        out = open(dst, "rb").read() if r.returncode == 0 else None
        readelf = subprocess.run(["readelf", "-lSW", dst], capture_output=True, text=True) if out else None
        return r, out, readelf


class RealignTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = build_fixture()
        cls.result, cls.out, cls.readelf = realign(cls.src)
        assert cls.result.returncode == 0, cls.result.stderr
        cls.old = parse(cls.src)
        cls.new = parse(cls.out)

    def loads(self, ph):
        return [p for p in ph if p[0] == PT_LOAD]

    def containing_load(self, ph, vaddr):
        return next(p for p in self.loads(ph) if p[3] <= vaddr < p[3] + p[6])

    def test_fixture_needs_padding(self):
        self.assertTrue(any(p[2] % PAGE != p[3] % PAGE for p in self.loads(self.old[3])))

    def test_loads_congruent_with_16k_align(self):
        for p in self.loads(self.new[3]):
            self.assertEqual(p[2] % PAGE, p[3] % PAGE)
            self.assertEqual(p[7], PAGE)

    def test_addresses_and_sizes_unchanged(self):
        strip = lambda ph: [(p[0], p[1], p[3], p[4], p[5], p[6]) for p in ph]
        self.assertEqual(strip(self.old[3]), strip(self.new[3]))
        self.assertEqual([s[:4] + s[5:] for s in self.old[4]], [s[:4] + s[5:] for s in self.new[4]])

    def test_load_bytes_preserved(self):
        hdr_end = self.old[0] + self.old[1] * PHENT
        for old, new in zip(self.loads(self.old[3]), self.loads(self.new[3])):
            start = hdr_end if old[2] == 0 else 0
            self.assertEqual(self.src[old[2] + start:old[2] + old[5]], self.out[new[2] + start:new[2] + new[5]])

    def test_section_bytes_preserved(self):
        for old, new in zip(self.old[4][1:], self.new[4][1:]):
            if old[1] != SHT_NOBITS:
                self.assertEqual(self.src[old[4]:old[4] + old[5]], self.out[new[4]:new[4] + new[5]])

    def test_alloc_sections_match_their_segment(self):
        for s in self.new[4]:
            if s[3]:
                load = self.containing_load(self.new[3], s[3])
                self.assertEqual(s[4] - load[2], s[3] - load[3])

    def test_non_load_segments(self):
        old, new = self.old[3], self.new[3]
        by_type = lambda ph, t: next(p for p in ph if p[0] == t)
        self.assertEqual(by_type(new, PT_PHDR)[2], by_type(old, PT_PHDR)[2])
        self.assertEqual(by_type(new, PT_GNU_STACK)[2], 0)
        note = by_type(new, PT_NOTE)
        load = self.containing_load(new, note[3])
        self.assertEqual(note[2] - load[2], note[3] - load[3])
        self.assertEqual(self.out[note[2]:note[2] + note[5]], self.src[0x1100:0x1120])

    def test_shoff_moves_with_padding(self):
        self.assertEqual(self.new[2] - self.old[2], len(self.out) - len(self.src))

    def test_last_segment_reaches_file(self):
        last = self.loads(self.new[3])[-1]
        self.assertLessEqual(last[2] + last[5], len(self.out))

    def test_readelf_clean(self):
        self.assertEqual(self.readelf.returncode, 0)
        self.assertEqual(self.readelf.stderr, "")

    def test_shared_page_rejected(self):
        b = bytearray(self.src)
        p = EHDR + 2 * PHENT
        struct.pack_into("<QQ", b, p + 16, 0x2000, 0x2000)
        r, out, _ = realign(bytes(b))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(b"segments share a page", r.stderr)


if __name__ == "__main__":
    unittest.main()
