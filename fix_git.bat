@echo off
title Fix Git — Remove Large Files from Tracking

echo.
echo  =====================================================
echo    Fix Git Tracking — Fire Detection Project
echo  =====================================================
echo.
echo  This script will:
echo    1. Remove large files from Git tracking
echo    2. Keep your actual files on disk (safe!)
echo    3. Commit the fix
echo    4. Push to GitHub
echo.
echo  Press any key to continue or CTRL+C to cancel...
pause > nul

cd /d "D:\major model\fire detection project"

echo.
echo [Step 1] Removing dataset/ from Git tracking...
git rm -r --cached dataset/ 2>nul
if %errorlevel%==0 (echo    Done.) else (echo    Already untracked, skipping.)

echo.
echo [Step 2] Removing venv/ from Git tracking...
git rm -r --cached venv/ 2>nul
if %errorlevel%==0 (echo    Done.) else (echo    Already untracked, skipping.)

echo.
echo [Step 3] Removing model files (.h5) from Git tracking...
git rm --cached *.h5 2>nul
if %errorlevel%==0 (echo    Done.) else (echo    Already untracked, skipping.)

echo.
echo [Step 4] Removing static/uploads/ from Git tracking...
git rm -r --cached static/uploads/ 2>nul
if %errorlevel%==0 (echo    Done.) else (echo    Already untracked, skipping.)

echo.
echo [Step 5] Adding all current files with new .gitignore rules...
git add .

echo.
echo [Step 6] Committing the fix...
git commit -m "fix: remove large files from tracking, update .gitignore"

echo.
echo [Step 7] Pushing to GitHub...
git push

echo.
echo  =====================================================
echo    Done! Your repo should now push cleanly.
echo  =====================================================
echo.
pause
