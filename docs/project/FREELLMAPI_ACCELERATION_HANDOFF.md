# FreeLLMAPI / Hermes acceleration handoff

Scope: auxiliary provider reliability; no changes to strategy logic, market data, or the locked research roadmap. Research execution must not depend on this optional provider.

1. Inspect local git status and current branch; fetch the remote branch without overwriting unrelated WSL work. Review changes and run `PYTHONPATH=src python -m unittest discover -s tests -v`.
2. Verify the loopback gateway and configured model ID locally using existing environment credentials. Never print or commit secrets. If HTTP 401 occurs, stop the request and fix authentication locally; do not retry or substitute an unapproved paid provider.
3. Perform a single non-sensitive smoke request using the existing adapter. Only after success, consider opting into `max_attempts=2` for bounded coding tasks. Retrying a POST after a disconnect may consume quota twice.
4. Delegate only bounded code review, deterministic manifest generation, and unit-test authoring. Each result requires independent verification. Keep one authoritative backtest dispatcher; helpers must not launch duplicate runs, alter frozen rules, inspect reserved OOS data, or access live trading.
5. Record local branch/commit, test output, gateway reachability, smoke request ID, model ID and token usage (if returned), sanitized failures, and the next action. Keep proprietary strategy inputs and licensed data out of this public repo.

This is a remote handoff, not evidence of local synchronization or successful gateway execution.