# Project working rules

This is a small personal project shared with friends. Keep the workflow relaxed, the code understandable, and changes easy to review.

## Before changing things

- Check `git status` and read the relevant code or guide data before editing.
- Keep each change focused. Avoid unrelated cleanup or broad rewrites while fixing a specific issue.
- If someone else has uncommitted work in a file, do not overwrite or discard it. Coordinate before editing the same area.
- Prefer straightforward Python and small functions over clever abstractions. Add comments when they explain a non-obvious decision, not what the code already says.

## Making changes

- Keep the app usable on the Windows setup described by `Build_EXE.bat` and `Launch.bat`.
- Treat `guide.json` as user-facing content and structured data: preserve its schema, validate edits, and keep English/French text and task metadata aligned.
- Treat the game log as read-only input. Keep saved progress and settings in the user's app-data directory; do not move personal state into the repository.
- Do not add dependencies unless the change needs them. If one is added, document how to install it and update the build instructions.
- Do not commit generated build output, caches, local settings, or unrelated ZIPs unless the change specifically requires a distributable artifact.

## Checking work

- For a code or guide change, run the relevant lightweight checks when available, and manually check the affected behavior when practical.
- After every app code or guide change, rebuild the local EXE with `Build_EXE.bat` so `Launch.bat` runs the latest version for testing. Report any build failure clearly.
- For changes that affect packaging, run `Build_EXE.bat` and report whether it succeeded. Do not claim checks were run if they were not.
- Review `git diff` before committing. Make sure the change contains only intended files and does not include secrets, personal logs, or local progress data.

## Commits and pushes

- Commit each finished, coherent change. Use a short, descriptive message that says what changed, for example `Fix area detection for returning to towns` or `Add aliases for guide headings`.
- Push commits for bug fixes, new features, and feature improvements so collaborators can use and review them. Push documentation or maintenance changes when they are part of that work or useful to the shared project.
- Push the current branch to its configured upstream. Do not force-push, rewrite shared history, or include another person's unrelated working changes in a commit.
- If a push is unavailable or fails, say so clearly and leave the commit ready to push.

## Working with friends

- Explain behavior changes in plain language and call out anything collaborators need to update or know.
- Ask before making a breaking change to saved progress, guide data format, or how the app is launched.
- Prefer a small reviewable change over polishing everything around it. Keep the tone friendly and the process lightweight.
