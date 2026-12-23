# SPDX-License-Identifier: GPL-3.0-only
"""Deterministic Windows port of the exact upstream 1.2.3 cook. No game files needed."""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import struct
import zipfile

from blake3 import blake3
from cityhash import CityHash64

ROOT = Path(__file__).resolve().parent.parent
MOD = "AutoArtifactsContd"
OLD = "AutomatedArtifacts"  # Upstream archive and legacy namespace only.
STEM = "FactoryGame-Windows"
PREFIX = "Content/Paks/Windows/"
ORIGINAL = "92d364104cf50ce26f5b4d714b71e83fc454c43c843a5dd1aaeedc63d52953b8"


ASSETS = {
    "Content/AAGameWorld.uasset": "19ea38ee53b4574979072d509fcc2cc33c47fe4dfe3291f4b3359294948004fd",
    "Content/Items/LiquifiedAPM.uasset": "0da0afa96076b17e94661915e5d662d4dba3583967efadd353e7f97fcd8c1957",
    "Content/Items/Recipe_LiquifiedAPM.uasset": "93e0018ad11c12b28581839578009124cd0e9bf3bfe73cb2300a41bca2817d00",
    "Content/Recipes/Recipe_MercerSphere.uasset": "f800f04c744294429703fb3562b9336476bd2b7b50542621eb905a69ec165981",
    "Content/Recipes/Recipe_Somersloop.uasset": "d0ddc12e84485af4f35b453bbdf9f2cde07d8ef50f093a80811a46b97c32e46c",
    "Content/Schematics/MercerSphere.uasset": "b14703f7a42f671a8f154404d4bc35be85bc0751541a8cec36d0cdd51d26dbab",
    "Content/Schematics/Somersloop.uasset": "61cf115fb90ad7fd8b6b219112e4906a4022867c2e3a35e12ea0ba7de52915ed"
}


def verify_assets():
    actual = {x.relative_to(ROOT).as_posix(): sha(x.read_bytes())
              for x in (ROOT/"Content").rglob("*.uasset")}
    check(actual == ASSETS, "Blueprint changes require a new cook")


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def get(b, p):
    return struct.unpack_from("<I", b, p)[0]


def pack_id(name):
    return struct.pack("<Q", CityHash64(name.lower().encode("utf-16le")))


def rename(data):
    return data.replace(OLD.encode(), MOD.encode())


def batch(data, pos):
    """Update the serialized ASCII name batch, including the FName lookup hashes."""
    n = get(data, pos)
    start = pos + 16 + 10 * n
    cursor = start
    result = []
    for i, length in enumerate(struct.unpack_from(f">{n}H", data, pos + 16 + 8*n)):
        name = bytes(data[cursor:cursor+length])
        check(name.isascii() and length < 32768, "Unsupported name")
        new = rename(name)
        if new != name:
            h = pos + 16 + 8*i
            check(struct.unpack_from("<Q", data, h)[0] == CityHash64(name.lower()), "Name hash")
            struct.pack_into("<Q", data, h, CityHash64(new.lower()))
            data[cursor:cursor+length] = new
        result.append(name.decode())
        cursor += length
    check(cursor == start + get(data, pos+4), "Name length")
    return result, cursor


def port_zen(raw):
    data = bytearray(raw)
    check(get(data, 0) == 1 and get(data, 52) == 3 and get(data, 60) == 1009, "Unexpected Zen format")
    names, end = batch(data, 72 + get(data, 68)*20)
    batch(data, get(data, 48))
    name = names[get(data, 8)]
    check(name.startswith("/"+OLD+"/"), "Unknown package")
    # These seven versioned packages have an empty bulk map. Supply a zero
    # padding length before its size for the CL 588266 reader.
    check(end+8 == get(raw, 24) and data[end:end+8] == bytes(8), "Non-empty bulk map")
    data[end:end] = bytes(8)
    for offset in (4, 24, 28, 32, 36, 40, 44, 48):
        struct.pack_into("<I", data, offset, get(raw, offset)+8)
    check(data[get(data, 4):] == raw[get(raw, 4):], "Object data changed")
    return name, bytes(data)


def port_store(header, remap):
    """Rebuild the ordered package store and translate internal imports."""
    check(get(header, 4) == 3 and get(header, 16) == 7, "Unexpected store")
    entries = []
    for i in range(7):
        old_id = header[20+8*i:28+8*i]
        p = 80 + 16*i
        count, offset, shaders, _ = struct.unpack_from("<4I", header, p)
        check(not shaders, "Shader map present")
        imports = []
        for j in range(count):
            k = p + offset + j*8
            dep = header[k:k+8]
            imports.append(remap.get(dep, dep))
        entries.append((remap[old_id], imports))
    entries.sort(key=lambda entry: int.from_bytes(entry[0], "little"))
    data = bytearray(header)
    data[8:16] = remap[header[8:16]]
    cursor = 192
    for i, (new_id, imports) in enumerate(entries):
        data[20+8*i:28+8*i] = new_id
        p = 80 + i*16
        struct.pack_into("<4I", data, p, len(imports), cursor-p, 0, 0)
        for dep in imports:
            data[cursor:cursor+8] = dep
            cursor += 8
    check(cursor == 80+get(header, 76), "Store size mismatch")
    return bytes(data)


