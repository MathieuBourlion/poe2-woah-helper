# Helping with poe2-woah-helper

You are welcome here even if you have never programmed or used GitHub. Useful contributions include spotting an incorrect campaign step, improving English or French text, suggesting an easier-to-read label, testing the EXE, and reporting a bug.

If anything below feels unclear, send Mathieu a message with a screenshot or a short description of what happened. That is already helpful.

## The easiest ways to help

### Report a problem or idea

1. Open the project's [Issues page](https://github.com/MathieuBourlion/poe2-woah-helper/issues).
2. Select **New issue**.
3. Give it a short title, such as `Act 2: objective missing in The Lost City`.
4. Describe what you expected, what you saw instead, and how to reproduce it if you know.
5. Add a screenshot if it would help, then select **Submit new issue**.

You can also simply message Mathieu. A rough report is better than no report.

### Suggest a guide-text change on GitHub

Use this for a small correction in `guide.json`, such as an objective wording or translation. You do not need to install Git, Python, or anything else.

1. Create a free [GitHub account](https://github.com/signup) and sign in.
2. Open [`guide.json`](https://github.com/MathieuBourlion/poe2-woah-helper/blob/main/guide.json).
3. Select the pencil icon (**Edit this file**) near the top right. If you cannot edit, ask Mathieu to add you as a collaborator, or describe the change in an issue instead.
4. Change only the text you mean to correct. Keep punctuation, quotation marks, commas, brackets, and nearby text exactly as they are unless they are part of the correction.
5. Scroll to **Commit changes**. In the summary box, write a short description, for example `Correct French objective in Act 2`.
6. Choose **Create a new branch for this commit and start a pull request**, then select **Propose changes**.
7. On the next page, briefly explain the change and select **Create pull request**.

A pull request is simply GitHub's page for showing a proposed change before it is added. Someone will review it with you; creating one does not publish anything to players by itself.

## Before editing guide.json

`guide.json` is the game's route and task data. It is sensitive to formatting, so please follow these rules:

- Keep the English and French entries consistent when the same task exists in both languages.
- Do not rename keys, remove commas or brackets, or rearrange whole sections unless you have discussed it first.
- Keep IDs, area names, and task metadata in place.
- For a larger change, create an issue first so we can agree on the best approach.

## Trying the app

For normal use or testing, download `PoE2_Leveling_Assistant.exe` from the [latest release](https://github.com/MathieuBourlion/poe2-woah-helper/releases/latest). Double-click it to start; you do not need this repository, Python, or a terminal.

When reporting something you found while testing, please include:

- what you were doing in the game;
- what you expected the helper to show or do;
- what it showed or did instead; and
- a screenshot, if you can safely share one.

## Small glossary

- **Repository (repo):** the project page and its files on GitHub.
- **Branch:** a safe copy of the files used for a proposed change.
- **Commit:** a saved snapshot of your change with a short description.
- **Pull request (PR):** a request to review and merge a proposed change.
- **Merge:** adding an approved change to the main version of the project.
