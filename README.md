# PoE2 Leveling Assistant

A small always-on-top helper for the Path of Exile 2 campaign. It shows the next area and objectives from the included guide, remembers your progress, and can follow area changes from the game's `Client.txt` log.

## For players: use the EXE

Download `PoE2_Leveling_Assistant.exe` from the [latest release](https://github.com/MathieuBourlion/poe2-woah-helper/releases/latest). Put it in any folder and double-click it to start. You do **not** need Python, a terminal, or the rest of this repository.

The app saves its settings and progress in `%APPDATA%\PoE2Assistant`, so replacing the EXE will not reset your campaign progress.

When Windows shows a SmartScreen warning for an unsigned download, select **More info** and then **Run anyway** only if you got the EXE from a source you trust.

## How to use it

1. Start the EXE. The helper stays above the game window.
2. Click the gear button, then choose **Select Client.txt** to enable automatic area detection. The usual log file is in the Path of Exile 2 installation folder, under `logs\Client.txt`.
3. Check off objectives as you complete them. Progress is saved automatically.
4. Press `F8` to show or hide the helper. Use the corner grip to resize it, or the gear menu to lock the window and change options.

English and French are available in the settings window.

## Building the EXE (maintainers)

Requirements: Windows and Python 3. Python only needs to be installed on the computer that builds the app.

1. Run `Build_EXE.bat`.
2. Wait for the build to finish. It installs PyInstaller if it is not already available for the current Python installation.
3. The standalone app is created at `dist\PoE2_Leveling_Assistant.exe`.
4. Test that EXE, then share that single file with players.

`Launch.bat` starts the built EXE for local convenience. It intentionally no longer runs `assistant.py`; use the EXE so local testing matches what players receive.

Every push or merge to `main` also builds a Windows EXE and publishes a GitHub release automatically. Check the repository's Actions tab if a new release does not appear; the workflow needs permission to write repository contents.

## Project files

- `assistant.py` — application source code.
- `guide.json` — campaign guide content in English and French.
- `Build_EXE.bat` — creates the distributable Windows EXE.
- `assistant.ico` and `logo.png` — bundled application assets.

The game log is read-only. The helper does not inject into the game or modify its files.
