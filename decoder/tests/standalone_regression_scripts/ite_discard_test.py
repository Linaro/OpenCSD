"""Issue 9 buffered instrumentation regression; argv[1] is trc_pkt_lister."""
from pathlib import Path
import subprocess
import sys

script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
snapshot = script.parents[1] / 'snapshots-ete' / 'ite_discard_test'
subprocess.run([str(Path(sys.argv[1]).resolve()), '-ss_dir', str(snapshot),
                '-decode', '-multi_session', '-no_time_print', '-logfilename', str(log)],
               check=True, stdout=subprocess.DEVNULL)
sessions = log.read_text().split('####### Multi Session decode:')[1:]
assert len(sessions) == 6, len(sessions)
for case, session in enumerate(sessions):
    elements = [line for line in session.splitlines() if 'OCSD_GEN_TRC_ELEM_' in line]
    positions = [i for i, line in enumerate(elements) if 'OCSD_GEN_TRC_ELEM_INSTRUMENTATION(' in line]
    values = [0x2a, 0x2b] if case >= 4 else [0x2a]
    assert len(positions) == len(values), (case, elements)
    for pos, value in zip(positions, values):
        assert f'INSTRUMENTATION(EL1; 0x{value:016x})' in elements[pos], elements[pos]
    if len(positions) > 1:
        assert positions[1] == positions[0]+1, elements
    if case in (0, 1, 4, 5):
        reason = '[discard]' if case in (0, 4) else '[overflow]'
        assert reason in elements[positions[-1]+1], elements
    elif case == 2:
        assert 'EO_TRACE' in elements[positions[-1]+1], elements
    else:
        assert 'range=0x1004:[0x100c]' in elements[positions[-1]+1], elements
    assert 'BAD_DECODE' not in session and 'bad-packet' not in session, session
print(f'Six instrumentation cases passed. Results: {log}')
