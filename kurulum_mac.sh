#!/bin/bash
# JobShield AI – Mac kurulumu (yalnızca bir kez çalıştırın)
cd "$(dirname "$0")"
set -e
command -v conda >/dev/null 2>&1 && conda deactivate 2>/dev/null || true
echo "1/4 Sanal ortam oluşturuluyor..."
python3 -m venv .venv
source .venv/bin/activate
echo "2/4 pip güncelleniyor..."
python -m pip install --upgrade pip -q
echo "3/4 Paketler kuruluyor (birkaç dakika sürebilir)..."
pip install -r requirements.txt -q
echo "4/4 Model notebook'la karşılaştırılıyor..."
python araclar/kontrol.py
echo ""
echo "Kurulum bitti. Uygulamayı açmak için: ./baslat_mac.sh"
