@echo off
title Fire Detection AI Server

echo.
echo  =====================================
echo    Fire Detection AI — Flask Server
echo  =====================================
echo.

:: Go to the project folder
cd /d "D:\major model\fire detection project"

:: Activate virtual environment
echo [1/3] Activating virtual environment...
call venv\Scripts\activate

:: Check if model exists
if not exist "fire_classifier_model.h5" (
    echo.
    echo  [WARNING] fire_classifier_model.h5 not found!
    echo  [INFO]    Run train_fire_cnn.py first to train and save the model.
    echo.
    pause
)

:: Install / update dependencies
echo [2/3] Checking dependencies...
pip install -r requirements.txt -q

:: Start Flask server
echo [3/3] Starting Flask server...
echo.
echo  Open your browser at: http://127.0.0.1:5000
echo  Press CTRL+C to stop the server.
echo.

python app.py

pause
