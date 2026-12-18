# Online Examination Server — Semester Project

A transport-layer semester project implementing a persistent TCP online-exam service for up to 2,000 concurrent students. It includes two concurrency models (thread-per-connection and event-driven `asyncio`), a documented length-prefixed JSON protocol, resumable token sessions, idempotent autosaves and submissions, durable SQLite WAL storage, NAT-aware rate/connection limits, metrics, an interactive client, an async load generator, unit tests, a capacity calculator, and isolated-lab experiment guidance.

## Environment
- **Language:** Python 3.10+ (standard library only; see `requirements.txt`)
- **Tested OS:** Windows (PowerShell) / Ubuntu Linux (for `tc netem`, `ss`, and `nstat` captures)
- **Hardware:** [Add your CPU, RAM, and OS version used during testing]

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python run_async.py