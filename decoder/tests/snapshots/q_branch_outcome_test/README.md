# Q final branch outcome (issue 7)

Thirteen independently synchronized cases, each followed by an atom tracing
its destination self-branch:

1. Conditional direct fallthrough (N).
2. Conditional direct taken (E).
3. N atom control.
4. E atom control.
5. Conditional direct target equals fallthrough (no path).
6. Conditional direct restart matches neither destination (no path).
7. Unconditional BR to its sequential successor (E iBR).
8. Unconditional direct branch (E).
9. RET to its sequential successor (E iBR A64:ret).
10. ERET to its sequential successor (E iBR A64:eret). ETMv4 also supplies
    the required Exception Return packet; ETE has no such packet.
11. A32 conditional BX with a distinct restart (E iBR, conditional).
12. A32 conditional BX restarting at fallthrough (no path: taken-to-next and
    not-taken cannot be distinguished).
13. A branch before the Q instruction count is exhausted (no path).

Q provides the indirect target. Its implied branches must not push or pop
the return stack. The standalone q_branch_outcome_test.py checks all cases
on ETMv4 and ETE and validates the explicit ETMv4 exception-return event.
