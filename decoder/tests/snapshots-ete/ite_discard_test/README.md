# Buffered ETE instrumentation (issue 9)

ETE v1.3 with FEAT_ITE, MAXSPEC=0 and return-stack compression disabled.
The code at 0x1000 branches to TRCIT X0 at 0x1004, then B . at 0x1008.
Instrumentation packet values are authoritative; no instruction emulation is needed.

Sessions 1-4 contain EL1 value 0x2a followed by Discard, Overflow, end of trace,
or an E atom respectively. Sessions 5/6 contain values 0x2a and 0x2b followed
by Discard/Overflow. Every instrumentation event must be output exactly once,
in packet order and before subsequent generic output.

Use -multi_session for all six cases. The standalone script
ite_discard_test.py checks all cases and writes results/ite_discard_test.ppl.
