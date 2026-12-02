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

"""Regression for le_letp_cond_test; pass the trc_pkt_lister executable as argv[1]."""
from pathlib import Path
import subprocess
import sys
script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
exe = Path(sys.argv[1]).resolve()
snapshot = script.parents[1] / 'snapshots' / 'le_letp_cond_test'
for strict in (False, True):
    start = len(log.read_text())
    subprocess.run([str(exe), '-ss_dir', str(snapshot), '-decode', '-no_time_print',
                    *(['-direct_br_cond'] if strict else []), '-logfilename', str(log)],
                   check=True, stdout=subprocess.DEVNULL)
    text = log.read_text()[start:]
    assert 'bad-program-image' not in text and 'BAD_DECODE_IMAGE' not in text, text
    ranges = [line for line in text.splitlines() if 'INSTR_RANGE' in line]
    assert len(ranges) == 8, ranges
    for case in range(2):
        addr = 0x1000 + case * 0x100
        for outcome in range(2):
            branch, target = ranges[case*4+outcome*2:case*4+outcome*2+2]
            assert f'range=0x{addr:x}:' in branch and '<cond>' in branch, branch
            assert ('N BR' if outcome == 0 else 'E BR') in branch, branch
            expected = addr+4 if outcome == 0 else addr+-4
            assert f'range=0x{expected:x}:' in target, target
    print(f'le_letp_cond_test passed (direct_br_cond={strict})')
print(f'Results: {log}')
