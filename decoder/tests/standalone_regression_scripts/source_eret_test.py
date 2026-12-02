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

"""Check ETE Source Address exception-return events; pass trc_pkt_lister as argv[1]."""
from pathlib import Path
import subprocess
import sys

script = Path(__file__).resolve()
snapshot = script.parents[1] / 'snapshots-ete' / 'src_addr_eret_test'
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
exe = Path(sys.argv[1]).resolve()
for split in (False, True):
    start = len(log.read_text())
    subprocess.run([str(exe), '-ss_dir', str(snapshot), '-decode',
                    '-multi_session', '-no_time_print',
                    *(['-src_addr_n'] if split else []),
                    '-logfilename', str(log)], check=True, stdout=subprocess.DEVNULL)
    sessions = log.read_text()[start:].split('####### Multi Session decode:')[1:]
    assert len(sessions) == 5, f'Expected five sessions, got {len(sessions)}'
    for number, session in enumerate(sessions, 1):
        lines = [line for line in session.splitlines() if 'OCSD_GEN_TRC_ELEM_' in line]
        events = [i for i, line in enumerate(lines) if 'OCSD_GEN_TRC_ELEM_EXCEPTION_RET' in line]
        assert len(events) == (1 if number < 5 else 0), (number, lines)
        if number < 5:
            i = events[0]
            assert i > 0 and 'A64:eret' in lines[i-1], lines
            assert 'E iBR' in lines[i-1], lines
            assert i+1 < len(lines) and 'range=0x1008:' in lines[i+1], lines
        else:
            assert any('A64:ret' in line for line in lines), lines
        assert not any('NO_SYNC' in line for line in lines[1:]), lines
    print(f'Five sessions passed (src_addr_n={split})')
print(f'Results: {log}')
