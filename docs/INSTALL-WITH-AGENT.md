# Open this folder in your assistant and paste prompt 1 below (1 min)

Your assistant (Claude Code, Codex or similar) can run the setup for you. You answer its questions. Tool list: [REQUIREMENTS.md](REQUIREMENTS.md).

## Install (about 15 min)

Paste one prompt at a time. Wait for each to finish.

1. `Run sh setup/install.sh --dry-run. Explain what is missing in plain words and which of it I need.`
2. `Install only what I need for my role. Ask me before each install and show the command first.`
3. `Run sh setup/questionnaire.sh with me, one question at a time. Explain each choice.`
4. `Run sh setup/doctor.sh. Tell me what this computer can do now and what is still missing.`
5. `Show me one safe first task from docs/USAGE.md.`

Just viewing results? Skip install. Paste: `Open the data pack and summarise SUMMARY.md for me.`

## Ask what this pack does (after install)

Your assistant answers from [AGENTS.md](../AGENTS.md) and the [skills guide](SKILLS.md). Paste any of these:

**What it is for**
1. "What does this skills pack do, in 5 plain sentences?"
2. "What problems in a product catalog can it fix? Give one example each."
3. "Which product details can it find: images, spec sheets, descriptions, ETIM classes?"

**Is it useful for me**
1. "I have <N> products from <manufacturer>. What could this pack fill, and how long would it take?"
2. "Is <website> worth checking? What would you look for first?"
3. "What will it never do (blocked sites, sending without approval)?"

**How to use it**
1. "Which skill do I use for <task>? Show me the exact prompt."
2. "Walk me through one full run: discover, choose fields, scrape, check, package."
3. "Where did we stop last time, and what is the next step?"
4. "What files will I get at the end, and how do I share them?"

## Setup questions you can ask

1. "What does <tool> do, and do I need it?"
2. "How many browsers can this computer run at once?"
3. "Install failed with this message: <paste>. What do I do?"
4. "Where do I store my token safely? Walk me through it."
5. "Am I ready to check a website? What is missing?"

## When something fails

1. Paste the exact error to the assistant and ask: "Cause and fix, in plain words?"
2. Needs an admin password or company software? Stop and send your team lead the output of `sh setup/doctor.sh`.
3. Never paste a password or token into the chat.

## Done when

1. `sh setup/doctor.sh` shows no `missing` line for your role.
2. `setup/answers.local.yaml` exists (your answers, stays on this computer).
3. The assistant can show your next task from [USAGE.md](USAGE.md).
