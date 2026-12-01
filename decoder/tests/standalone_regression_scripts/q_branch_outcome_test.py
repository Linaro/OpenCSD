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
    assert len(ranges) == 26, ranges
    destinations = [0x1004, 0x1008, 0x1004, 0x1008, 0x1104, 0x100c, 0x1204,
                    0x1004, 0x1304, 0x1404, 0x1508, 0x1504, 0x1204]
    starts = [0x1000, 0x1000, 0x1000, 0x1000, 0x1100, 0x1000, 0x1200,
              0x1004, 0x1300, 0x1400, 0x1500, 0x1500, 0x1200]
    for case, dest in enumerate(destinations):
        first, following = ranges[case*2:case*2+2]
        if case in (4, 5, 11, 12):
            assert 'I_RANGE_NOPATH(' in first, first
            assert f'first 0x{starts[case]:x}:[next 0x{dest:x}]' in first, first
            assert f'num_i({2 if case == 12 else 1})' in first, first
        else:
            assert 'INSTR_RANGE(' in first, first
            kind = 'N BR' if case in (0, 2) else 'E iBR' if case in (6, 8, 9, 10) else 'E BR'
            assert kind in first, first
            assert f'range=0x{starts[case]:x}:[0x{starts[case]+4:x}]' in first, first
            assert ('<cond>' in first) == (case in (0, 1, 2, 3, 10)), first
            if case in (8, 9):
                assert ('A64:ret' if case == 8 else 'A64:eret') in first, first
        assert f'range=0x{dest:x}:' in following and 'E BR' in following, following
    # ETMv4 explicitly traces the exception return; Q must preserve its ordering.
    elements = [line for line in text.splitlines() if 'OCSD_GEN_TRC_ELEM_' in line]
    returns = [i for i, line in enumerate(elements) if 'ELEM_EXCEPTION_RET(' in line]
    assert len(returns) == (1 if folder == 'snapshots' else 0), returns
    if returns:
        i = returns[0]
        assert 'A64:eret' in elements[i-1] and 'range=0x1404:' in elements[i+1], elements[i-1:i+2]
    assert 'bad-program-image' not in text and 'BAD_DECODE_IMAGE' not in text, text
    print(f'{folder}: thirteen Q branch outcome cases passed')
print(f'Results: {log}')
