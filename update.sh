#!/bin/bash
# ═══════════════════════════════════════════════════════════════
# KinoManiya Bot — Yangilash Script
# GitHub'dan yangi kodni tortib, botni qayta ishga tushiradi
# ═══════════════════════════════════════════════════════════════

set -e

echo "🔄 KinoManiya Bot yangilanmoqda..."
cd /opt/kino-bot

echo "1️⃣  Yangi kod tortib olinmoqda..."
git pull

echo "2️⃣  Kutubxonalar yangilanmoqda..."
source venv/bin/activate
pip install -r requirements.txt

echo "3️⃣  Bot qayta ishga tushirilmoqda..."
sudo systemctl restart kinomania-bot

sleep 3
sudo systemctl status kinomania-bot --no-pager

echo ""
echo "✅ Bot yangilandi va qayta ishga tushdi!"
