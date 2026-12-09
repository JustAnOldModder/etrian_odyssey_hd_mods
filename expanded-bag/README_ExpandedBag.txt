=====================================================================
 ETRIAN ODYSSEY HD - EXPANDED ITEM BAG (60 -> 120 slots)
=====================================================================

WHAT IT DOES
  Raises the shared item bag from 60 slots to 120. Buying, picking up,
  normal saves and quick saves all work with the larger bag. It also
  fixes the on-screen labels so they show the new size:
    - Menu > Items > Inventory header ("Item 110 / 120")
    - Inn item storage counter (3-digit numbers are no longer cut off)
    - The equip-swap warning text ("... 120 item limit")

  The maximum is 120 items. The bag cannot be made larger than that.

  Made for the Steam PC version (Unity 2020.3.1f1). Other versions and
  game updates will not work.

  COMPATIBILITY: this mod works on its own and together with the
  "Smart Auto-Battle Targeting" mod, in any install order. Each mod
  installs and removes only its own changes.


HOW IT WORKS
  This mod does not contain any game files. It contains small patch
  files, and the installer applies them to YOUR copy of the game. It
  checks that the game files are exactly the expected ones before
  changing anything, keeps backups (.bak files), and checks the result
  afterwards. If anything is not as expected, it stops without changing
  the game.

  No other software (such as Python) is needed. It uses PowerShell,
  which is built into Windows.


BEFORE YOU START
  1. Close the game completely.
  2. BACK UP YOUR SAVE FILES (the EOHD_game00.bin, EOHD_game01.bin ...
     files). Copy them somewhere safe.
  3. Find your game folder. On Steam: right-click the game > Manage >
     Browse local files. It is usually:
       C:\Program Files (x86)\Steam\steamapps\common\EOHD
     This is the folder that contains "Etrian Odyssey.exe".
  4. The game files must be unmodified (apart from the Smart Auto-Battle
     mod, which is fine). If you used older versions of this mod or
     other mods, first use Steam > right-click the game > Properties >
     Installed Files > "Verify integrity of game files".


INSTALLING
  1. Copy these into the game folder, next to "Etrian Odyssey.exe":
         Install_ExpandedBag.bat
         Uninstall_ExpandedBag.bat
         EOHD_ExpandedBag  (the whole folder)
  2. Double-click Install_ExpandedBag.bat.
  3. Wait for "Done." (the first run can take up to a minute because one
     game file is large). Press any key to close the window.
  4. Start the game and load your save. The bag now holds 120 items.

  If Windows SmartScreen or your antivirus warns about the .bat file,
  you can open it in Notepad to see exactly what it does: it only runs
  the patch.ps1 script in the EOHD_ExpandedBag folder, which is also
  plain text.


UNINSTALLING
  Option A - Steam (removes ALL mods):
    Steam > right-click the game > Properties > Installed Files >
    "Verify integrity of game files".

  Option B - the included uninstaller:
    Double-click Uninstall_ExpandedBag.bat in the game folder. This
    removes only this mod; the Smart Auto-Battle mod, if installed,
    keeps working. Afterwards you may delete the .bat files and the
    EOHD_ExpandedBag folder.

  BEFORE UNINSTALLING: if your bag holds more than 60 items, store the
  extras at the inn first (see warnings).


WARNINGS - PLEASE READ
  * BACK UP YOUR SAVES. This mod changes how the item bag is saved.
    Always keep a copy of your saves from before you installed it.

  * Do not load a save that has more than 60 items on a game without
    this mod. Extra items may be lost or the save may fail to load.
    Before uninstalling, move the extra items to inn storage so the bag
    holds 60 or fewer.

  * This mod only works with the exact game version it was made for.
    Game updates and "Verify integrity of game files" restore the
    original files and remove the mod. After a game update the installer
    will refuse to run (it will say GameAssembly.dll is not a version it
    knows). Wait for an updated version of the mod.

  * Do not delete the .bak files while the mod is installed. They are
    used when uninstalling. (GameAssembly.dll.bak is shared with the
    Smart Auto-Battle mod; leave it in place.)

  * This is an unofficial mod. It is not made or supported by the
    game's developers or publisher. Use at your own risk. The game has
    no online play, and achievements have been tested and work.

  * If the game shows a black screen or crashes on start-up: run
    Uninstall_ExpandedBag.bat (or Verify integrity of game files), then
    install again. The game's log file is at
       C:\Users\<you>\AppData\LocalLow\<company folder>\<game folder>\Player.log
    and the error is near the end of it.
