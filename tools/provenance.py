# SPDX-License-Identifier: GPL-3.0-only
"""Check every edited Blueprint against the original Git tree, byte for byte."""
import struct
import subprocess
import zlib

from build import ASSETS, ROOT, MOD, OLD, check, verify_assets

UPSTREAM = "495ed2f1d12d41d67c360031ac01dc95a6ce6ab2"


def crc_entry(n):
    value = n << 24
    for _ in range(8):
        mask = 0x04C11DB7 if value >> 31 else 0
        value = ((value << 1) ^ mask) & 0xffffffff
    return value


def hashes(name):
    folded = 0
    for c in name.upper():
        folded = (folded >> 8) ^ crc_entry((folded ^ c) & 255)
    exact = zlib.crc32(name.decode("ascii").encode("utf-32le"))
    return struct.pack("<HH", folded & 65535, exact & 65535)


def transform(original):
    buf = bytearray(original)
    old, new = OLD.encode(), MOD.encode()
    check(len(old) == len(new) and old in buf, "Unexpected namespace")
    base = 28 + 20 * struct.unpack_from("<I", buf, 24)[0]
    offset = base + 12 + struct.unpack_from("<I", buf, base+4)[0]
    count, pos = struct.unpack_from("<II", buf, offset)
    for _ in range(count):
        length = struct.unpack_from("<i", buf, pos)[0]
        check(length > 0, "Unexpected wide name")
        name = bytes(buf[pos+4:pos+3+length])
        if old in name:
            start = pos + 4 + length
            check(buf[start:start+4] == hashes(name), "Upstream FName hash mismatch")
            buf[start:start+4] = hashes(name.replace(old, new))
        pos += 8 + length
    return bytes(buf.replace(old, new))


def main():
    verify_assets()
    for name in [*ASSETS, "LICENSE", "Resources/Icon128.png"]:
        original = subprocess.check_output(["git", "show", UPSTREAM + ":" + name], cwd=ROOT)
        expected = transform(original) if name in ASSETS else original
        check(expected == (ROOT / name).read_bytes(), "Unexpected differences in " + name)
        print("OK", name)


if __name__ == "__main__":
    main()
