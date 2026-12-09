# Patch notes

Analysis was done on the Steam build with Il2CppDumper (class/method names) and a disassembler on `GameAssembly.dll`. File offset = virtual address - 0x180000C00 in `.xtext`.

## Free Rest (`free-rest/EOHD_FreeRest/edits.txt`)
The Guild "Rest" confirmation calls a routine (`CharGrowth`, VA 0x1820dd540) that (1) refunds all spent skill points, (2) computes `levels = level - max(level-5, 1)` and calls `_CalcLevelDown` that many times, (3) resets fortification. A second copy of the loop is in `CharData_RestCharLevel` (VA 0x1820dd4e0).
Patch: the `jle` (0x7E) guarding the level-down loop becomes an unconditional `jmp` (0xEB) in both places:
- file offset 0x20dc909: `7e 1c` -> `eb 1c`
- file offset 0x20dc9a6: `7e 1d` -> `eb 1d`
The skipped path only jumps to the existing cleanup code, so the stack and registers are unchanged.

## Smart Auto-Battle (`smart-auto-battle/EOHD_SmartAutoBattle/edits.txt`)
Two edits: (1) a call site in the auto-battle target picker (file offset 0xb82469) is redirected to (2) a 396-byte routine written into the body of an unused, never-called compiler decoy method (file offset 0x193eee0). The routine scans the live enemies and returns the one with the lowest `HP x physical defense x (100 / best physical resistance)` (ties: leftmost). Source: `tools/autobattle_assembly_source.py` (assembled with Keystone); behaviour tested with Unicorn in `tools/autobattle_emulation_test.py`.

## Expanded Item Bag (`expanded-bag/EOHD_ExpandedBag/`)
- `edits.txt`: constants 60 -> 120 (`3c` -> `78` compares and similar immediates) and a small routine for 16-bit save packing, so saves with up to 120 items load and store correctly.
- `files.txt` + `patches/*.delta`: binary deltas for a UI scene asset, the Addressables `catalog.json` (CRC fields blanked so edited bundles load), the inn menu bundle (wider counter) and the text bundle (label fixes). Each delta only applies to a file with the exact original SHA-256.
- `tools/bag_patcher_reference.py` is the earlier Python version of the same patch.
