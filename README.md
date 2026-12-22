# Open [setup](setup/START-HERE.md) to check your computer (1 min)

Already have a results file? Skip setup and [open your data pack](docs/USAGE.md#data-packs).

## Install (about 15 min)

1. Get the folder: `git clone https://github.com/rzouhair-flow/catalog-skills.git && cd catalog-skills`
2. See what's missing: `sh setup/install.sh --dry-run` ([what each tool is](docs/REQUIREMENTS.md)).
3. Install what your role needs: `sh setup/install.sh` (asks before each install).
4. Answer the setup questions: `sh setup/questionnaire.sh` (Return = suggested answer).
5. Check the result: `sh setup/doctor.sh`.

Prefer your assistant to do it? [Install with your assistant](docs/INSTALL-WITH-AGENT.md). New here? [Questions to ask your assistant about this pack](docs/INSTALL-WITH-AGENT.md#ask-what-this-pack-does-after-install).

## Use it

**Ask in your own words:** e.g. *"Get our <manufacturer> products missing spec sheets from the catalog database and find them on their site."* More jobs: [what to ask](docs/ASK.md).

[Discover sites](docs/DISCOVER.md) · [Choose fields and limits](docs/AFTER-DISCOVERY.md) · [Size parallel work](docs/PARALLEL.md) · [Pick a skill](docs/SKILLS.md)

These guides help an assistant find missing product details and check the evidence. Your team supplies its own product data.

1. [Find where work stopped](docs/USAGE.md#status) (1 min).
2. [Check whether a site has useful details](docs/USAGE.md#worth-it) (10 min).
3. [Fill missing descriptions and links](docs/USAGE.md#fill-gaps) (5 min to start).
4. [Group products by type and record features](docs/USAGE.md#etim) (5 min to start).
5. [Check a proposed send offline](docs/USAGE.md#prepare-a-send) (2 min).

## Keep work local

1. Keep passwords out of files and chats.
2. Stop if a site blocks access.
3. Get separate approval before sending anything.

See [common questions](docs/FAQ.md), [word meanings](docs/GLOSSARY.md) or [agent instructions](AGENTS.md).
