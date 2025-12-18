@echo off
cd minecraft_api
call venv\Scripts\activate.bat
python -m pip install django
echo Django installed successfully