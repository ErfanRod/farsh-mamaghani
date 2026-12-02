@echo off
echo Building Farsh Mamaghani Admin Desktop Application (.exe)...
pip install -r requirements.txt
pyinstaller --noconfirm --onedir --windowed ^
  --name "FarshMamaghaniAdmin" ^
  --collect-all customtkinter ^
  main.py
echo.
echo Build complete! Executable is located in: dist\FarshMamaghaniAdmin\FarshMamaghaniAdmin.exe
pause