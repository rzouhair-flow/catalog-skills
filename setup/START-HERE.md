# Open Terminal in the folder containing README.md (1 min)

Use a Mac or Linux computer with Bash, the program that runs these setup steps. For saved results alone, [open the pack](../docs/USAGE.md#data-packs) without installing anything.

Tool list: [requirements](../docs/REQUIREMENTS.md). Want your assistant to do it? [Install with your assistant](../docs/INSTALL-WITH-AGENT.md).

## Preview setup (1 min)

1. Run `sh setup/install.sh --dry-run` to list missing tools without installing them.
2. Run `sh setup/questionnaire.sh --defaults` to create a viewing profile or check your existing answers.
3. Look for `Ready to view local files.` or the result for your existing role.

## Set up a working role (about 15 min)

1. Run `sh setup/install.sh` to see each proposed installation.
2. Type `y` only for tools you need. Press Return to skip a tool.
3. Run `sh setup/questionnaire.sh` to [select your role](questionnaire.md). Answer `y` to replace a saved profile.
4. Fix any `Blocked` message using the [FAQ](../docs/FAQ.md).
5. Run `sh setup/doctor.sh` after changes to check the result.

## Start a task (1 min)

1. Open this folder in your approved assistant.
2. Pick a prompt from the [task guide](../docs/USAGE.md).

Use [private setup](credentials.md) only for approved service access.
