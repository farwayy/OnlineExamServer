# Online Examination Server — Semester Project

A working transport-layer semester project implementing a persistent TCP online-exam service, not an echo/chat demo. It includes two concurrency models, a documented framed protocol, resumable token sessions, idempotent autosaves/submissions, durable SQLite WAL storage, metrics, an interactive client, async load generator, tests, capacity calculator and isolated-lab experiment guidance.

## Quick start (Python 3.10+; standard library only)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python run_async.py
```
In a second terminal: `python client.py --student student001`. For thread-per-connection use `python run_threaded.py` instead. Default bind is localhost:8765; database is `exam.sqlite3`.

## Load test
`python loadgen/run_load.py --clients 100 --duration 20 --ramp-seconds 10 --disconnect-probability 0.05`
Output is saved to `load-result.json`. Increase concurrency gradually; do not assume the 2,000-client target is met until tested on the target host. Compare both servers using the same workload and machine.

## Admin and analysis
`python admin.py` prints aggregate session/answer/submission counts. `python experiments/capacity_model.py --clients 2000 --arrival-seconds 60` provides idealized estimates. See `docs/TEST_PLAN.md` and `labnet/README.md` for the transport experiments.

## Important design decisions
- TCP framing: 4-byte network-order length + UTF-8 JSON; handles partial reads and multiple messages per connection.
- SAVE/SUBMIT: SQLite WAL, `synchronous=FULL`, transaction commit before ACK; duplicate sequence/submission requests are idempotent.
- Session: cryptographically random bearer token; server deadline is authoritative; RESUME returns persisted answers.
- Resource controls: configurable backlog, threaded connection cap, socket read timeout and keepalive. Async server has OS backlog and per-connection read timeout.
- `TCP_NODELAY` and `SO_KEEPALIVE` enabled on accepted sockets; benchmark alternatives rather than assuming they always improve performance.

## Limitations to disclose
This is an educational reference implementation, not production-ready exam infrastructure. Demo LOGIN accepts any non-empty student ID. There is no TLS, real identity provider, distributed rate limiter, HA database, or multi-node session store. Threaded server enforces a connection semaphore; asyncio currently relies on OS/backlog and should be extended with a hard active-connection gate before untrusted deployment. SQLite writes are serialized for correctness and may become the bottleneck. No SYN-flood tool is included. E7 must be performed only in an isolated, instructor-approved lab.

## Suggested viva/demo
Start async server, login, fetch paper, save Q1, terminate client, resume with token using a small script, show persisted answer, submit twice to demonstrate idempotency, inspect admin counts, run 100-client load, then compare threaded server. Explain why ACK follows durable commit and why a TCP stream needs framing.
