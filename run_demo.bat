@echo off
cd deep-doc-intel
if not exist "input\sample_meeting.txt" (
    echo Error: Input file not found.
    pause
    exit /b
)

echo Starting Deep Document Intelligence System...
python main.py input/sample_meeting.txt
pause
