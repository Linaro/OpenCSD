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

"""Patch 95 instruction state initialization/reset; argv[1] is trc_pkt_lister."""
from pathlib import Path
import subprocess
import sys

script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
exe = Path(sys.argv[1]).resolve()
expected = [('Unk', 'A32', 0x1000, 4), ('A64', 'A64', 0x1010, 4),
            ('Unk', 'T32', 0x1020, 2), ('Unk', 'A32', 0x1000, 4)]


def check(text, case):
    context_isa, isa, addr, size = expected[case]
    contexts = [line for line in text.splitlines() if 'OCSD_GEN_TRC_ELEM_PE_CONTEXT(' in line]
    assert len(contexts) == 1 and f'(ISA={context_isa})' in contexts[0], contexts
    ranges = [line for line in text.splitlines() if 'OCSD_GEN_TRC_ELEM_INSTR_RANGE(' in line]
    assert len(ranges) == 1, ranges
    line = ranges[0]
    assert f'range=0x{addr:x}:[0x{addr+size:x}]' in line, line
    assert f'(ISA={isa})' in line and f'last_sz({size})' in line and 'E BR' in line, line
    assert '<cond>' not in line, line
    assert 'BAD_DECODE' not in text and '[bad-packet]' not in text, text


for folder in ('snapshots', 'snapshots-ete'):
    snapshot = script.parents[1] / folder / 'instr_info_init_test'
    for selection in (None, 0, 1, 2, 3):
        start = len(log.read_text())
        subprocess.run([str(exe), '-ss_dir', str(snapshot), '-decode', '-no_time_print',
                        *(['-multi_session'] if selection is None else
                          ['-src_name', f'ETB_{selection+1}']), '-logfilename', str(log)],
                       check=True, stdout=subprocess.DEVNULL)
        text = log.read_text()[start:]
        if selection is None:
            sessions = text.split('####### Multi Session decode:')[1:]
            assert len(sessions) == 4, len(sessions)
            for case, session in enumerate(sessions):
                check(session, case)
        else:
            check(text, selection)
    print(f'{folder}: four fresh-decoder and four reset-sequence cases passed')
print(f'Results: {log}')
