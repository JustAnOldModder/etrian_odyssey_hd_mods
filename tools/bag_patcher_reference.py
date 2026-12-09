#!/usr/bin/env python3
"""
Etrian Odyssey HD - item bag size patcher (EXPERIMENTAL, v3)

Raises the shared item bag (and the matching 'treasure' list) from 60 slots to N,
INCLUDING saving and loading.

How saving works here: the save file has a fixed layout with exactly 60 bag slots, and
changing that layout is not practical. Item IDs are small (max 4513), so v3 stores two
bag slots in each 32-bit save entry: slot i in the low 16 bits, slot i+60 in the high
16 bits. Two tiny routines (written over unused obfuscator decoy methods) pack/unpack
the bag when the game copies it to/from the save structure. The save file format and
size are unchanged. Old 60-slot saves load fine. Saves made with this patch are NOT
meant to be loaded by an unpatched game.

Usage:
    python eo_bag_patch.py "C:\\Path\\To\\Game\\GameAssembly.dll" 120
    python eo_bag_patch.py "C:\\Path\\To\\Game\\GameAssembly.dll" --revert

N must be 61..120 (120 is the most the save packing can hold).
A backup GameAssembly.dll.bak is made first (once). Works only on the exact build the
offsets were taken from; everything is verified before anything is written.
"""
import sys, shutil, os

SITES = [  # (file offset of the immediate, width in bytes)
  # (file offset of the immediate, width in bytes)
    (0x8EB30A, 1),
    (0x8EB85B, 4),
    (0x8EBEFE, 1),
    (0x900271, 1),
    (0xA0862C, 1),
    (0xA15DBE, 1),
    (0x11E71CD, 4),
    (0x11E7BF8, 4),
    (0x11E7C71, 4),
    (0x11E8CAA, 4),
    (0x11E8D0F, 1),
    (0x11E930F, 4),
    (0x11E9557, 4),
    (0x11E9590, 1),
    (0x11E9FFB, 4),
    (0x11EA5F6, 4),
    (0x11EA746, 4),
    (0x11EA7AB, 1),
    (0x11EB0EC, 4),
    (0x11EB222, 1),
    (0x11EB458, 4),
    (0x11EB6F6, 4),
    (0x11EBBC8, 4),
    (0x11EBC41, 4),
    (0x11ED6AD, 4),
    (0x11ED776, 4),
    (0x11EE171, 4),
    (0x11EE216, 4),
    (0x11F6519, 4),
    (0x11F6A5A, 1),
    (0x11F6B68, 1),
    (0x11F6FE8, 4),
    (0x11F70C7, 4),
    (0x11F79C9, 1),
    (0x11F8BD8, 1),
    (0x11F9887, 1),
    (0x11F9D32, 4),
    (0x11FACFF, 4),
    (0x11FAFF8, 1),
    (0x11FBA84, 4),
    (0x11FBB2B, 1),
    (0x11FBEAF, 4),
    (0x11FC6A8, 4),
    (0x11FC787, 4),
    (0x11FCAD7, 1),
    (0x11FCC97, 1),
    (0x11FEB54, 1),
    (0x11FF558, 4),
    (0x11FF637, 4),
    (0x11FFFD2, 4),
    (0x1200E27, 1),
    (0x1201297, 1),
    (0x12017D6, 4),
    (0x1201957, 1),
    (0x159F33E, 4),
    (0x15A0997, 1),
    (0x15A1D7E, 4),
    (0x15A212E, 4),
    (0x1691A22, 4),
    (0x1691A94, 4),
    (0x1A25D19, 1),
    (0x1A26089, 1),
    (0x1A26649, 1),
    (0x1A2674E, 1),
    (0x1A26EC9, 1),
    (0x1A279A9, 1),
    (0x1A29AE0, 4),
    (0x1A29FD0, 1),
    (0x1A2A15D, 1),
    (0x1A2A21E, 1),
    (0x1A2A35D, 1),
    (0x1A2D450, 1),
    (0x1A2DC6A, 1),
    (0x1A2DD39, 1),
    (0x1A2E3FD, 1),
    (0x1A2F332, 1),
    (0x1A2FDBE, 1),
    (0x1A3062F, 1),
    (0x1E8A3EC, 1),
    (0x1E8B410, 4),
    (0x1E8B491, 1),
    (0x1E8B499, 1),
    (0x1E8BCB1, 4),
    (0x1E8BD21, 1),
    (0x1E8BD27, 1),
    (0xE317443, 1),
    (0xE317506, 1),
    (0xE374A11, 1),
    (0xE3C9C22, 1)
]
ORIG = 60
# (file offset, original bytes, patched bytes)
CAVES = [  # pack / unpack routines, over unused decoy methods
    (0x9F6990, "48895c2408574883ec20488bfa488bd9488b124885d20f847c0000004883c2104533c0e808449c01488b174885d27468488b42184885c0745f837818007e3c9048",
     "4c8b42184c8b49184531d24d39c2733031c04d39ca730a428b44912025ffff00004f8d1c024d39cb730c468b5c992041c1e3104409d8428944922049ffc2ebcbc3"),
    (0x9F6D70, "48895c2408574883ec20488bfa488bd9488b124885d20f847c0000004883c2104533c0e8b8319c01488b174885d27468488b42184885c0745f83",
     "4c8b41184c8b4a184531d24d39c27329428b4491204d39ca7309440fb7d846895c92204f8d1c024d39cb7308c1e8104289449a2049ffc2ebd2c3")
]
CALLS = [  # rel32 of the 4 save-copy Array.Copy calls -> redirected to the routines
    (0x1D74D8E, "5e34a6ff", "fe1bc8fe"),
    (0x1D74F7D, "6f32a6ff", "0f1ac8fe"),
    (0x1D753EE, "fe2da6ff", "7e19c8fe"),
    (0x1D7573D, "af2aa6ff", "2f16c8fe")
]

