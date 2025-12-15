@REM @echo off
@REM echo ===============================
@REM echo   OFFLINE RAG CHATBOT LAUNCHER
@REM echo ===============================
@REM echo.

@REM echo Activating virtual environment...
@REM call venv\Scripts\activate

@REM IF %ERRORLEVEL% NEQ 0 (
@REM     echo ERROR: Virtual environment not found.
@REM     echo Create it first with: python -m venv venv
@REM     pause
@REM     exit /b
@REM )

@REM echo Starting Ollama server...
@REM start cmd /k "ollama serve"
@REM timeout /t 3 > nul

@REM echo Running Streamlit App...
@REM start cmd /k "streamlit run app.py"

@REM echo.
@REM echo Your chatbot is now running at:
@REM echo   http://localhost:8501
@REM pause





@echo off
echo ===============================
echo   OFFLINE RAG CHATBOT LAUNCHER
echo ===============================
echo.

echo Activating virtual environment...
call venv\Scripts\activate

IF %ERRORLEVEL% NEQ 0 (
    echo ERROR: Virtual environment not found.
    echo Create it first with: python -m venv venv
    pause
    exit /b
)

echo Starting Ollama server...
start cmd /k "call venv\Scripts\activate && ollama serve"

timeout /t 3 > nul

echo Running Streamlit App...
start cmd /k "call venv\Scripts\activate && python -m streamlit run app.py"

echo.
echo Your chatbot is now running at:
echo   http://localhost:8501
pause
