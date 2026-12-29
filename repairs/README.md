# Repair receipts

One file for each of HivePunk 362's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back. A repair is called kept only after a second re-check, 14 days after it ended, held too; that one is in `kept/`.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: removed, not fixed. The host paused the play, reclassified the failure or removed the row, and says by which rule. It is never counted as a fix.

A repair counts as fixed only when its last check used data the fix did not write. Each receipt's `check` says that, and whether the check ran the failing case again (`cause`) or looked only at a result (`output`).

So far: 3 fixed-verified, 0 outcome-verified, 0 outcome-unverified, 0 administrative (3 fixed, 0 ended without a check that shows a fix, 0 removed, not fixed). Rechecks: 3 held, 0 recurred. Kept: 0.

## Latest 3

- 2026-12-22 02:07 UTC · [rp-362-t-lore-index e1](rp-362-t-lore-index--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-21 13:47 UTC · [rp-362-t-lore-card e1](rp-362-t-lore-card--e1.json) · fixed-verified · held · A self-test could not find a file or input it needs.
- 2026-12-21 12:05 UTC · [rp-362-t-lore-check e1](rp-362-t-lore-check--e1.json) · fixed-verified · held · A self-test could not find a file or input it needs.
