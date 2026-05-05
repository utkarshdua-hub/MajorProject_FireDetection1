@echo off
title Fix Git History — Remove ALL Large Files

echo.
echo  =====================================================
echo    COMPLETE GIT HISTORY FIX
echo    Removes large files from ALL past commits
echo  =====================================================
echo.
echo  WARNING: This rewrites Git history.
echo  If others have cloned this repo, they must re-clone.
echo.
echo  Press any key to continue or CTRL+C to cancel...
pause > nul

cd /d "D:\major model\fire detection project"

echo.
echo [Step 1] Removing dataset.zip from ALL git history...
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch dataset.zip" --prune-empty --tag-name-filter cat -- --all

echo.
echo [Step 2] Removing dataset/ folder from ALL git history...
git filter-branch --force --index-filter "git rm -r --cached --ignore-unmatch dataset/" --prune-empty --tag-name-filter cat -- --all

echo.
echo [Step 3] Removing model files from ALL git history...
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch *.h5 *.pt *.pth *.pkl *.onnx" --prune-empty --tag-name-filter cat -- --all

echo.
echo [Step 4] Removing venv/ from ALL git history...
git filter-branch --force --index-filter "git rm -r --cached --ignore-unmatch venv/" --prune-empty --tag-name-filter cat -- --all

echo.
echo [Step 5] Removing static/uploads/ from ALL git history...
git filter-branch --force --index-filter "git rm -r --cached --ignore-unmatch static/uploads/" --prune-empty --tag-name-filter cat -- --all

echo.
echo [Step 6] Cleaning up old Git references...
git for-each-ref --format="delete %(refname)" refs/original | git update-ref --stdin
git reflog expire --expire=now --all
git gc --prune=now --aggressive

echo.
echo [Step 7] Force push to GitHub (rewrites remote history)...
git push origin --force --all

echo.
echo  =====================================================
echo    Done! Check GitHub - large files are now gone.
echo  =====================================================
echo.
pause
