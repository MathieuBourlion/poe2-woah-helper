# poe2-woah-helper

A small always-on-top helper for the Path of Exile 2 campaign. It shows the next area and objectives from the included guide, remembers your progress, and can follow area changes from the game's `Client.txt` log.

## Want to help?

You do not need to be a developer to contribute. You can suggest a missing objective, correct a translation, report a problem, or edit a small piece of guide text right from the GitHub website. Start with [the beginner contribution guide](CONTRIBUTING.md).

## For players: use the EXE

Download `PoE2_Leveling_Assistant.exe` from the [latest release](https://github.com/MathieuBourlion/poe2-woah-helper/releases/latest). Put it in any folder and double-click it to start. You do **not** need Python, a terminal, or the rest of this repository.

The app saves its settings and progress in `%APPDATA%\PoE2Assistant`, so replacing the EXE will not reset your campaign progress.

When Windows shows a SmartScreen warning for an unsigned download, select **More info** and then **Run anyway** only if you got the EXE from a source you trust.

## How to use it

1. Start the EXE. In setup, choose your language and whether you use **Steam** or **Standalone**. Search for the installation or browse to the Path of Exile 2 game folder, then select **Finish setup**. If the game is not installed yet, choose **Continue without detection** and return to **Settings → Setup / Welcome** later.

   ![Welcome screen with language, installation type, and game folder options](docs/setup.png)

2. If you haven't launched the game yet, the log may not exist. poe2-woah-helper remembers the chosen folder and waits for `logs\Client.txt` to appear; launch the game once and it will connect automatically. If the folder could not be found, search again or browse for it in setup. You can also select an existing `Client.txt` directly in settings.
3. The helper stays above the game. Choose an area from the dropdown or use Previous and Next, and check objectives as you complete them. Progress is saved automatically.

   ![Campaign overlay showing The Manor Ramparts objectives and area navigation](docs/overlay.png)

4. Press `F8` to show or hide the helper. Use the lock button beside the gear to prevent accidental moves or resizing; click it again to unlock the window. Open the gear menu to adjust text size with − and +, opacity, and other settings. With **Fit window to content** enabled, the window adjusts its height up to the screen limit and scrolls longer lists. Turn it off to keep a manual size; dragging the corner grip also turns it off.

   ![Settings window showing guide, automatic area detection, and window fit options](docs/settings.png)

English and French are available in the settings window.

### Regex tool

Expand **Regex tool** below the guide and click a preset name or its copy icon. Paste the copied text into the in-game item search to find boots with movement speed, items with Life, or items with Spirit.

![Expanded Regex tool showing the movement speed, Life, and Spirit presets](docs/regex-tool.png)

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
