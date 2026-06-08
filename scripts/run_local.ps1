$env:PYTHONPATH = "src"
python -m uvicorn support_copilot.main:app --host 0.0.0.0 --port 8000
