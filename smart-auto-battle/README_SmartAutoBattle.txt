=====================================================================
 ETRIAN ODYSSEY HD - SMART AUTO-BATTLE TARGETING
=====================================================================

WHAT IT DOES
  Normally Auto-Battle attacks a random enemy. With this mod, the whole
  party focuses a single enemy: the one that is "weakest", worked out as

        HP  x  physical Defense  x  (100 / R)

  where R is the enemy's best physical resistance (the lowest of its
  slash, thrust and shock damage percentages; 100 = no resistance).
    - An enemy that takes 50% damage counts as twice as tough.
    - An enemy that takes 80% damage counts as 1.25 times as tough.
    - Weaknesses (more than 100% damage) are ignored.
    - The resistance multiplier is capped at x10.
  If two enemies tie, the leftmost one is chosen.

  The calculation is redone at the start of every auto-battle turn, so
  when the target dies everyone moves on to the next weakest enemy.
  Only your party's Auto-Battle is affected. Manual commands and enemy
  behavior are unchanged.

  Made for the Steam PC version (Unity 2020.3.1f1). Other versions and
  game updates will not work.

  COMPATIBILITY: this mod works on its own and together with the
  "Expanded Item Bag" mod, in any install order. Each mod installs and
  removes only its own changes.


HOW IT WORKS
  This mod does not contain any game files. It contains a tiny patch,
  and the installer applies it to YOUR copy of the game. It checks that
  GameAssembly.dll is exactly the expected file before changing
  anything, keeps a backup (GameAssembly.dll.bak), and checks the result
  afterwards. If anything is not as expected, it stops without changing
  the game.

  No other software (such as Python) is needed. It uses PowerShell,
  which is built into Windows.


BEFORE YOU START
  1. Close the game completely.
  2. Back up your save files (the EOHD_game00.bin ... files), to be
     safe. This mod does not change saves.
  3. Find your game folder. On Steam: right-click the game > Manage >
     Browse local files. It is usually:
       C:\Program Files (x86)\Steam\steamapps\common\EOHD
     This is the folder that contains "Etrian Odyssey.exe".
  4. The game files must be unmodified (apart from the Expanded Item Bag
     mod, which is fine). If you used older versions of this mod or
     other mods, first use Steam > right-click the game > Properties >
     Installed Files > "Verify integrity of game files".


INSTALLING
  1. Copy these into the game folder, next to "Etrian Odyssey.exe":
         Install_SmartAutoBattle.bat
         Uninstall_SmartAutoBattle.bat
         EOHD_SmartAutoBattle  (the whole folder)
  2. Double-click Install_SmartAutoBattle.bat.
  3. Wait for "Done." (it can take a few seconds because the game file
     is large). Press any key to close the window.
  4. Start the game and use Auto-Battle in a fight with several enemies.

  If Windows SmartScreen or your antivirus warns about the .bat file,
  you can open it in Notepad to see exactly what it does: it only runs
  the patch.ps1 script in the EOHD_SmartAutoBattle folder, which is also
  plain text.


UNINSTALLING
  Option A - Steam (removes ALL mods):
    Steam > right-click the game > Properties > Installed Files >
    "Verify integrity of game files".

  Option B - the included uninstaller:
    Double-click Uninstall_SmartAutoBattle.bat in the game folder. This
    removes only this mod; the Expanded Item Bag mod, if installed,
    keeps working. Afterwards you may delete the .bat files and the
    EOHD_SmartAutoBattle folder.


WARNINGS
  * This mod only works with the exact game version it was made for.
    Game updates and "Verify integrity of game files" restore the
    original files and remove the mod. After a game update the installer
    will refuse to run (it will say GameAssembly.dll is not a version it
    knows). Wait for an updated version of the mod.

  * Do not delete GameAssembly.dll.bak while any of the mods is
    installed. It is shared with the Expanded Item Bag mod.

  * This is an unofficial mod. It is not made or supported by the
    game's developers or publisher. Use at your own risk. The game has
    no online play, and achievements have been tested and work.

  * If the game shows a black screen or crashes on start-up: run
    Uninstall_SmartAutoBattle.bat (or Verify integrity of game files),
    then install again. The game's log file is at
       C:\Users\<you>\AppData\LocalLow\<company folder>\<game folder>\Player.log
    and the error is near the end of it.
