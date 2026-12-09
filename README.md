# Etrian Odyssey HD mods (Steam PC, Unity 2020.3.1f1 / IL2CPP)

Three small, independent mods. None of them contains game files or game code
copied from the game: each is a set of byte patches that an installer
(`.bat` + PowerShell script, no other software needed) applies to the user's own copy of the game,
after verifying that the target bytes/hashes are exactly the expected ones.
Each installer makes a `.bak` backup, can be undone with the matching `Uninstall` script, and the three can be installed together or separately.

| Mod | Folder | What it does |
|---|---|---|
| Expanded Item Bag | `expanded-bag/` | Item bag 60 -> 120 slots (code constants + UI text/layout assets) |
| Smart Auto-Battle Targeting | `smart-auto-battle/` | Auto-Battle focuses the weakest enemy instead of a random one |
| Free Rest | `free-rest/` | Guild "Rest" (skill-point reset) no longer costs 5 levels |

## Contents / how to read it
- `*/EOHD_*/patch.ps1` - the installer logic (readable PowerShell). It only opens `GameAssembly.dll` (and, for the bag mod, three asset files), checks bytes/hashes, writes the patch, verifies, and rolls back on mismatch. It makes **no network access** and runs nothing else.
- `*/EOHD_*/edits.txt` - every byte edit: `mod|file offset (hex)|original bytes|new bytes`.
- `*/README_*.txt` - end-user instructions.
- `tools/` - reference Python patchers and the assembly source / emulation test used to build the Smart Auto-Battle routine.
- `PATCH_NOTES.md` - what each edit does and how it was found.

## Building the release zips
Zip the contents of each mod folder (the two `.bat` files, the `README_*.txt` and the `EOHD_*` folder).

## Not affiliated
Fan-made, unofficial; not affiliated with or endorsed by ATLUS/SEGA. No game assets are distributed - the bag mod ships binary *deltas* (differences) that only work on the original files from a legitimate copy of the game.
