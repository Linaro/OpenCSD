# Instruction decode state initialization (patch 95)

Each session starts with A-Sync, Trace Info, Trace On, standalone Context,
and an E atom before any address. This commits the context without following
instructions. An explicit address and another E atom then decode a self-branch.

Sessions select A32 at 0x1000, A64 at 0x1010, T32 at 0x1020, then A32
again. SF=0 contexts before an address must report unknown ISA, not an
uninitialized or previous-stream ISA. The SF=1 context can already report A64.
All final instruction ranges must use the address-selected ISA and size.

Use -multi_session to reuse/reset one decoder across all sessions. The
standalone instr_info_init_test.py also launches each session independently
to cover construction. This is a functional regression; sanitizer builds
provide additional detection of uninitialized reads. Internal IT counters
are not directly observable in this snapshot.
