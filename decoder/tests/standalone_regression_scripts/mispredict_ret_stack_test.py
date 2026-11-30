"""Issue 8 regression; pass trc_pkt_lister as argv[1]."""
from pathlib import Path
import subprocess
import sys
script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
for folder in ('snapshots', 'snapshots-ete'):
    start = len(log.read_text())
    snapshot = script.parents[1] / folder / 'mispredict_ret_stack_test'
    subprocess.run([str(Path(sys.argv[1]).resolve()), '-ss_dir', str(snapshot),
                    '-decode', '-multi_session', '-no_time_print', '-logfilename', str(log)],
                   check=True, stdout=subprocess.DEVNULL)
    sessions = log.read_text()[start:].split('####### Multi Session decode:')[1:]
    assert len(sessions) == 4, sessions
    for i, session in enumerate(sessions):
        ranges = [line for line in session.splitlines() if 'INSTR_RANGE' in line]
        shift = 0x100 if i >= 2 else 0
        pcs = [0x1000, 0x1040, 0x1080 if i % 2 == 0 else 0x1044,
               0x1004 if i % 2 == 0 else 0x1044]
        assert len(ranges) == 4, ranges
        for line, pc in zip(ranges, pcs):
            assert f'range=0x{pc+shift:x}:' in line, (pcs, ranges)
        assert ('E BR' if i % 2 == 0 and i < 2 else 'E iBR' if i % 2 == 0 else 'N ') in ranges[1], ranges
        assert 'bad-program-image' not in session, session
    print(f'{folder}: four misprediction cases passed')
print(f'Results: {log}')
