@echo off
echo ========================================
echo  AI Mock Interview Agent
echo ========================================
echo.
echo Starting application...
echo Open your browser at: http://localhost:8501
echo.
python -m streamlit run app.py --server.port 8501
pause
