"""Issue 7 Q branch outcomes; pass trc_pkt_lister as argv[1]."""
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
    subprocess.run([str(Path(sys.argv[1]).resolve()), '-ss_dir',
                    str(script.parents[1] / folder / 'q_branch_outcome_test'),
                    '-decode', '-no_time_print', '-logfilename', str(log)],
                   check=True, stdout=subprocess.DEVNULL)
    text = log.read_text()[start:]
    ranges = [line for line in text.splitlines()
              if 'OCSD_GEN_TRC_ELEM_INSTR_RANGE(' in line or 'OCSD_GEN_TRC_ELEM_I_RANGE_NOPATH(' in line]
    assert len(ranges) == 16, ranges
    destinations = [0x1004, 0x1008, 0x1004, 0x1008, 0x1104, 0x100c, 0x1204, 0x1004]
    for case, dest in enumerate(destinations):
        first, following = ranges[case*2:case*2+2]
        if case in (4, 5, 6):
            assert 'I_RANGE_NOPATH(' in first, first
        else:
            assert 'INSTR_RANGE(' in first, first
            assert ('N BR' if case in (0, 2) else 'E BR') in first, first
            if case != 7:
                assert '<cond>' in first, first
        assert f'range=0x{dest:x}:' in following and 'E BR' in following, following
    assert 'bad-program-image' not in text and 'BAD_DECODE_IMAGE' not in text, text
    print(f'{folder}: eight Q branch outcome cases passed')
print(f'Results: {log}')
