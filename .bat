@echo off
cd /d %~dp0
call venv\Scripts\activate
python main.py
pause
pyinstaller --onefile --windowed --name InventarioVentas main.py