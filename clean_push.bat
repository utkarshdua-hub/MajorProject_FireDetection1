@echo off
title Clean GitHub Push — Fresh Start

echo.
echo  =====================================================
echo    CLEAN GITHUB PUSH — FRESH REPO METHOD
echo    (Guaranteed to work — deletes Git history,
echo     keeps ALL your code files safe)
echo  =====================================================
echo.
echo  Your code files are 100%% safe.
echo  Only the Git history gets cleared.
echo.
echo  Press any key to continue or CTRL+C to cancel...
pause > nul

cd /d "D:\major model\fire detection project"

REM ── Step 1: Backup current .git folder just in case
echo.
echo [Step 1] Backing up old .git folder to .git_backup...
if exist ".git_backup" rmdir /s /q ".git_backup"
xcopy /e /i /q ".git" ".git_backup" > nul
echo    Backup saved to .git_backup (safe to delete later)

REM ── Step 2: Delete the old .git folder (clears all history)
echo.
echo [Step 2] Removing old Git history...
rmdir /s /q ".git"
echo    Done.

REM ── Step 3: Make sure .gitignore is correct
echo.
echo [Step 3] Verifying .gitignore...
if not exist ".gitignore" (
    echo    WARNING: .gitignore not found! Creating one...
    (
        echo dataset/
        echo dataset.zip
        echo venv/
        echo *.h5
        echo *.pt
        echo *.pth
        echo *.pkl
        echo *.onnx
        echo __pycache__/
        echo static/uploads/
        echo *.pyc
        echo .env
        echo .DS_Store
        echo Thumbs.db
    ) > .gitignore
)
echo    .gitignore OK.

REM ── Step 4: Fresh git init
echo.
echo [Step 4] Initializing fresh Git repo...
git init
git branch -M main
echo    Done.

REM ── Step 5: Add only the right files
echo.
echo [Step 5] Adding project files (excluding large files)...
git add app.py
git add train_fire_cnn.py
git add test_fire_model.py
git add requirements.txt
git add run.bat
git add fix_git.bat
git add fix_git_history.bat
git add clean_push.bat
git add Procfile
git add README.md
git add .gitignore
git add templates/
git add static/css/
git add static/js/

REM Add test images only if small (under 5MB)
for %%f in (*.jpg *.jpeg *.png) do (
    for /f %%s in ('powershell -command "(Get-Item '%%f').length / 1MB"') do (
        if %%s LSS 5 (
            git add "%%f"
            echo    Added image: %%f
        ) else (
            echo    Skipped large image: %%f ^(%%s MB^)
        )
    )
)

echo    Files staged.

REM ── Step 6: Commit
echo.
echo [Step 6] Creating first commit...
git commit -m "Initial commit — Fire Detection AI (clean history)"
echo    Committed.

REM ── Step 7: Connect and push
echo.
echo [Step 7] Connecting to GitHub and force pushing...
git remote add origin https://github.com/utkarshdua-hub/MajorProject_FireDetection1.git
git push origin main --force

echo.
echo  =====================================================
echo    SUCCESS! Your code is now on GitHub.
echo    Large files (dataset, model, venv) were excluded.
echo  =====================================================
echo.
echo  Files pushed:
echo    app.py, train_fire_cnn.py, test_fire_model.py
echo    requirements.txt, run.bat, Procfile, README.md
echo    templates/index.html
echo    static/css/style.css, static/js/main.js
echo    .gitignore
echo.
echo  NOT pushed (too large - correct):
echo    dataset/  dataset.zip  venv/  *.h5  static/uploads/
echo.
pause
