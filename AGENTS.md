# Working on this project

This is a small personal project shared with friends. One contributor is new to programming and GitHub, so make every change easy to understand, review, and undo. Prefer a small, clear improvement over a clever or wide-ranging rewrite.

## Who this file is for

These are instructions for coding assistants and anyone making changes from a local copy of the repository. A friend who only wants to suggest or make a small text change should start with [`CONTRIBUTING.md`](CONTRIBUTING.md); it explains the GitHub website workflow without assuming developer experience.

## Quick rules

- Use plain language in commit messages, pull requests, and explanations. Say what changed and how someone can check it.
- Change only what is needed for the request. Do not tidy unrelated files at the same time.
- Never delete, overwrite, or "fix" another person's unfinished work. Pause and coordinate if a file already has uncommitted changes.
- If a choice could affect saved progress, the guide format, or how the app starts, ask before making it.

## Before changing things

- Check `git status` first. Read the relevant code or guide data before editing it.
- Keep each change focused. Avoid unrelated cleanup or broad rewrites while fixing a specific issue.
- If someone else has uncommitted work in a file, do not overwrite or discard it. Coordinate before editing the same area.
- Prefer straightforward Python and small functions over clever abstractions. Add a comment only when it explains a non-obvious decision, not code that already explains itself.

## Making changes

- Keep the app usable on the Windows setup described by `Build_EXE.bat` and `Launch.bat`.
- Treat `guide.json` as user-facing, structured content: preserve its existing shape, validate edits, and keep English/French text and task metadata aligned. Do not casually reformat the whole file.
- Treat the game log as read-only input. Keep saved progress and settings in the user's app-data directory; do not move personal state into the repository.
- Do not add dependencies unless the change needs them. If one is added, document how to install it and update the build instructions.
- Do not commit generated build output, caches, local settings, or unrelated ZIPs unless the change specifically requires a distributable artifact.

## Checking work

- For a code or guide change, run the relevant lightweight checks when available, and manually check the affected behavior when practical. Say exactly what was checked.
- After every app code or guide change, rebuild the local EXE with `Build_EXE.bat` so `Launch.bat` runs the latest version for testing. Clearly report whether the build worked; never claim it did if it was not run.
- For changes that affect packaging, run `Build_EXE.bat` and report whether it succeeded. Do not claim checks were run if they were not.
- Review `git diff` before committing. Confirm the change contains only intended files and no secrets, personal logs, or local progress data.

## Commits and pushes

- Commit each finished, coherent change. Use a short, descriptive message that says what changed, for example `Fix area detection for returning to towns` or `Add aliases for guide headings`.
- Push bug fixes, new features, feature improvements, and useful documentation changes so collaborators can use and review them.
- Push the current branch to its configured upstream. Do not force-push, rewrite shared history, or include another person's unrelated working changes in a commit.
- If a push is unavailable or fails, say so clearly and leave the commit ready to push.

## Working with friends

- Explain behavior changes in plain language and call out anything collaborators need to update or know. Avoid unexplained abbreviations such as "PR"; write "pull request (PR)" the first time when speaking to beginners.
- Ask before making a breaking change to saved progress, guide data format, or how the app is launched.
- Prefer a small reviewable change over polishing everything around it. Keep the tone friendly and the process lightweight.
