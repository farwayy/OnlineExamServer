# Architecture
```mermaid
flowchart LR
 C[Exam clients / load generator] --> T[TCP listener]
 T --> F[Length-prefixed JSON framing]
 F --> S[Exam service / session validation]
 S --> L[Connection limits + timeouts]
 S --> D[(SQLite WAL / FULL sync)]
 S --> M[Metrics + logs]
```
Two server implementations share the same service and storage layer: thread-per-connection (`run_threaded.py`) and asyncio event-driven (`run_async.py`). The SQLite store serializes write transactions with a process-local lock. For production scale across multiple processes/hosts, replace it with a server database and explicit distributed session/rate-limit coordination.
