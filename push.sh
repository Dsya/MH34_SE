#!/bin/sh
# Pakai (di Termux, dalam folder proyek ini): sh push.sh [url-repo] ["pesan commit"]
# Aman untuk repo yang sudah ada: riwayat GitHub dipertahankan, hanya perubahan yang dikirim.
REPO="${1:-https://github.com/Dsya/MH34_SE.git}"
MSG="${2:-MH34 SE: keterangan skill akurat per tingkat poin}"
if [ ! -d .git ]; then
  git init -q
  git checkout -B main
  git remote add origin "$REPO"
  git fetch origin main && git reset --soft origin/main
fi
git add -A
git commit -m "$MSG" || echo "Tidak ada perubahan untuk di-commit."
git push -u origin main
