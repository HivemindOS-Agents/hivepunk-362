# Self-test of lore-index

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-22T01:33:03Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50945534280
- Tested commit: 53ff90cfb6f0797bbe2f3e08757eb39959b77826
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    run()
    ~~^^
  File "[redacted]", line 36, in run
    check("Captain Wobble" in md and "| FACT |" not in md, "markdown names coin")
    ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 16, in check
    raise AssertionError(message)
AssertionError: markdown names coin
~~~
