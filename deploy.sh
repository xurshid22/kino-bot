#!/bin/bash
# ═══════════════════════════════════════════════════════════════
# KinoManiya Bot — VPS Deploy Script
# Bu script VPS serverda bir martta ishga tushiriladi
# ═══════════════════════════════════════════════════════════════

set -e

echo "🎬 KinoManiya Bot — VPS ga o'rnatish"
echo "====================================="
echo ""

# 1. Tizim yangilash va Python o'rnatish
echo "1️⃣  Tizim yangilanmoqda..."
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv git screen

echo ""
echo "2️⃣  Loyiha klonlanmoqda..."
cd /opt
if [ -d "kino-bot" ]; then
    echo "   kino-bot papkasi mavjud, yangilanmoqda..."
    cd kino-bot && git pull
else
    git clone https://github.com/xurshid22/kino-bot.git
    cd kino-bot
fi

echo ""
echo "3️⃣  Virtual muhit yaratilmoqda..."
python3 -m venv venv
source venv/bin/activate

echo ""
echo "4️⃣  Kutubxonalar o'rnatilmoqda..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "5️⃣  .env fayli sozlanmoqda..."
if [ ! -f .env ]; then
    read -p "   Bot tokenini kiriting: " BOT_TOKEN
    read -p "   Admin ID larni kiriting (vergul bilan): " ADMIN_IDS
    cat > .env << EOF
BOT_TOKEN=$BOT_TOKEN
ADMIN_IDS=$ADMIN_IDS
DB_TYPE=sqlite
DB_PATH=kino_bot.db
EOF
    echo "   ✅ .env yaratildi"
else
    echo "   .env mavjud — o'tkazib yuborildi"
fi

echo ""
echo "6️⃣  systemd service yaratilmoqda..."
sudo cat > /etc/systemd/system/kinomania-bot.service << EOF
[Unit]
Description=KinoManiya Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/kino-bot
ExecStart=/opt/kino-bot/venv/bin/python3 /opt/kino-bot/main.py
Restart=always
RestartSec=10
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable kinomania-bot
sudo systemctl start kinomania-bot

echo ""
echo "7️⃣  Bot holati tekshirilmoqda..."
sleep 3
sudo systemctl status kinomania-bot --no-pager

echo ""
echo "====================================="
echo "✅ Bot o'rnatildi va ishga tushdi!"
echo ""
echo "📋 Foydali buyruqlar:"
echo "   Botni to'xtatish:  sudo systemctl stop kinomania-bot"
echo "   Botni ishga tush:  sudo systemctl start kinomania-bot"
echo "   Botni qayta yuk:   sudo systemctl restart kinomania-bot"
echo "   Loglarni ko'rish:  sudo journalctl -u kinomania-bot -f"
echo "   Bot holati:        sudo systemctl status kinomania-bot"
echo "====================================="
