"""Issue 10 end-of-trace events; argv[1] is trc_pkt_lister."""
from pathlib import Path
import subprocess
import sys
script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
expected = [('EVENT',), ('INSTR_RANGE', 'EVENT'), ('EVENT', 'INSTR_RANGE'),
            ('EVENT', 'TIMESTAMP'), ('TIMESTAMP',), ('EVENT', 'EVENT')]
for folder in ('snapshots', 'snapshots-ete'):
    start = len(log.read_text())
    subprocess.run([str(Path(sys.argv[1]).resolve()), '-ss_dir',
                    str(script.parents[1] / folder / 'eot_pending_event_test'),
                    '-decode', '-multi_session', '-no_time_print', '-logfilename', str(log)],
                   check=True, stdout=subprocess.DEVNULL)
    sessions = log.read_text()[start:].split('####### Multi Session decode:')[1:]
    assert len(sessions) == 6, len(sessions)
    for case, (session, kinds) in enumerate(zip(sessions, expected)):
        elements = [line for line in session.splitlines() if 'OCSD_GEN_TRC_ELEM_' in line]
        relevant = [line for line in elements if any('OCSD_GEN_TRC_ELEM_'+kind+'(' in line
                    for kind in ('EVENT', 'TIMESTAMP', 'INSTR_RANGE'))]
        assert len(relevant) == len(kinds), (case, elements)
        for line, kind in zip(relevant, kinds):
            assert 'OCSD_GEN_TRC_ELEM_'+kind+'(' in line, (case, elements)
            if kind == 'TIMESTAMP':
                assert 'TS=0x00000000002a' in line, line
        events = [line for line in relevant if 'ELEM_EVENT(' in line]
        for line, mask in zip(events, (1, 2)):
            assert f'Numbered:{mask};' in line, line
        assert 'ELEM_EO_TRACE(' in elements[-1], elements
        assert 'BAD_DECODE' not in session and 'bad-packet' not in session, session
    print(f'{folder}: six end-of-trace event cases passed')
print(f'Results: {log}')
