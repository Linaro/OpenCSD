# Copyright (c) 2026, ARM Limited. All Rights Reserved.
#
# Redistribution and use in source and binary forms, with or without modification,
# are permitted provided that the following conditions are met:
#
# 1. Redistributions of source code must retain the above copyright notice,
# this list of conditions and the following disclaimer.
#
# 2. Redistributions in binary form must reproduce the above copyright notice,
# this list of conditions and the following disclaimer in the documentation
# and/or other materials provided with the distribution.
#
# 3. Neither the name of the copyright holder nor the names of its contributors
# may be used to endorse or promote products derived from this software without
# specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS 'AS IS' AND
# ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED.
# IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT,
# INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
# (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
# ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

"""Check issue 6 target/context ISA resolution; argv[1] is trc_pkt_lister."""
from pathlib import Path
import subprocess
import sys
script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
snapshot = script.parents[1] / 'snapshots-ete' / 'target_context_isa_test'
subprocess.run([str(Path(sys.argv[1]).resolve()), '-ss_dir', str(snapshot),
                '-decode', '-multi_session', '-no_time_print', '-logfilename', str(log)],
               check=True, stdout=subprocess.DEVNULL)
sessions = log.read_text().split('####### Multi Session decode:')[1:]
assert len(sessions) == 5, len(sessions)
expected = [(0x1012, 2, 'T32'), (0x1012, 2, 'T32'),
            (0x1020, 4, 'A32'), (0x1040, 4, 'A64'), (0x1020, 4, 'A32')]
for session, (addr, size, isa) in zip(sessions, expected):
    ranges = [line for line in session.splitlines() if 'INSTR_RANGE' in line]
    assert len(ranges) == (3 if addr == 0x1020 and '0x1030:' in session else 2), ranges
    last = ranges[-1]
    assert f'range=0x{addr:x}:[0x{addr+size:x}]' in last, last
    assert f'last_sz({size})' in last and f'(ISA={isa})' in last, last
    assert 'bad-program-image' not in session, session
print(f'Five target/context ISA sessions passed. Results: {log}')
