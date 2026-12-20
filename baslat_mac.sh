#!/bin/bash
# JobShield AI – uygulamayı başlatır (kapatmak için terminalde Ctrl + C)
cd "$(dirname "$0")"
source .venv/bin/activate
streamlit run app.py