def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    path = sys.argv[1]
    revert = sys.argv[2] == "--revert"
    if revert:
        new = ORIG
    else:
        new = int(sys.argv[2])
        if not 61 <= new <= 120:
            sys.exit("N must be between 61 and 120")
    with open(path, "rb") as f:
        data = bytearray(f.read())
    # --- verify everything first ---
    cur = set(int.from_bytes(data[off:off+w], "little") for off, w in SITES)
    if not all(ORIG <= v <= 127 for v in cur):
        sys.exit("Offsets don't match this DLL (found values %s). Wrong game build? Nothing changed." % sorted(cur))
    for off, orig, patched in CAVES:
        o, p = bytes.fromhex(orig), bytes.fromhex(patched)
        if bytes(data[off:off+len(o)]) not in (o, p):
            sys.exit("Code at 0x%X is not what I expect. Wrong game build? Nothing changed." % off)
    for off, orig, patched in CALLS:
        if bytes(data[off:off+4]) not in (bytes.fromhex(orig), bytes.fromhex(patched)):
            sys.exit("Call at 0x%X is not what I expect. Wrong game build? Nothing changed." % off)
    bak = path + ".bak"
    if not os.path.exists(bak):
        shutil.copy2(path, bak); print("Backup written:", bak)
    # --- apply ---
    for off, w in SITES:
        data[off:off+w] = new.to_bytes(w, "little")
    for off, orig, patched in CAVES:
        b = bytes.fromhex(orig if revert else patched)
        data[off:off+len(b)] = b
    for off, orig, patched in CALLS:
        data[off:off+4] = bytes.fromhex(orig if revert else patched)
    with open(path, "wb") as f:
        f.write(data)
    if revert:
        print("Reverted: bag size 60, save hooks removed (%d number edits, %d routines, %d calls)." % (len(SITES), len(CAVES), len(CALLS)))
    else:
        print("Patched: bag size %d (%d number edits, %d save routines, %d redirected calls)." % (new, len(SITES), len(CAVES), len(CALLS)))

if __name__ == "__main__":
    main()
