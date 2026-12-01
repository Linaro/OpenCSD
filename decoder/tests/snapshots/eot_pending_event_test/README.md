# Pending Trace On at end of trace (issue 10)

Six sessions: event 0 alone; an atom before the event; an atom after the
event; event then timestamp 42; timestamp 42 alone; and events 0 then 1.
All sessions use MAXSPEC=0. Events and timestamps must be preserved in
trace order before end of trace. Use -multi_session.
The standalone eot_pending_event_test.py checks both protocols and ordering.
