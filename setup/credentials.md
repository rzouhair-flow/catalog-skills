# Ask your lead for private access only if your task needs it (5 min)

The included catalog API routes are examples. Your team must connect its own service before live use. Viewing files and checking an approved batch offline need no password.

1. Save your personal access token in macOS Keychain or your Linux password manager.
2. Ask your administrator to load it privately as `CATALOG_ACCESS_TOKEN` for your work session.
3. Have them set `CATALOG_BASE_URL` to your approved catalog service address.
4. For an approved proxy only, have them load `CATALOG_HTTP_PROXY` from the password manager.
5. Run `sh setup/doctor.sh` to check the selected role.

The check cannot confirm account permissions. Never paste secrets into chat, project files or terminal commands. Close the session after use.

## Parallel workers

1. Set the approved proxy count in the questionnaire. For replay, load distinct fixed endpoints privately as `CATALOG_HTTP_PROXY_1`, `CATALOG_HTTP_PROXY_2`, etc. The original `CATALOG_HTTP_PROXY` also works for worker 1. Leave it unset for direct qualification.
2. For individual MCP servers, start one direct with no proxy environment variable. Give each additional server its own `CATALOG_HTTP_PROXY` through the private launcher. Use a credential-free local relay for authenticated upstream proxies. Never put passwords in arguments or config. Only use approved routes.
3. Set `CATALOG_DOMAIN_LIMIT` to a lower positive worker count where needed. Doctor prints the live ceiling. Allow 512 MiB per browser after reserving 1 GiB, minimum one when enabled. Zero saved browsers disables browser replay. Respect aggregate site limits across hosts sharing infrastructure.
4. Check each chunk log for completed pages, time and failure type by worker. Reduce concurrency on slowdowns or memory pressure. Restore gradually after 20 clean pages. Never switch routes after a denial.
