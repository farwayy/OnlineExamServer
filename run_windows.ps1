python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
Write-Host "Start one server in another terminal: python run_async.py OR python run_threaded.py"
