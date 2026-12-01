# IRQ address interpretation validation

Sessions 1-4 encode exception type 14 with E=01,10,00,11 respectively.
A-profile sessions 1/2 must decode IRQ with PER 0x1008; session 2 also
supplies the preceding indirect branch target. Sessions 3/4 must report
I_BAD_SEQUENCE (decoder reports OCSD_ERR_BAD_DECODE_PKT) and must not emit an ordinary IRQ.
The M-profile variant is a packet-parser-only control: type 14 is PendSV
there, and the A-profile IRQ rule must not apply. Its image is not executed.
Use standalone_regression_scripts/irq_addr_interp_test.py to check all cases.
