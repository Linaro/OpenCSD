"""Q element lifetime and P0 stack preservation; argv[1] is trc_pkt_lister."""
from pathlib import Path
import subprocess
import sys

script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
exe = Path(sys.argv[1]).resolve()

for folder in ('snapshots', 'snapshots-ete'):
    snapshot = script.parents[1] / folder / 'q_elem_stack_test'
    start = len(log.read_text())
    subprocess.run([str(exe), '-ss_dir', str(snapshot), '-decode',
                    '-multi_session', '-no_time_print',
                    '-logfilename', str(log)],
                   check=True, stdout=subprocess.DEVNULL)
    sessions = log.read_text()[start:].split('####### Multi Session decode:')[1:]
    assert len(sessions) == 4, (folder, len(sessions))

    # Session 1: Q(0xAC) + CTXT(EL2) + ADDR32 + COMMIT(1) + ATOM(E) + COMMIT(1).
    # Must preserve the re-pushed EL2 PE_CONTEXT between the Q range and ATOM.
    s = sessions[0]
    elements = [line for line in s.splitlines() if 'OCSD_GEN_TRC_ELEM_' in line]
    ctxts = [line for line in elements if 'ELEM_PE_CONTEXT(' in line]
    ranges = [line for line in elements if 'ELEM_INSTR_RANGE(' in line]
    assert len(ctxts) == 2 and 'EL1S;' in ctxts[0] and 'EL2S;' in ctxts[1], (folder, ctxts)
    assert len(ranges) == 2, (folder, ranges)
    assert 'range=0x1000:[0x1004] num_i(1)' in ranges[0], ranges[0]
    assert 'range=0x1004:[0x1008] num_i(1)' in ranges[1] and 'E BR' in ranges[1], ranges[1]
    assert elements.index(ranges[0]) < elements.index(ctxts[1]) < elements.index(ranges[1]), elements
    assert 'ELEM_EO_TRACE(' in elements[-1], elements
    assert 'OCSD_ERR_' not in s, s

    # Session 2: Q(0xA0) + ATOM(E) + COMMIT(1) + COMMIT(1).
    s = sessions[1]
    elements = [line for line in s.splitlines() if 'OCSD_GEN_TRC_ELEM_' in line]
    ranges = [line for line in elements if 'ELEM_INSTR_RANGE(' in line]
    assert len(ranges) == 2, (folder, ranges)
    assert all('range=0x1004:[0x1008] num_i(1)' in r for r in ranges), ranges
    assert 'ELEM_EO_TRACE(' in elements[-1], elements
    assert 'OCSD_ERR_' not in s, s

    # Sessions 3 & 4: Malformed Q(0xAC) committed without following P0_ADDR
    # (empty stack immediately after Q, and empty stack after popping P0_CTXT).
    for idx in (2, 3):
        s = sessions[idx]
        assert 'OCSD_ERR_BAD_PACKET_SEQ' in s and 'Address missing in Q packet.' in s, (folder, idx + 1, s)
        assert 'OCSD_GEN_TRC_ELEM_NO_SYNC( [bad-packet])' in s, (folder, idx + 1, s)
        assert 'Data Path fatal error' not in s, (folder, idx + 1, s)

    print(f'{folder}: four Q element stack and lifetime cases passed')
print(f'Results: {log}')
