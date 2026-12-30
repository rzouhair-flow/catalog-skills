# Run `sh setup/questionnaire.sh` from the project folder (2 min)

Use lowercase answers. Press Return for the suggested value. A saved profile stays unchanged unless you answer `y` or `yes` to replace it.

## Choose a role

1. Enter `view` to read saved files.
2. Enter `scrape` to collect permitted product details.
3. Enter `etim` to classify products by type.
4. Enter `send` to check setup for a separately approved transfer.

## Answer the remaining prompts

1. Confirm each assistant you can use. Detected tools default to `yes`. Viewing needs none.
2. Keep proxies off unless approved. A proxy routes requests through another computer.
3. If approved, enter the number of proxies available to you.
4. Choose a browser limit from the range shown. Zero disables browsing. Default to one direct worker plus one per approved proxy. Doctor adjusts for available RAM before each batch.
5. Confirm access to your catalog API only if authorized. This service lets software work with your catalog.

## Save your choices

1. Press Return to use `deliverables` as the preferred results folder. Tell the assistant if you choose a different folder.
2. Read the automatic computer check. It does not sign in or send data.

[Sample answers](answers.example.yaml) show the format. Your answers stay in `setup/answers.local.yaml`, excluded from version control. Never enter secrets.
