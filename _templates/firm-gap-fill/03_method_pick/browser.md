# Browser agent, one host

1. Stratify gap URLs by path depth and family. Include two difficult variants and record why. Replace non-products after routing to mapping.
2. Open an isolated direct Playwright MCP context. Use zero default start gap. Honor 429 and Retry-After. Read the hydrated page independently of candidate output. Reject challenges, placeholders and related products.
3. Save one JSON object per page with url, sku, image (primary gallery src), spec_sheet, documents (all product document hrefs), description (visible copy), specs (array of label/value pairs preserving repeated labels). Confirm blanks visually. Use empty strings or arrays for absences.
4. Inspect download controls and network responses. Flag generated controls by label in pending_clicks without clicking. Prevent downloads and never construct links. Note data requests and batch sizes, excluding secrets.
5. Close only your context. Hand back 12 records, mapping exceptions and source observations.

**Saved snapshots:** read only the provided sample manifest and HTML copies. Use the same field definitions and output format. Record a field as unresolved when the snapshot lacks evidence needed to establish its value or absence. Do not open pages, downloads, the candidate output or the other reader's answers.
