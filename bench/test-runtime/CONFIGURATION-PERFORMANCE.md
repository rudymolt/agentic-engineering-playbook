# Configuration and recovery performance · 14 December 2026

Compare the [profiled cases](CONTROLLED-RESULTS.md) before and after a
small batch. Keep the test scheduler, worker count and release gates intact.
Use the same offline Linux image, four CPUs, Python 3.12, Git, bytecode
policy and isolated fixtures on both sides. Alternate AB, BA, AB. Measure
the two final-check recovery cases, two CLI freshness cases and two malformed
delivery matrices. Report wall time and variation separately from diagnostic
counts. A local subset cannot establish an end-to-end hosted percentage.

Look for fewer redundant imports, discovery scans and setup processes. Keep
every fault, real CLI read and write, availability check, independent clone,
publication and reload. Check that changed inputs remain visible between
operations. Recheck after runner, interpreter or Git changes.
