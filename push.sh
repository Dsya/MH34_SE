#!/bin/sh
# Pakai (di Termux, dalam folder ini): sh push.sh [url-repo]
REPO="${1:-https://github.com/Dsya/MH34SE.git}"
git init -q 2>/dev/null
git checkout -B main
git add -A
git commit -m "MH34 SE: versi awal" || true
git remote remove origin 2>/dev/null
git remote add origin "$REPO"
git push -u origin main
