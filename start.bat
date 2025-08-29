@echo off
echo Starting FastAPI server on port 8000...
python -m uvicorn main:app --reload
pause
