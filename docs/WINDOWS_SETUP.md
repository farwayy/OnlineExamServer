# Windows + VS Code setup
1. Install Python 3.10 or newer and VS Code. Open this extracted folder in VS Code.
2. In PowerShell: `py -m venv .venv` then ` .\.venv\Scripts\Activate.ps1`.
3. `python -m unittest discover -s tests -v`.
4. Terminal A: `python run_async.py` (or `python run_threaded.py`).
5. Terminal B: `python client.py --student student001`.
6. Terminal C: `python admin.py` to inspect counts.
7. Load test: `python loadgen/run_load.py --clients 100 --duration 20 --ramp-seconds 10`.

For Linux-only TCP queue/counter experiments, use WSL2 Ubuntu or a disposable Linux VM. Do not expose the demo server to the Internet. The sample login accepts any non-empty student ID and is not an identity provider; production requires real authentication, TLS, authorization, backups and multi-node storage.
