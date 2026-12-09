=====================================================================
 ETRIAN ODYSSEY HD - FREE REST (NO LEVEL LOSS)
=====================================================================

WHAT IT DOES
  In the Guild, "Rest" lets you reset a hero's skill points and
  respend them, but normally costs 5 levels. With this mod, Rest costs
  NO levels: the hero keeps their level, all skill points they had
  spent are refunded, and you can allocate them again.

  NOTE: the in-game description still says "...in exchange for losing
  5 levels." That is only text; the cost is gone.

  Made for the Steam PC version (Unity 2020.3.1f1). Other versions and
  game updates will not work.

  COMPATIBILITY: works on its own and together with "Expanded Item Bag"
  and "Smart Auto-Battle Targeting", in any install order. Each mod
  installs and removes only its own changes.


HOW IT WORKS
  The mod contains no game files, only a 2-byte patch that the installer
  applies to YOUR copy of GameAssembly.dll. It checks the bytes first
  and changes nothing if they are not what it expects. A backup is made
  (GameAssembly.dll.bak). No Python needed; PowerShell is built into
  Windows.


BEFORE YOU START
  1. Close the game completely.
  2. Back up your save files, to be safe. This mod does not change
     saves, and saves made with it load fine on the original game.
  3. Find your game folder (Steam > right-click the game > Manage >
     Browse local files). It contains "Etrian Odyssey.exe".
  4. If you used other mods or older versions, first use Steam >
     Properties > Installed Files > "Verify integrity of game files".


INSTALLING
  1. Copy these into the game folder, next to "Etrian Odyssey.exe":
         Install_FreeRest.bat
         Uninstall_FreeRest.bat
         EOHD_FreeRest   (the whole folder)
  2. Double-click Install_FreeRest.bat and wait for "Done".
  3. Start the game.


UNINSTALLING
  Double-click Uninstall_FreeRest.bat, or use Steam's "Verify integrity
  of game files". Other mods you installed stay as they are.


WARNINGS
  - Game updates replace GameAssembly.dll and remove the mod; reinstall
    only after checking for a new version of the mod.
  - Use at your own risk. Back up your saves.
