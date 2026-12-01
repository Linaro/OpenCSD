"""Check A-profile IRQ address interpretation; argv[1] is trc_pkt_lister."""
from pathlib import Path
import subprocess
import sys
script = Path(__file__).resolve()
results = script.parent / 'results'
results.mkdir(exist_ok=True)
log = results / script.with_suffix('.ppl').name
log.write_text('')
for folder, name, decode in [('snapshots', 'irq_addr_interp_test', True),
                              ('snapshots-ete', 'irq_addr_interp_test', True),
                              ('snapshots', 'irq_addr_interp_m_test', False)]:
    start = len(log.read_text())
    subprocess.run([str(Path(sys.argv[1]).resolve()), '-ss_dir',
                    str(script.parents[1] / folder / name), '-multi_session',
                    *(['-decode'] if decode else []), '-no_time_print', '-logfilename', str(log)],
                   check=True, stdout=subprocess.DEVNULL)
    sessions = log.read_text()[start:].split('####### Multi Session decode:')[1:]
    assert len(sessions) == 4, len(sessions)
    for i, session in enumerate(sessions):
        reserved = decode and i >= 2
        assert ('I_BAD_SEQUENCE' in session) == reserved, session
        if reserved:
            assert 'OCSD_ERR_BAD_DECODE_PKT' in session, session
            assert 'OCSD_GEN_TRC_ELEM_EXCEPTION(' not in session, session
        elif decode:
            events = [line for line in session.splitlines() if 'OCSD_GEN_TRC_ELEM_EXCEPTION(' in line]
            assert len(events) == 1 and '0x1008' in events[0], events
            assert 'bad-packet' not in session and 'OCSD_ERR_BAD_PACKET_SEQ' not in session, session
            assert 'range=0x1010:' in session, session
        else:
            assert 'I_EXCEPT' in session and 'OCSD_ERR_BAD_PACKET_SEQ' not in session, session
    print(f'{folder}/{name}: four IRQ/profile cases passed')
print(f'Results: {log}')
