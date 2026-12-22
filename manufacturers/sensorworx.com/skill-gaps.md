# sensorworx.com skill gaps

| Issue | Fix here | Pack fix proposed |
|---|---|---|
| Documents are Google Drive viewer links (drive.google.com/file/d/<id>), not PDFs on the host | capture.js normalises to `/file/d/<id>/view`, kinds from button label + nearest heading | links_only: accept Drive file ids as document URLs (kind from label) |
| Install guide buttons labelled only by language (English/Español) | kind = install when label is a language or heading is "Instructions" | same rule in the shared doc classifier |
| 7 pages show no instructions button | instructions taken from /support/datasheets/ (links after the same Datasheet id) | prefer the site's document index page as a second source |
| 09_etim `etim_local`: `Flush Mounted Emergency Power Control` matched `EC002892` (`flush mount` rule) and propagated via `group` to `Chase Nipple Mounted Emergency Power Control` (0/1 `group` OK; `09_etim/output/spot-check.md`) | marked `group` untrusted | exclude `power control` / `relay` / `controller` from the `EC002892` flush-mount luminaire rule |
