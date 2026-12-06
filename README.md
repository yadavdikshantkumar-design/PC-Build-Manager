DIKSHANT KUMAR YADAV - PC BUILD MANAGER
========================================

Project owner / maintainer: Dikshant Kumar Yadav

A personal Windows desktop tool for tracking PC component prices, calculating build totals,
maintaining a hardware catalogue, and running preliminary compatibility checks.

CURRENT BUILD PRELOADED
-----------------------
- 2 x EVM DDR5 8GB @ Rs 10,749 each
- AMD Ryzen 5 8500G @ Rs 15,100
- MSI PRO A620M-E @ Rs 6,598
- Ant Value Tempered_Glass CV200 Mid-Tower @ Rs 2,869
- Ant Esports VS500L @ Rs 2,199

Initial total: Rs 48,264
Default budget: Rs 80,000

RUN
---
Requires Python 3.10+:
    py pc_build_manager.py

BUILD A WINDOWS EXE
-------------------
On Windows with Python installed:
1. Run build_exe.bat.
2. It installs PyInstaller and packages the application.
3. The EXE appears in dist\DikshantPCBuildManager.exe.

The app stores its database in:
    %APPDATA%\PCBuildManager

NOTES AND LIMITATIONS
---------------------
- This is an expandable starter catalogue, not a complete list of every component ever released.
- Compatibility checks use entered specifications. Missing data is reported as unknown, not guessed.
- The checker does not automatically verify BIOS revisions, RAM QVL, GPU dimensions, cooler clearance,
  PSU quality, connector pinouts or manufacturer revisions.
- Verify exact specifications against manufacturer documentation before buying.
- The VS500L wattage is prefilled as 500W based on model naming; verify the actual PSU label.
- Prices are manually editable and are not live retailer prices.

The source is kept readable and editable for future maintenance.
