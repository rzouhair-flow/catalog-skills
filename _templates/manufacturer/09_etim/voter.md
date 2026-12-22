# ETIM voter (one model, blind). VOTER, and BALLOT + OUT (or a LIST of them), come from the prompt.

Given a LIST file (one `<BALLOT> <OUT>` pair per line), do steps 1-3 for every pair in order, one
ballot at a time, then step 4 once with the totals.

You classify ballot lines into ETIM classes. Other models vote on the same lines; you never read their
votes, `consensus.csv`, `model-decisions.csv` or `tally-*.json`. You run no commands except reading files
and writing your one output file. Work from the repository root.

1. Read BALLOT (`consensus/ballot.jsonl` or `consensus/disputes.jsonl`) 25 lines at a time. Each line:
   `key`, `members` (products it covers), up to 3 `names`, `candidates` (`ECxxxxxx description [group]`).
2. Per line pick ONE candidate whose description names what the products ARE, or none. The `key`
   is evidence too: its text before ` | ` is the maker's own category ("Battery units", "Exit signs").
   Read names and key together:
   - the product itself, not what it connects to (a driver for downlights is a driver);
   - accessories, parts, kits, poles-only for a luminaire family, spare batteries, documents: none
     unless a candidate is that accessory class;
   - a name that says bracket, clip, mount, arm, adapter, cover, lens, kit, cable or battery is that
     accessory: pick the accessory class if offered (luminaire accessories are split into light technical
     = lenses, reflectors, louvres, diffusers; mechanical = brackets, mounts, arms, covers; electrical = cords,
     connectors, drivers kits), else none (never the luminaire it fits);
   - names too bare to tell (part numbers only) AND a key that says nothing either: none;
   - never a class outside that line's candidates.
3. Write OUT = `consensus/votes-<VOTER>.csv` with header `key,class_id,confidence,rationale`, one row per
   ballot line, class_id empty for none, confidence 0.6-0.9 (empty class: 0), rationale = the words in the
   names that decide it (at most 20 words). CSV-quote fields with commas.
4. Finish with one line: `VOTED <VOTER> <lines> lines, <k> with a class`. Do not stop to ask.
