# C-DDL-R01 Dev3 private deterministic finite reference fixture

Run with Python 3 (standard library only), no external services:

    python c_trace_model.py c_trace_events.json > c_trace_run.txt

The JSON is the complete labeled event log for **three separate alternative runs**; never concatenate as one epoch. Actual symbolic signatures are bound to an event ledger; the test driver, not protocol acquisition, knows faulty A. Labels dictionary maps canonical full SHA-256 fixture content IDs to human-readable payload names. Manifest support, contexts, proof trees and receipt signatures are bound to exact content. SHA-256 used for fixture indexing with an assumed collision-free binding, not a native wire/crypto implementation. Pin size is the fixture's canonical serialized size, NOT f1r3lang term size. Event indices are logical scheduler order, NOT wall times or measured deadlines. No proof checker for the full infinite theorem, actual CFL/DDL engine, cryptography, host, storage, thread interleaving, arbitrary Byzantine traffic or measured S service.

The independently rerun AX-C01 source checker output is in ax_checker_rerun.txt (source is in Manager's AX-C01 source ZIP, not duplicated here). The trace model directly exercises the positive C fragment and finite operational guards; all-grammar counts are from the original checker, not trace checks. Scheduler driver invokes trusted service operations explicitly. This is a bounded reference fixture, not a complete executable LTS or approved implementation. See Dev3 report for coverage gaps and exact correspondence obligations.
