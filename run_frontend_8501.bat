@echo off
cd /d "%~dp0"
python -m streamlit run scripts\sci_paper_frontend.py --server.port 8501 --server.address localhost --server.headless true