def port_io(toc, cas, decode):
    check((toc[16], get(toc, 20), get(toc, 24), get(toc, 28), get(toc, 44)) ==
          (5, 144, 8, 8, 65536), "Unexpected TOC")
    remap = {pack_id(OLD+STEM): pack_id(MOD+STEM)}
    chunks = {}
    ids = []
    # One block per chunk. Offsets below apply only to the SHA-pinned archive.
    for i in range(8):
        p = 240 + 10*i
        index = int.from_bytes(toc[p:p+5], "big") // 65536
        ids.append(index)
        block = 348 + 12*index
        offset = int.from_bytes(toc[block:block+5], "little")
        length = int.from_bytes(toc[block+5:block+8], "little")
        size = int.from_bytes(toc[block+8:block+11], "little")
        raw = cas[offset:offset+length]
        if toc[block+11]:
            raw = decode(raw, size)
        meta = 915 + i*33
        check(blake3(raw).digest()[:20] == toc[meta:meta+20], "Original chunk hash")
        if index == 7:
            store = raw
        else:
            name, chunks[index] = port_zen(raw)
            remap[pack_id(name)] = pack_id(name.replace(OLD, MOD))
    chunks[7] = port_store(store, remap)
    # Discard the old perfect hash and use the standard chunk lookup fallback.
    out = bytearray(rename(toc[:320] + toc[348:]))
    out[56:64] = remap[toc[56:64]]
    out[80] = 8
    for off in (84, 96):
        struct.pack_into("<I", out, off, 0)
    payload = bytearray()
    for i, index in enumerate(ids):
        key = 144 + i*12
        out[key:key+8] = remap[toc[key:key+8]]
        b = chunks[index]
        p = 245 + i*10
        out[p:p+5] = len(b).to_bytes(5, "big")
        q = 320 + index*12
        out[q:q+12] = len(payload).to_bytes(5, "little") + len(b).to_bytes(3, "little")*2 + b"\0"
        h = 887 + i*33
        out[h:h+33] = blake3(b).digest()[:20] + bytes(13)
        payload.extend(b)
        payload.extend(bytes(-len(payload) % 16))
    return bytes(out), bytes(payload)


def port_pak(src, decode):
    """Retain the four original relative paths, write new uncompressed v11 records."""
    registry = bytearray(decode(src[73:1717], 4086))
    batch(registry, 24)
    bodies = [registry] + [(ROOT/"Config"/name).read_bytes() for name in
                           ("AccessTransformers.ini", "Alpakit.ini", "PluginSettings.ini")]
    data = bytearray()
    entries = bytearray()
    for body in bodies:
        n = len(body)
        entries.extend(struct.pack("<III", 0xe0000000, len(data), n))
        data.extend(struct.pack("<QQQI20sBI", 0, n, n, 0, hashlib.sha1(body).digest(), 0, 0))
        data.extend(body)
    by_hash = bytearray(src[2236:2396])
    by_name = bytearray(src[2396:2530])
    for offset in (24, 36, 48, 99, 119, 146):
        struct.pack_into("<I", by_hash, offset, get(by_hash, offset)-4)
    for offset in (83, 103, 130):
        struct.pack_into("<I", by_name, offset, get(by_name, offset)-4)
    primary = bytearray(rename(src[2034:2176]))
    primary.extend(struct.pack("<I", len(entries)) + entries + bytes(4))
    off = len(data) + len(primary)
    for idx, table in ((66, by_hash), (106, by_name)):
        struct.pack_into("<QQ20s", primary, idx, off, len(table), hashlib.sha1(table).digest())
        off += len(table)
    footer = bytearray(src[2530:])
    struct.pack_into("<QQ20s", footer, 25, len(data), len(primary), hashlib.sha1(primary).digest())
    return bytes(data + primary + by_hash + by_name + footer)


def make_decoder(path):
    lib = ctypes.CDLL(str(path.resolve()))
    def decode(src, size):
        buf = ctypes.create_string_buffer(size)
        result = lib.OodleLZ_Decompress(src, len(src), buf, size, 1, 0, 0, None, 0, None, None, None, 0, 3)
        check(result == size, "Decompression failed")
        return buf.raw
    return decode


def build(archive, library, dest):
    check(len(OLD) == len(MOD), "This port needs equal-width names")
    check(sha(archive.read_bytes()) == ORIGINAL, "Expected upstream Windows 1.2.3")
    verify_assets()
    decode = make_decoder(library)
    with zipfile.ZipFile(archive) as z:
        stem = PREFIX + OLD + STEM
        toc, cas = port_io(z.read(stem+".utoc"), z.read(stem+".ucas"), decode)
        pak = port_pak(z.read(stem+".pak"), decode)
    check(all(OLD.encode() not in b for b in (pak, toc, cas)), "Stale namespace")
    stem = PREFIX + MOD + STEM
    files = {stem+".pak":pak, stem+".utoc":toc, stem+".ucas":cas}
    for name in (MOD+".uplugin", "LICENSE", "Resources/Icon128.png", "NOTICE.txt", "Config/"+MOD+".ini"):
        files[name] = (ROOT/name).read_bytes()
    dest.mkdir(exist_ok=True, parents=True)
    version = json.loads(files[MOD+".uplugin"])["SemVersion"]
    for name, prefix in ((MOD+".zip","Windows/"), (MOD+"-"+version+"-Windows.zip",MOD+"/")):
        path = dest/name
        with zipfile.ZipFile(path, "x") as z:
            for key in sorted(files):
                info = zipfile.ZipInfo(prefix+key, (2026,12,23,0,0,0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, files[key])
        print(sha(path.read_bytes()), path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--oodle", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT/"dist")
    args = parser.parse_args()
    build(args.archive, args.oodle, args.out)
