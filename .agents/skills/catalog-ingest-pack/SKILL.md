---
name: catalog-ingest-pack
description: Validate approved fill batches without sending
---
# Validate approved fill batches without sending

1. Confirm approval for the manifest. Replace the example date with the approved folder date.
2. From workspace root run `python3 _tools/share.py ingest deliverables/gap-fill/2026-12-22-ready-to-send/held-values`.
3. Compare counts, routes and hashes with reviewed values and refresh missing fields before any separately authorized send. Keep ETIM separate.
