# Q final branch outcome (issue 7)

Eight independently synchronized cases: conditional fallthrough, taken,
N/E atom controls, equal target/fallthrough, mismatched restart, unresolved
indirect branch, and unconditional branch. Cases 5-7 must output
I_RANGE_NOPATH; cases 1/3 report N and cases 2/4 report E.
Each case ends with an atom tracing the destination self-branch.
Run standalone_regression_scripts/q_branch_outcome_test.py with trc_pkt_lister
to assert all results on both protocols.
