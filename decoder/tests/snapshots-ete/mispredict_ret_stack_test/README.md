# Mispredicted link return-stack regression (issue 8)

Sessions 1/2 test BLNE, sessions 3/4 test BLXNE R3. Odd sessions correct
N to E; even sessions correct E to N. Outer BL is committed separately.
Odd sessions return through BX R2 to the outer caller (0x1004/0x1104).
Even sessions push the untaken call return address (0x1044/0x1144),
which is used by the following compressed BX. BLX taken targets are explicit.
Run with -multi_session.
